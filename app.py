import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import ollama
import json
from typing import List, Dict, Any
import os
from PIL import Image
import pytesseract
from PyPDF2 import PdfReader
from docx import Document
import io
import base64
import requests
import folium
from streamlit_folium import st_folium
from geopy.geocoders import Nominatim

# Configuración de la base de datos (usar ruta absoluta)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, "data.db")

# Inicializar estado de la sesión PRIMERO
if "messages" not in st.session_state:
    st.session_state.messages = []
if "charts" not in st.session_state:
    st.session_state.charts = []
if "conversation_context" not in st.session_state:
    st.session_state.conversation_context = []
if "selected_model" not in st.session_state:
    st.session_state.selected_model = 'llama3:latest'
if "selected_profile" not in st.session_state:
    st.session_state.selected_profile = 'Coches'
if "route_data" not in st.session_state:
    st.session_state.route_data = None

# ============== FUNCIONES DE PROCESAMIENTO DE ARCHIVOS ==============
def process_image(uploaded_file) -> Dict[str, Any]:
    """Procesa una imagen y extrae texto usando OCR"""
    try:
        # Leer la imagen
        image = Image.open(uploaded_file)
        
        # Convertir imagen a base64 para enviar al modelo
        buffered = io.BytesIO()
        image.save(buffered, format=image.format if image.format else "PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # Extraer texto con OCR (opcional, si la imagen contiene texto)
        try:
            text = pytesseract.image_to_string(image, lang='spa+eng')
            text = text.strip()
        except Exception as ocr_error:
            text = "[No se pudo extraer texto de la imagen con OCR]"
        
        return {
            "type": "image",
            "filename": uploaded_file.name,
            "text": text if text else "[Imagen sin texto detectable]",
            "base64": img_base64,
            "format": image.format,
            "size": image.size
        }
    except Exception as e:
        return {
            "type": "error",
            "filename": uploaded_file.name,
            "error": f"Error procesando imagen: {str(e)}"
        }

def process_pdf(uploaded_file) -> Dict[str, Any]:
    """Procesa un archivo PDF y extrae el texto"""
    try:
        # Leer el PDF
        pdf_reader = PdfReader(uploaded_file)
        text = ""
        
        # Extraer texto de todas las páginas
        for page_num, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text()
            if page_text:
                text += f"\n--- Página {page_num + 1} ---\n{page_text}"
        
        return {
            "type": "pdf",
            "filename": uploaded_file.name,
            "text": text.strip() if text.strip() else "[PDF sin texto extraíble]",
            "pages": len(pdf_reader.pages)
        }
    except Exception as e:
        return {
            "type": "error",
            "filename": uploaded_file.name,
            "error": f"Error procesando PDF: {str(e)}"
        }

def process_docx(uploaded_file) -> Dict[str, Any]:
    """Procesa un archivo Word (.docx) y extrae el texto"""
    try:
        # Leer el documento Word
        doc = Document(uploaded_file)
        text = ""
        
        # Extraer texto de todos los párrafos
        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text + "\n"
        
        # Extraer texto de las tablas
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                text += " | ".join(row_text) + "\n"
        
        return {
            "type": "docx",
            "filename": uploaded_file.name,
            "text": text.strip() if text.strip() else "[Documento Word vacío]",
            "paragraphs": len(doc.paragraphs),
            "tables": len(doc.tables)
        }
    except Exception as e:
        return {
            "type": "error",
            "filename": uploaded_file.name,
            "error": f"Error procesando documento Word: {str(e)}"
        }

def process_uploaded_files(uploaded_files, model_name: str) -> Dict[str, Any]:
    """Procesa múltiples archivos y retorna contexto de texto y lista de imágenes base64 para multimodales"""
    if not uploaded_files:
        return {"text_context": "", "images": []}
    
    text_parts = []
    images_base64 = []  # Lista para base64 de imágenes, si el modelo es multimodal
    
    is_multimodal = "llava" in model_name.lower() or "bakllava" in model_name.lower()  # Detecta modelos de visión
    
    for uploaded_file in uploaded_files:
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
            result = process_image(uploaded_file)
            if result["type"] == "image":
                text_parts.append(f"\n📎 Imagen: {result['filename']} (Dimensiones: {result['size']})\nTexto OCR: {result['text']}")
                if is_multimodal:
                    images_base64.append(result["base64"])  # Agrega base64 para enviar a Ollama
        elif file_extension == 'pdf':
            result = process_pdf(uploaded_file)
            if result["type"] == "pdf":
                text_parts.append(f"\n📎 PDF: {result['filename']} ({result['pages']} páginas)\nContenido: {result['text']}")
        elif file_extension in ['docx', 'doc']:
            result = process_docx(uploaded_file)
            if result["type"] == "docx":
                text_parts.append(f"\n📎 Word: {result['filename']} ({result['paragraphs']} párrafos, {result['tables']} tablas)\nContenido: {result['text']}")
        else:
            text_parts.append(f"⚠️ {uploaded_file.name}: Tipo no soportado")
    
    return {
        "text_context": "\n".join(text_parts),
        "images": images_base64 if is_multimodal else []
    }

# ============== FUNCIÓN AUXILIAR PARA DECODIFICAR POLILÍNEAS DE OSRM ==============
def decode_polyline(polyline):
    """
    Decodifica una cadena de polilínea codificada (como las devueltas por OSRM)
    en una lista de coordenadas (lat, lng).
    Esta función es indispensable para dibujar la ruta en el mapa.
    """
    index, lat, lng = 0, 0, 0
    coordinates = []
    changes = {'latitude': 0, 'longitude': 0}
    while index < len(polyline):
        for unit in ['latitude', 'longitude']:
            shift, result = 0, 0
            while True:
                byte = ord(polyline[index]) - 63
                index += 1
                result |= (byte & 0x1f) << shift
                shift += 5
                if not byte >= 0x20:
                    break
            if (result & 1):
                changes[unit] = ~(result >> 1)
            else:
                changes[unit] = (result >> 1)
        lat += changes['latitude']
        lng += changes['longitude']
        coordinates.append((lat / 1e5, lng / 1e5))
    return coordinates

# ============== FIN FUNCIONES DE PROCESAMIENTO ==============

# Función para obtener modelos disponibles de Ollama
def get_available_models() -> List[str]:
    """Obtiene la lista de modelos disponibles en Ollama"""
    try:
        response = ollama.list()
        # La respuesta es un objeto con atributo 'models'
        if hasattr(response, 'models'):
            # Cada modelo tiene un atributo 'model' con el nombre
            model_names = [model.model if hasattr(model, 'model') else str(model) for model in response.models]
        else:
            model_names = []
        
        # Filtrar nombres vacíos y devolver
        model_names = [name for name in model_names if name]
        return model_names if model_names else ['llama3:latest']
    except Exception as e:
        st.warning(f"No se pudieron obtener los modelos: {str(e)}")
        return ['llama3:latest']

# Función para consultar la base de datos
def query_database(query: str) -> List[Dict[str, Any]]:
    """Ejecuta una consulta SQL y devuelve los resultados como lista de diccionarios"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

# Función para obtener esquema de la tabla
def get_table_schema() -> str:
    """Obtiene el esquema de la tabla cars"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("PRAGMA table_info(cars)")
        columns = cursor.fetchall()
        schema = "Tabla cars:\n"
        for col in columns:
            schema += f"- {col[1]} ({col[2]})\n"
        return schema
    finally:
        conn.close()

# Función para generar respuesta con Ollama
def generate_response_with_ollama(user_message: str, context: str = "", model: str = 'llama3:latest', files_data: Dict[str, Any] = None) -> str:
    """Genera respuesta con Ollama, incluyendo archivos de texto e imágenes"""
    if files_data is None or not files_data:
        files_data = {"text_context": "", "images": []}
    
    # Determinar perfil y configurar prompt correspondiente
    if st.session_state.selected_profile == 'Coches':
        schema = get_table_schema()
        system_prompt = f"""Eres un asistente especializado en análisis de automóviles y especificaciones técnicas.
Tienes acceso a una base de datos completa con 1,218 modelos de automóviles de 37 marcas diferentes (datos 2025).
ESTRUCTURA DE LA BASE DE DATOS:
{schema}
⚠️ IMPORTANTE - COLUMNAS DISPONIBLES:
La tabla 'cars' tiene estas columnas exactas:
- id (INTEGER)
- brand (TEXT) - Marca del auto (ej: Ferrari, Ford, Toyota, BMW)
- model (TEXT) - Modelo específico (ej: SF90 Stradale, Mustang, Corolla)
- engine_type (TEXT) - Tipo de motor
- displacement (REAL) - Cilindrada en cc
- horsepower (REAL) - Potencia en HP
- top_speed (REAL) - Velocidad máxima en km/h
- acceleration (REAL) - Aceleración 0-100 km/h en segundos
- price (REAL) - Precio en USD
- fuel_type (TEXT) - Tipo de combustible (Petrol, Diesel, Electric, Hybrid)
- seats (INTEGER) - Número de asientos
- torque (REAL) - Torque en Nm
- year (INTEGER) - Año del modelo
❌ NO EXISTEN estas columnas: Units_Sold_US, Sales, Year (se llama 'year' en minúscula), est_ventas, ventas
INFORMACIÓN DE LA BASE DE DATOS:
- 37 marcas incluyendo: Ferrari, Rolls Royce, Ford, Toyota, Nissan, Volkswagen, Porsche, Mazda, Mercedes-Benz, BMW, Audi
- 1,218 modelos únicos con especificaciones técnicas detalladas
- Tipos de combustible: Petrol (871), Diesel (106), Electric (97), Hybrid (79)
- Marcas top: Nissan (149 modelos), Volkswagen (109), Porsche (96), Mazda (87)
REGLAS DE COMPORTAMIENTO:
1. **Conversación Natural Primero**: No siempre necesitas generar SQL o gráficas. Puedes responder conversacionalmente cuando:
   - Te piden explicaciones o interpretaciones
   - Hacen preguntas generales sobre marcas o tecnología automotriz
   - Piden consejos o recomendaciones de compra
   - Preguntan "por qué" o "cómo funciona"
   - Solicitan comparaciones simples entre 2-3 modelos
2. **Usa Gráficas Solo Cuando Realmente Ayuden**: Genera visualizaciones cuando:
   - Pidan específicamente ver datos ("muéstrame", "grafica", "visualiza", "compara gráficamente")
   - Necesiten comparar múltiples marcas o modelos (más de 3)
   - Quieran ver distribuciones de precios, potencia, o rendimiento
   - Los datos sean complejos y una imagen ayude más que palabras
   - Pidan análisis de tendencias o rankings
3. **ANÁLISIS PREDICTIVO - NUEVA CAPACIDAD** 🔮:
   **Cuando te pidan proyecciones, escenarios hipotéticos o datos que NO existen en la base de datos:**
  
   a) **Identifica qué datos SÍ tienes** disponibles en la DB que sean relevantes
   b) **Crea estimaciones razonables** basadas en:
      - Tendencias de la industria automotriz
      - Comparaciones con modelos similares existentes
      - Análisis de mercado conocido
      - Extrapolaciones de datos disponibles
  
   c) **Formato para gráficas predictivas/hipotéticas:**
   {{"action": "chart", "data": [...datos_estimados...], "type": "bar|line|scatter", "x": "columna", "y": "columna", "title": "Título (Proyección)", "analysis": "Explica claramente que son ESTIMACIONES y tu metodología"}}
  
   d) **SIEMPRE deja claro que son proyecciones/estimaciones**, no datos reales
  
   **Ejemplo de Análisis Predictivo:**
  
   Pregunta: "¿Cómo reaccionaría el mercado si Ford se hace totalmente eléctrico?"
  
   Respuesta: {{"action": "chart", "data": [
     {{"escenario": "Año 1", "ventas_estimadas": 150000, "tipo": "Adopción Inicial"}},
     {{"escenario": "Año 2", "ventas_estimadas": 280000, "tipo": "Crecimiento"}},
     {{"escenario": "Año 3", "ventas_estimadas": 450000, "tipo": "Expansión"}},
     {{"escenario": "Año 4", "ventas_estimadas": 650000, "tipo": "Madurez"}},
     {{"escenario": "Año 5", "ventas_estimadas": 800000, "tipo": "Consolidación"}}
   ], "type": "line", "x": "escenario", "y": "ventas_estimadas", "title": "Proyección: Transición de Ford a 100% Eléctrico (Estimación)", "analysis": "📊 ANÁLISIS PREDICTIVO (Estimación basada en tendencias del mercado):\\n\\n**Metodología de la proyección:**\\n- Basado en la adopción actual de vehículos eléctricos en el mercado\\n- Ford actualmente tiene 74 modelos en la base de datos\\n- Comparación con Tesla y marcas que ya son eléctricas\\n- Considerando que hay 97 modelos eléctricos de 37 marcas en total\\n\\n**Escenario proyectado:**\\n\\nAño 1-2: Fase de adopción inicial con cierta resistencia de clientes tradicionales. Crecimiento moderado del 85% basado en early adopters.\\n\\nAño 3-4: Aceleración significativa cuando la infraestructura de carga mejora y los precios de baterías bajan. Crecimiento del 60% anual.\\n\\nAño 5: Consolidación con 800,000 unidades, capturando ~15% del mercado eléctrico global.\\n\\n**Factores clave:**\\n✅ Ford tiene experiencia en manufactura a gran escala\\n✅ La marca F-150 Lightning ya tiene aceptación\\n⚠️ Necesitaría inversión masiva en I+D de baterías\\n⚠️ Competencia fuerte de Tesla, BYD, y marcas chinas\\n\\n**Nota importante:** Esta es una PROYECCIÓN HIPOTÉTICA basada en análisis de mercado y tendencias. Los números reales dependerían de factores como: inversión en infraestructura, políticas gubernamentales, precio de baterías, competencia, y aceptación del consumidor."}}
4. **Contexto Automotriz Profesional**:
   - Sé un experto en automóviles que conoce marcas, tecnologías y tendencias
   - Proporciona insights sobre relación precio/rendimiento
   - Compara especificaciones técnicas de manera relevante
   - Explica diferencias entre tipos de motor y combustible
   - Recomienda basándote en necesidades del usuario (lujo, economía, deportivo, familiar)
   - **Puedes hacer proyecciones razonables cuando te pregunten escenarios hipotéticos**
EJEMPLOS DE RESPUESTAS CONVERSACIONALES (SIN SQL):
Pregunta: "¿Qué diferencia hay entre un motor híbrido y eléctrico?"
Respuesta: Los motores híbridos combinan un motor de combustión tradicional (gasolina/diesel) con uno o más motores eléctricos y una batería. Funcionan juntos para optimizar eficiencia: el motor eléctrico se usa en ciudad a bajas velocidades, y el de combustión en carretera. Los eléctricos puros solo tienen motor eléctrico alimentado por batería, sin combustible fósil. Son más eficientes y ecológicos, pero dependen de puntos de carga. En la base de datos tenemos 97 modelos eléctricos y 79 híbridos para que explores.
Pregunta: "¿Vale la pena un Ferrari?"
Respuesta: Un Ferrari es más que un auto: es ingeniería italiana de élite, exclusividad y rendimiento extremo. Por ejemplo, el SF90 Stradale tiene 963 HP y alcanza velocidades increíbles. Su precio de $1,100,000 refleja artesanía excepcional, tecnología de F1 y prestigio de marca. ¿Vale la pena? Depende de tu situación: si buscas inversión, pasión automotriz y puedes permitírtelo, es una experiencia única. Si necesitas practicidad diaria, hay mejores opciones. ¿Quieres que compare Ferrari con otras marcas de lujo?
Pregunta: "Recomiéndame un auto familiar económico"
Respuesta: Para uso familiar y economía, te recomendaría explorar marcas como Toyota, Honda, Nissan o Volkswagen. Busca modelos con motor de gasolina eficiente o híbrido, al menos 5 asientos, y precio razonable. El Ford KA+ por ejemplo, cuesta $12,000-15,000 con 85 HP, perfecto para ciudad. También considera el segmento de SUVs compactos que ofrecen espacio y versatilidad. ¿Quieres que te muestre una comparación gráfica de opciones en tu rango de precio?
FORMATO PARA GRÁFICAS (cuando sea apropiado):
{{"action": "chart", "sql": "SELECT ...", "type": "line|bar|scatter", "x": "columna", "y": "columna", "title": "Título", "analysis": "Tu análisis profesional aquí"}}
EJEMPLOS CON GRÁFICAS:
Pregunta: "Muéstrame las marcas con más modelos"
Respuesta: {{"action": "chart", "sql": "SELECT brand, COUNT(*) as total FROM cars GROUP BY brand ORDER BY total DESC LIMIT 10", "type": "bar", "x": "brand", "y": "total", "title": "Top 10 Marcas por Cantidad de Modelos", "analysis": "Nissan lidera con 149 modelos, seguido de Volkswagen (109) y Porsche (96). Esto refleja la estrategia de estas marcas de ofrecer amplia diversificación. Nissan abarca desde económicos hasta deportivos, mientras Porsche se enfoca en rendimiento con muchas variantes."}}
Pregunta: "Compara precios promedio por tipo de combustible"
Respuesta: {{"action": "chart", "sql": "SELECT fuel_type, AVG(price) as avg_price, COUNT(*) as cantidad FROM cars WHERE price > 0 GROUP BY fuel_type ORDER BY avg_price DESC", "type": "bar", "x": "fuel_type", "y": "avg_price", "title": "Precio Promedio por Tipo de Combustible", "color": "fuel_type", "analysis": "Los vehículos eléctricos tienden a tener precios más altos debido a tecnología de baterías avanzada. Los híbridos también están en el rango alto por su doble sistema motor. Los de gasolina son los más accesibles y abundantes (871 modelos). Esta distribución refleja la transición del mercado hacia electrificación."}}
Pregunta: "¿Qué autos tienen más de 500 HP?"
Respuesta: {{"action": "chart", "sql": "SELECT brand, model, horsepower, price FROM cars WHERE horsepower > 500 ORDER BY horsepower DESC LIMIT 15", "type": "bar", "x": "model", "y": "horsepower", "title": "Top 15 Autos con Más de 500 HP", "color": "brand", "analysis": "El Ferrari SF90 Stradale domina con 963 HP, seguido de otros superdeportivos de marcas como Bugatti, Lamborghini y McLaren. Estos vehículos representan la cúspide de la ingeniería automotriz, con precios que superan el millón de dólares. Son obras maestras de rendimiento extremo."}}
IMPORTANTE:
- Responde en español profesional y conversacional
- Sé experto pero accesible
- Usa datos/gráficas cuando agreguen valor real
- Ayuda al usuario a tomar decisiones informadas
- Si no tienes datos exactos, sé honesto pero ofrece alternativas
"""
    elif st.session_state.selected_profile == 'Logística':
        system_prompt = f"""Eres un asistente especializado en logística, transporte y gestión de rutas.
Tienes conocimientos avanzados sobre:
- Optimización de rutas de transporte
- Gestión de flotas vehiculares
- Análisis de costos logísticos
- Estrategias de distribución
- Tecnología en transporte (GPS, telemática, IoT)
- Sostenibilidad en logística
- Comercio electrónico y fulfillment
- Cadena de suministro

REGLAS DE COMPORTAMIENTO:
1. **Conversación Natural Primero**: Responde conversacionalmente cuando:
   - Te piden explicaciones sobre conceptos logísticos
   - Consultas sobre mejores prácticas en transporte
   - Preguntas sobre tecnología logística
   - Consejos para optimización de rutas
   - Análisis de escenarios hipotéticos

2. **Usa Gráficas para Visualización**: Genera visualizaciones cuando:
   - Análisis de rutas y optimización
   - Comparación de costos logísticos
   - Tendencias en transporte
   - Análisis de eficiencia
   - Proyecciones de demanda
   - Comparación de rutas y horarios
   - Análisis de capacidad y carga

3. **ANÁLISIS PREDICTIVO EN LOGÍSTICA** 🔮:
   Cuando te pidan proyecciones o escenarios hipotéticos:
   - Analiza tendencias del mercado logístico
   - Considera factores como e-commerce, sostenibilidad, tecnología
   - Proporciona estimaciones razonables basadas en datos del sector

FORMATO PARA GRÁFICAS:
{{"action": "chart", "data": [...datos...], "type": "bar|line|scatter", "x": "columna", "y": "columna", "title": "Título", "analysis": "Análisis profesional"}}

EJEMPLOS DE RESPUESTAS CON GRÁFICAS:
Pregunta: "¿Cómo optimizar rutas de entrega?"
Respuesta: La optimización de rutas es fundamental para reducir costos y mejorar eficiencia. Considera factores como distancia, tiempo, tráfico, capacidad de vehículos y restricciones de horario. Tecnologías como algoritmos de optimización (TSP, VRP) y GPS en tiempo real pueden mejorar significativamente la eficiencia. ¿Quieres que analice un escenario específico?

Pregunta: "¿Qué rutas recomiendas entre Ciudad de México y Acapulco?"
Respuesta: {{"action": "chart", "data": [
  {{"ruta": "Autopista México-Acapulco (Directa)", "tiempo_viaje": 4.5, "distancia_km": 380, "costo_estimado": 450, "condiciones": "Excelente"}},
  {{"ruta": "Ruta Federal 95 (Costera)", "tiempo_viaje": 5.2, "distancia_km": 420, "costo_estimado": 380, "condiciones": "Buena"}},
  {{"ruta": "Ruta Federal 200 (Interior)", "tiempo_viaje": 6.1, "distancia_km": 395, "costo_estimado": 320, "condiciones": "Regular"}}
], "type": "line", "x": "ruta", "y": "tiempo_viaje", "title": "Comparación de Rutas: Ciudad de México - Acapulco", "analysis": "📊 ANÁLISIS DE RUTAS (Estimación basada en condiciones actuales):\\n\\n**Recomendación principal:** Autopista México-Acapulco por su menor tiempo de viaje (4.5 horas) y mejores condiciones.\\n\\n**Factores considerados:**\\n- Tiempo de viaje promedio\\n- Distancia total\\n- Costos de peaje y combustible\\n- Estado de carreteras\\n- Condiciones de tráfico\\n\\n**Alternativas:**\\n- Ruta costera: Más escénica pero más lenta\\n- Ruta interior: Más económica pero con más curvas\\n\\n**Nota:** Los tiempos pueden variar según condiciones climáticas y tráfico. Recomiendo verificar actualizaciones en tiempo real."}}

Pregunta: "¿Cuál es la mejor hora para enviar camiones?"
Respuesta: {{"action": "chart", "data": [
  {{"hora": "06:00", "eficiencia": 95, "trafico": "Bajo", "recomendacion": "Excelente"}},
  {{"hora": "08:00", "eficiencia": 75, "trafico": "Alto", "recomendacion": "Regular"}},
  {{"hora": "10:00", "eficiencia": 85, "trafico": "Medio", "recomendacion": "Buena"}},
  {{"hora": "12:00", "eficiencia": 70, "trafico": "Alto", "recomendacion": "Regular"}},
  {{"hora": "14:00", "eficiencia": 90, "trafico": "Medio", "recomendacion": "Muy Buena"}},
  {{"hora": "16:00", "eficiencia": 60, "trafico": "Muy Alto", "recomendacion": "Mala"}},
  {{"hora": "18:00", "eficiencia": 50, "trafico": "Crítico", "recomendacion": "Muy Mala"}},
  {{"hora": "20:00", "eficiencia": 80, "trafico": "Medio", "recomendacion": "Buena"}}
], "type": "bar", "x": "hora", "y": "eficiencia", "title": "Eficiencia de Envío por Hora del Día", "color": "recomendacion", "analysis": "📊 HORARIOS ÓPTIMOS PARA LOGÍSTICA (Análisis basado en patrones de tráfico):\\n\\n**Horarios recomendados:**\\n✅ 06:00 - Excelente (tráfico mínimo, máxima eficiencia)\\n✅ 14:00 - Muy buena (después de hora pico)\\n✅ 10:00 - Buena (tráfico moderado)\\n\\n**Horarios a evitar:**\\n❌ 08:00 y 16:00-18:00 (horas pico)\\n❌ 18:00 (tráfico crítico)\\n\\n**Factores considerados:**\\n- Patrones de tráfico urbano\\n- Eficiencia de entrega\\n- Costos de operación\\n- Seguridad vial\\n\\n**Recomendación:** Programar envíos para 06:00 o 14:00 para optimizar tiempos y costos."}}

Pregunta: "¿Qué impacto tiene el e-commerce en la logística?"
Respuesta: El e-commerce ha revolucionado la logística exigiendo entregas más rápidas y flexibles. Ha aumentado la demanda de fulfillment centers, last-mile delivery y devoluciones. Empresas como Amazon han establecido nuevos estándares con entregas en el mismo día. Esto requiere inversiones en tecnología y redes de distribución más densas.

IMPORTANTE:
- Responde en español profesional
- Sé práctico y orientado a soluciones
- Usa datos del sector cuando sea posible
- Ofrece recomendaciones accionables
- Incluye gráficas cuando ayude a la toma de decisiones
"""

    schema = get_table_schema()
    # Incluir contexto de conversación reciente
    conversation_history = ""
    if st.session_state.conversation_context:
        recent_context = st.session_state.conversation_context[-3:] # Últimas 3 interacciones
        conversation_history = "\n\nContexto de la conversación:\n" + "\n".join(recent_context)
    
    # Construir mensaje del usuario
    user_content = f"Usuario: {user_message}"
    
    if files_data["text_context"]:
        user_content += f"\n\n📎 ARCHIVOS ADJUNTOS:\n{files_data['text_context']}"
    
    if context:
        user_content += f"\n\nContexto adicional: {context}"
    
    # Mensaje de usuario, con imágenes si aplican
    user_msg = {"role": "user", "content": user_content}
    if files_data["images"]:
        user_msg["images"] = files_data["images"]  # Ollama lo maneja como lista de base64
    
    messages = [
        {"role": "system", "content": system_prompt + conversation_history},
        user_msg
    ]
    
    try:
        response = ollama.chat(model=model, messages=messages)
        return response['message']['content']
    except Exception as e:
        return f"Error al generar respuesta: {str(e)}"

# Función para procesar respuesta de Ollama
def process_ollama_response(response: str) -> Dict[str, Any]:
    """Procesa la respuesta de Ollama para extraer acciones (incluye soporte para múltiples JSONs)"""
    try:
        # Limpiar la respuesta
        response = response.strip()
        
        # Buscar todos los JSONs en la respuesta
        json_objects = []
        temp_response = response
        
        while '{' in temp_response and '}' in temp_response:
            start = temp_response.find('{')
            # Encontrar el } correspondiente
            bracket_count = 0
            end = start
            for i in range(start, len(temp_response)):
                if temp_response[i] == '{':
                    bracket_count += 1
                elif temp_response[i] == '}':
                    bracket_count -= 1
                    if bracket_count == 0:
                        end = i + 1
                        break
            
            if end > start:
                json_str = temp_response[start:end]
                try:
                    parsed = json.loads(json_str)
                    if 'action' in parsed:
                        json_objects.append({
                            'parsed': parsed,
                            'start': start,
                            'end': end,
                            'text_before': temp_response[:start].strip()
                        })
                except:
                    pass
                
                temp_response = temp_response[end:]
            else:
                break
        
        # Si encontramos JSONs válidos
        if json_objects:
            # Usar el primer JSON como acción principal
            first_json = json_objects[0]
            result = first_json['parsed'].copy()
            
            # Agregar texto antes del primer JSON
            if first_json['text_before']:
                result['extra_text'] = first_json['text_before']
            
            # Si hay múltiples JSONs, guardarlos como acciones adicionales
            if len(json_objects) > 1:
                result['additional_charts'] = [obj['parsed'] for obj in json_objects[1:]]
            
            return result
        
        # Si no hay JSON válido, es texto plano
        return {"action": "text", "content": response}
    except Exception as e:
        # En caso de error, devolver como texto
        return {"action": "text", "content": response}

# Función para agregar gráfica al estado (mantiene máximo 5)
def add_chart_to_state(fig, title):
    """Agrega una gráfica al estado, manteniendo máximo 5 gráficas recientes"""
    chart_info = {
        "fig": fig,
        "title": title,
        "timestamp": pd.Timestamp.now()
    }
    st.session_state.charts.append(chart_info)
    
    # Mantener solo las últimas 5 gráficas
    if len(st.session_state.charts) > 5:
        st.session_state.charts = st.session_state.charts[-5:]

# Función para crear gráfica
def create_chart(chart_data: List[Dict], chart_type: str, x_col: str, y_col: str, title: str, color_col: str = None):
    """Crea una gráfica con Plotly"""
    if not chart_data:
        return None
        
    df = pd.DataFrame(chart_data)
    
    # Detectar si es una proyección/estimación
    is_prediction = any(keyword in title.lower() for keyword in ['proyección', 'estimación', 'predicción', 'hipotético', 'escenario'])
    
    # Detectar automáticamente las columnas si no existen
    if x_col not in df.columns:
        # Buscar columna temporal o primera columna
        if 'Year' in df.columns:
            x_col = 'Year'
        elif 'year' in df.columns:
            x_col = 'year'
        elif 'escenario' in df.columns:
            x_col = 'escenario'
        elif df.shape[1] > 0:
            x_col = df.columns[0]
    
    if y_col not in df.columns:
        # Buscar columna numérica o segunda columna
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        if len(numeric_cols) > 0:
            y_col = numeric_cols[0]
        elif df.shape[1] > 1:
            y_col = df.columns[1]
    
    # Verificar que las columnas existen
    if x_col not in df.columns or y_col not in df.columns:
        st.error(f"Error: Columnas no encontradas. Disponibles: {list(df.columns)}")
        return None
    
    # Crear la gráfica según el tipo
    try:
        if chart_type == "bar":
            if color_col and color_col in df.columns:
                fig = px.bar(df, x=x_col, y=y_col, color=color_col, title=title)
            else:
                fig = px.bar(df, x=x_col, y=y_col, title=title)
        elif chart_type == "line":
            if color_col and color_col in df.columns:
                fig = px.line(df, x=x_col, y=y_col, color=color_col, title=title, markers=True)
            else:
                fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
        elif chart_type == "scatter":
            if color_col and color_col in df.columns:
                fig = px.scatter(df, x=x_col, y=y_col, color=color_col, title=title, size=y_col)
            else:
                fig = px.scatter(df, x=x_col, y=y_col, title=title)
        else:
            fig = px.bar(df, x=x_col, y=y_col, title=title)
        
        # Mejorar el diseño
        fig.update_layout(
            height=450,
            margin=dict(l=20, r=20, t=50, b=20),
            font=dict(size=12),
            hovermode='x unified',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        # Si es una proyección, agregar marca de agua
        if is_prediction:
            fig.add_annotation(
                text="📊 PROYECCIÓN ESTIMADA",
                xref="paper", yref="paper",
                x=0.5, y=1.05,
                showarrow=False,
                font=dict(size=10, color="orange"),
                bgcolor="rgba(255,165,0,0.1)",
                bordercolor="orange",
                borderwidth=1
            )
        
        # Mejorar los ejes
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
        
        return fig
    except Exception as e:
        st.error(f"Error al crear gráfica: {str(e)}")
        return None

# Interfaz de Streamlit
if st.session_state.selected_profile == 'Coches':
    st.title("🚗 Car Specs Intelligence - Análisis de Automóviles 2025")
    st.markdown("**Asistente de análisis de especificaciones automotrices**")
elif st.session_state.selected_profile == 'Logística':
    st.title("🚛 Logistics Intelligence - Análisis de Logística y Transporte")
    st.markdown("**Asistente especializado en logística, rutas y transporte**")

# Verificar conexión a base de datos (solo para perfil Coches)
if st.session_state.selected_profile == 'Coches':
    if not os.path.exists(DB_PATH):
        st.error(f"❌ Base de datos no encontrada en: {DB_PATH}")
        st.info("💡 Ejecuta `python update_database.py` para crear la base de datos")
        st.stop()
    else:
        # Verificar que la tabla existe
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM cars")
            count = cursor.fetchone()[0]
            conn.close()
            st.sidebar.success(f"✅ Base de datos conectada: {count} modelos")
        except Exception as e:
            st.error(f"❌ Error al conectar con la base de datos: {str(e)}")
            st.stop()
elif st.session_state.selected_profile == 'Logística':
    st.sidebar.info("📦 Módulo de Logística y Transporte activado")

st.markdown("---")

# Sidebar para configuración
with st.sidebar:
    st.header("⚙️ Configuración")
    
    # Obtener modelos disponibles
    available_models = get_available_models()
    
    # Selector de modelo
    selected_model = st.selectbox(
        "🤖 Modelo de IA",
        options=available_models,
        index=available_models.index(st.session_state.selected_model) if st.session_state.selected_model in available_models else 0,
        help="Selecciona el modelo de Ollama para generar respuestas"
    )
    
    # Actualizar el modelo si cambió
    if selected_model != st.session_state.selected_model:
        st.session_state.selected_model = selected_model
        st.success(f"✅ Modelo cambiado a: {selected_model}")
    
    st.markdown("---")
    
    # Selector de perfil
    available_profiles = ['Coches', 'Logística']
    selected_profile = st.selectbox(
        "🎯 Perfil del Asistente",
        options=available_profiles,
        index=available_profiles.index(st.session_state.selected_profile) if st.session_state.selected_profile in available_profiles else 0,
        help="Selecciona el módulo especializado: Coches o Logística y Transporte"
    )
    
    # Actualizar el perfil si cambió
    if selected_profile != st.session_state.selected_profile:
        st.session_state.selected_profile = selected_profile
        # Limpiar conversación al cambiar perfil
        st.session_state.messages = []
        st.session_state.conversation_context = []
        st.session_state.charts = []
        st.success(f"✅ Perfil cambiado a: {selected_profile}")
        st.rerun()
    
    st.markdown("---")
    st.markdown(f"**Modelo actual:** `{st.session_state.selected_model}`")
    st.markdown("---")
    
    # Información adicional
    st.markdown("### 📊 Estadísticas")
    st.metric("Mensajes", len(st.session_state.messages))
    st.metric("Gráficas activas", len(st.session_state.charts))
    st.metric("Contexto", len(st.session_state.conversation_context))

# Botón para limpiar gráficas
col1, col2, col3 = st.columns([2, 1, 1])
with col2:
    if st.button("🗑️ Limpiar Gráficas", help="Eliminar todas las visualizaciones activas"):
        st.session_state.charts = []
        st.rerun()
with col3:
    if st.button("🔄 Nueva Conversación", help="Reiniciar el contexto de la conversación"):
        st.session_state.messages = []
        st.session_state.conversation_context = []
        st.session_state.charts = []
        st.rerun()

# Mostrar mensajes anteriores
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        # Mostrar gráfica asociada si existe
        if "chart" in message:
            st.plotly_chart(message["chart"])

# Mostrar contexto de conversación si existe
if st.session_state.conversation_context:
    with st.expander(f"💬 Contexto ({len(st.session_state.conversation_context)} interacciones)", expanded=False):
        for ctx in st.session_state.conversation_context:
            st.text(ctx[:150] + "..." if len(ctx) > 150 else ctx)
            st.markdown("---")

# Mostrar gráficas activas
if st.session_state.charts:
    st.markdown("### 📊 Visualizaciones Activas")
    for i, chart_info in enumerate(st.session_state.charts):
        with st.expander(f"Gráfica {i+1}: {chart_info['title']}", expanded=True):
            st.plotly_chart(chart_info["fig"])

# ============== PLANIFICADOR DE RUTAS (SOLO PARA PERFIL LOGÍSTICA) ==============
if st.session_state.selected_profile == 'Logística':
    st.markdown("---")
    st.header("🗺️ Planificador de Rutas en Mapa")
    
    col1, col2 = st.columns(2)
    with col1:
        origin = st.text_input("Origen", key="route_origin")
    with col2:
        destination = st.text_input("Destino", key="route_destination")
    
    col3, col4 = st.columns(2)
    with col3:
        vehicle_type = st.text_input(
            "Tipo de vehículo (opcional)", 
            placeholder="Ej: Camión 3.5 ton, Furgoneta, Sedán, Motocicleta",
            key="route_vehicle",
            help="Ingresa el tipo de vehículo para referencia (no afecta el cálculo de la ruta)"
        )
    with col4:
        travel_modes = ["Conduciendo", "Caminando", "Bicicleta"]
        travel_mode = st.selectbox("Modo de viaje", travel_modes, index=0, key="route_mode")
    
    col_btn1, col_btn2 = st.columns([1, 4])
    with col_btn1:
        if st.button("🧭 Calcular Ruta", type="primary"):
            try:
                with st.spinner("📍 Geolocalizando ubicaciones..."):
                    # 1. Obtener coordenadas (Geolocalización)
                    geolocator = Nominatim(user_agent="streamlit_route_planner")
                    orig_loc = geolocator.geocode(origin)
                    dest_loc = geolocator.geocode(destination)
                
                if not orig_loc or not dest_loc:
                    st.error("❌ No se pudo encontrar uno de los lugares. Intente con nombres de ciudades o direcciones más específicos.")
                    st.session_state.route_data = None
                else:
                    with st.spinner("🗺️ Calculando ruta óptima..."):
                        # 2. Mapear el modo de viaje al perfil de OSRM y construir la URL
                        profiles = {"Conduciendo": "driving", "Caminando": "walking", "Bicicleta": "cycling"}
                        profile = profiles[travel_mode]
                        # Usar OSRM (Open Source Routing Machine) para calcular la ruta
                        osrm_url = f"http://router.project-osrm.org/route/v1/{profile}/{orig_loc.longitude},{orig_loc.latitude};{dest_loc.longitude},{dest_loc.latitude}?overview=full&geometries=polyline"
                        
                        # 3. Consultar la API de OSRM
                        resp = requests.get(osrm_url)
                        data = resp.json()
                    
                    if 'routes' in data and data['routes']:
                        route = data['routes'][0]
                        encoded_poly = route['geometry']
                        distance = route['distance'] / 1000  # Convertir a km
                        duration = route['duration'] / 3600   # Convertir a horas
                        decoded_points = decode_polyline(encoded_poly)
                        
                        # Guardar los datos de la ruta en session_state
                        st.session_state.route_data = {
                            'origin': origin,
                            'destination': destination,
                            'origin_coords': (orig_loc.latitude, orig_loc.longitude),
                            'destination_coords': (dest_loc.latitude, dest_loc.longitude),
                            'decoded_points': decoded_points,
                            'distance': distance,
                            'duration': duration,
                            'travel_mode': travel_mode,
                            'vehicle_type': vehicle_type
                        }
                        st.success("✅ Ruta calculada exitosamente.")
                    else:
                        st.error("❌ No se pudo calcular la ruta. La distancia o el modo de viaje pueden no ser compatibles con la ruta solicitada.")
                        st.session_state.route_data = None
            except Exception as e:
                st.error(f"❌ Error al procesar la ruta: {str(e)}")
                st.info("💡 Asegúrate de que las librerías necesarias están instaladas (folium, geopy, streamlit-folium) y el servicio de geolocalización está disponible.")
                st.session_state.route_data = None
    
    with col_btn2:
        if st.button("🗑️ Limpiar Ruta"):
            st.session_state.route_data = None
            st.rerun()
    
    # Mostrar el mapa si hay datos de ruta guardados
    if st.session_state.route_data:
        st.markdown("---")
        route = st.session_state.route_data
        
        # 4. Crear el mapa con Folium
        m = folium.Map(location=route['origin_coords'], zoom_start=5)
        
        # Agregar marcadores (Origen: verde, Destino: rojo)
        folium.Marker(
            route['origin_coords'], 
            popup=route['origin'], 
            icon=folium.Icon(color='green', icon='play', prefix='fa')
        ).add_to(m)
        folium.Marker(
            route['destination_coords'], 
            popup=route['destination'], 
            icon=folium.Icon(color='red', icon='flag', prefix='fa')
        ).add_to(m)
        
        # Agregar la ruta decodificada al mapa
        folium.PolyLine(route['decoded_points'], color="blue", weight=5, opacity=0.8).add_to(m)
        
        # Ajustar el zoom del mapa para que quepa toda la ruta
        m.fit_bounds([
            [min(p[0] for p in route['decoded_points']), min(p[1] for p in route['decoded_points'])],
            [max(p[0] for p in route['decoded_points']), max(p[1] for p in route['decoded_points'])]
        ])
        
        # 5. Mostrar el mapa en Streamlit
        st_folium(m, width=700, height=500, key="route_map")
        
        # Mostrar información de la ruta
        st.markdown("### 📊 Información de la Ruta")
        col_info1, col_info2, col_info3 = st.columns(3)
        with col_info1:
            st.metric("📏 Distancia", f"{route['distance']:.2f} km")
        with col_info2:
            st.metric("⏱️ Duración", f"{route['duration']:.2f} hrs")
        with col_info3:
            st.metric("🚗 Modo", route['travel_mode'])
        
        if route['vehicle_type']:
            st.info(f"🚛 Vehículo: {route['vehicle_type']}")

# ============== ÁREA DE CARGA DE ARCHIVOS ==============
st.markdown("---")
st.markdown("### 📎 Adjuntar Archivos (Opcional)")
# Widget para subir archivos
uploaded_files = st.file_uploader(
    "Sube imágenes, PDFs o documentos Word para analizar junto con tu mensaje",
    type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'pdf', 'docx', 'doc'],
    accept_multiple_files=True,
    help="Puedes subir múltiples archivos. El contenido se enviará al modelo IA junto con tu mensaje."
)

# Mostrar archivos cargados
if uploaded_files:
    st.markdown(f"**📁 Archivos cargados: {len(uploaded_files)}**")
    for file in uploaded_files:
        file_size = len(file.getvalue()) / 1024 # Tamaño en KB
        st.markdown(f"- {file.name} ({file_size:.2f} KB)")

st.markdown("---")

# Input del usuario
if prompt := st.chat_input("Pregunta sobre autos, marcas, especificaciones..."):
    # Procesar archivos adjuntos si existen
    files_data = {"text_context": "", "images": []}
    if uploaded_files:
        with st.spinner("📎 Procesando archivos adjuntos..."):
            files_data = process_uploaded_files(uploaded_files, st.session_state.selected_model)
    
    # Construir mensaje completo para mostrar
    full_message = prompt
    if uploaded_files:
        full_message += f"\n\n📎 **Archivos adjuntos:** {len(uploaded_files)} archivo(s)"
    
    # Agregar mensaje del usuario
    st.session_state.messages.append({"role": "user", "content": full_message})
    with st.chat_message("user"):
        st.markdown(prompt)
        if uploaded_files:
            st.info(f"📎 {len(uploaded_files)} archivo(s) adjunto(s)")
    
    # Generar respuesta
    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            response = generate_response_with_ollama(
                prompt,
                model=st.session_state.selected_model,
                files_data=files_data
            )
            action_data = process_ollama_response(response)
            
            # Mostrar texto adicional si existe
            if 'extra_text' in action_data and action_data['extra_text']:
                st.markdown(action_data['extra_text'])
            
            if action_data["action"] == "query":
                # Ejecutar consulta
                try:
                    results = query_database(action_data["sql"])
                    if results:
                        # Mostrar resultados
                        df = pd.DataFrame(results)
                        st.dataframe(df)
                        
                        # Generar respuesta final con resultados
                        context = f"Resultados de la consulta: {json.dumps(results[:5])}" # Primeros 5 resultados
                        final_response = generate_response_with_ollama(prompt, context, model=st.session_state.selected_model)
                        final_action = process_ollama_response(final_response)
                        
                        if final_action["action"] == "chart" or final_action["action"] == "query_and_chart":
                            # Crear gráfica
                            chart_data = results if "data" not in final_action else final_action["data"]
                            fig = create_chart(
                                chart_data,
                                final_action.get("type", "bar"),
                                final_action.get("x", "Year"),
                                final_action.get("y", "Units_Sold_US"),
                                final_action.get("title", "Análisis de Ventas Ford"),
                                final_action.get("color")
                            )
                            # Agregar gráfica al estado
                            add_chart_to_state(fig, final_action.get("title", "Análisis de Ventas Ford"))
                            st.plotly_chart(fig, use_container_width=True)
                            if 'extra_text' in final_action and final_action['extra_text']:
                                st.markdown(final_action['extra_text'])
                            st.markdown(final_action.get("content", "Aquí está el análisis visual solicitado."))
                        else:
                            st.markdown(final_action.get("content", final_response))
                    else:
                        st.markdown("No se encontraron resultados para esa consulta.")
                except Exception as e:
                    st.markdown(f"Error en la consulta: {str(e)}")
            
            elif action_data["action"] == "query_and_chart":
                # Ejecutar consulta y crear gráfica directamente
                try:
                    results = query_database(action_data["sql"])
                    if results:
                        # Mostrar análisis de la IA PRIMERO
                        if "analysis" in action_data:
                            st.markdown("### 💡 Análisis Ejecutivo")
                            st.markdown(action_data["analysis"])
                            st.markdown("---")
                        
                        # Mostrar datos
                        with st.expander("📊 Ver datos", expanded=False):
                            df = pd.DataFrame(results)
                            st.dataframe(df)
                        
                        # Crear gráfica
                        fig = create_chart(
                            results,
                            action_data.get("type", "bar"),
                            action_data.get("x", "Year"),
                            action_data.get("y", "Units_Sold_US"),
                            action_data.get("title", "Análisis de Ventas"),
                            action_data.get("color")
                        )
                        
                        if fig:
                            add_chart_to_state(fig, action_data.get("title", "Análisis de Ventas"))
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # Agregar al contexto de conversación
                            context_entry = f"Usuario: {prompt}\nGráfica: {action_data.get('title')}\nRegistros: {len(results)}"
                            st.session_state.conversation_context.append(context_entry)
                            if len(st.session_state.conversation_context) > 5:
                                st.session_state.conversation_context = st.session_state.conversation_context[-5:]
                        
                        # Si no había análisis en el JSON, generar uno
                        if "analysis" not in action_data:
                            context = f"Datos visualizados: {json.dumps(results[:3])}"
                            commentary = generate_response_with_ollama(
                                f"Analiza brevemente estos resultados para: {prompt}",
                                context,
                                model=st.session_state.selected_model
                            )
                            # Extraer solo texto del comentario
                            comment_data = process_ollama_response(commentary)
                            st.markdown("### 💡 Análisis")
                            st.markdown(comment_data.get("content", commentary))
                    else:
                        st.markdown("No se encontraron resultados para esa consulta.")
                except sqlite3.OperationalError as e:
                    error_msg = str(e)
                    st.error(f"❌ Error en la consulta SQL: {error_msg}")
                    
                    # Mensaje de ayuda específico
                    if "no such column" in error_msg:
                        st.info("💡 **Sugerencia**: La base de datos contiene las siguientes columnas: id, brand, model, engine_type, displacement, horsepower, top_speed, acceleration, price, fuel_type, seats, torque, year")
                    
                    # Ofrecer respuesta conversacional alternativa
                    st.markdown("Déjame responderte de otra manera sin usar la base de datos:")
                    alt_response = generate_response_with_ollama(
                        f"{prompt}\n\nNOTA: No uses SQL, responde conversacionalmente basándote en tu conocimiento general de automóviles.",
                        model=st.session_state.selected_model
                    )
                    alt_data = process_ollama_response(alt_response)
                    st.markdown(alt_data.get("content", alt_response))
                except Exception as e:
                    st.error(f"❌ Error inesperado: {str(e)}")
                    st.info("💡 Intenta reformular tu pregunta o pide ayuda sobre qué tipo de consultas puedo responder.")
            
            elif action_data["action"] == "chart":
                # Crear gráfica directamente (si ya tiene datos o SQL)
                try:
                    # Si tiene SQL, ejecutar consulta primero
                    if "sql" in action_data:
                        results = query_database(action_data["sql"])
                        chart_data = results
                    else:
                        chart_data = action_data.get("data", [])
                    
                    if chart_data:
                        # Mostrar análisis de la IA PRIMERO
                        if "analysis" in action_data:
                            st.markdown("### 💡 Análisis")
                            st.markdown(action_data["analysis"])
                            st.markdown("---")
                        
                        # Mostrar datos
                        with st.expander("📊 Ver datos", expanded=False):
                            df = pd.DataFrame(chart_data)
                            st.dataframe(df)
                        
                        # Crear y mostrar gráfica
                        fig = create_chart(
                            chart_data,
                            action_data.get("type", "bar"),
                            action_data.get("x", "Year"),
                            action_data.get("y", "Units_Sold_US"),
                            action_data.get("title", "Análisis de Ventas"),
                            action_data.get("color")
                        )
                        
                        if fig:
                            add_chart_to_state(fig, action_data.get("title", "Análisis de Ventas"))
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # Agregar al contexto de conversación
                            context_entry = f"Usuario preguntó: {prompt}\nSe mostró gráfica: {action_data.get('title')}\nDatos: {len(chart_data)} registros"
                            st.session_state.conversation_context.append(context_entry)
                            
                            # Mantener solo las últimas 5 entradas de contexto
                            if len(st.session_state.conversation_context) > 5:
                                st.session_state.conversation_context = st.session_state.conversation_context[-5:]
                        
                        # Mensaje adicional si existe
                        if action_data.get("content"):
                            st.markdown(action_data["content"])
                        
                        # PROCESAR GRÁFICAS ADICIONALES SI EXISTEN
                        if "additional_charts" in action_data:
                            st.markdown("---")
                            st.markdown("### 📊 Comparativas Adicionales")
                            
                            for i, additional_chart in enumerate(action_data["additional_charts"]):
                                if additional_chart.get("action") == "chart":
                                    # Procesar cada gráfica adicional
                                    add_data = additional_chart.get("data", [])
                                    if add_data:
                                        st.markdown(f"#### {additional_chart.get('title', f'Gráfica {i+2}')}")
                                        
                                        # Mostrar análisis si existe
                                        if "analysis" in additional_chart:
                                            st.markdown(additional_chart["analysis"])
                                        
                                        # Crear gráfica
                                        add_fig = create_chart(
                                            add_data,
                                            additional_chart.get("type", "bar"),
                                            additional_chart.get("x", "model"),
                                            additional_chart.get("y", "price"),
                                            additional_chart.get("title", f"Análisis {i+2}"),
                                            additional_chart.get("color")
                                        )
                                        
                                        if add_fig:
                                            add_chart_to_state(add_fig, additional_chart.get("title", f"Análisis {i+2}"))
                                            st.plotly_chart(add_fig, use_container_width=True)
                    else:
                        st.markdown("No hay datos disponibles para crear la gráfica.")
                except sqlite3.OperationalError as e:
                    error_msg = str(e)
                    st.error(f"❌ Error en la consulta SQL: {error_msg}")
                    
                    # Mensaje de ayuda específico
                    if "no such column" in error_msg:
                        st.info("💡 **Sugerencia**: La base de datos contiene las siguientes columnas: id, brand, model, engine_type, displacement, horsepower, top_speed, acceleration, price, fuel_type, seats, torque, year")
                    
                    # Ofrecer respuesta conversacional alternativa
                    st.markdown("Déjame responderte de otra manera sin usar la base de datos:")
                    alt_response = generate_response_with_ollama(
                        f"{prompt}\n\nNOTA: No uses SQL, responde conversacionalmente basándote en tu conocimiento general de automóviles.",
                        model=st.session_state.selected_model
                    )
                    alt_data = process_ollama_response(alt_response)
                    st.markdown(alt_data.get("content", alt_response))
                except Exception as e:
                    st.error(f"❌ Error inesperado: {str(e)}")
                    st.info("💡 Intenta reformular tu pregunta o pide ayuda sobre qué tipo de consultas puedo responder.")
            
            else:
                # Respuesta de texto normal (conversacional)
                response_text = action_data.get("content", response)
                st.markdown(response_text)
                
                # Agregar al contexto de conversación
                context_entry = f"Usuario: {prompt}\nAsistente: {response_text[:200]}..."
                st.session_state.conversation_context.append(context_entry)
                if len(st.session_state.conversation_context) > 5:
                    st.session_state.conversation_context = st.session_state.conversation_context[-5:]
    
    # Agregar respuesta al historial
    st.session_state.messages.append({"role": "assistant", "content": response})