# Car Specs Intelligence - Análisis de Automóviles 2025

> Proyecto desarrollado para el **Concurso de Innovación FORD**. Asistente conversacional con IA local (Ollama) que convierte preguntas en consultas SQL y gráficas interactivas. **Stack:** Python · Streamlit · SQLite · Plotly · Ollama · Folium.

Esta aplicación es un asistente inteligente que permite explorar y analizar especificaciones técnicas de **1,218 modelos** de automóviles de **37 marcas** diferentes (datos 2025), usando IA local con Ollama.

## Características Principales

- 🚗 **Base de Datos Completa**: 1,218 modelos de 37 marcas (Ferrari, Ford, Toyota, Nissan, BMW, Mercedes, Porsche, y muchas más)
- 🤖 **IA con Ollama**: Respuestas generadas por modelos de IA locales (Llama3, Gemma3, CodeLlama, etc.)
- 🔄 **Selector de Modelos**: Elige entre todos los modelos de Ollama que tengas instalados en tiempo real
- 📊 **Visualizaciones Interactivas**: Gráficas automáticas con Plotly que se mantienen visibles
- 💬 **Chat Inteligente**: El asistente sabe cuándo usar SQL/gráficas y cuándo responder conversacionalmente
- 🗄️ **SQLite Optimizada**: Base de datos con índices en marca, combustible y año para consultas rápidas
- 🔍 **Especificaciones Técnicas**: HP, Torque, Velocidad máxima, Aceleración 0-100, Precios, Tipo de combustible
- 📈 **Análisis Comparativos**: Compara marcas, modelos, tipos de combustible y rangos de precio
- 🎨 **Interfaz Moderna**: Diseño limpio con Streamlit, métricas en tiempo real y gestión de gráficas
- 🗺️ **Planificador de Rutas (Logística)**: Introduce ubicaciones de origen y destino para visualizar la ruta sobre un mapa interactivo

## 🚛 Módulo Logística y Rutas

Activa el perfil **Logística** desde la barra lateral para habilitar el planificador de rutas:

1. Escribe la ubicación de **origen** y **destino** (puedes usar direcciones, ciudades o puntos de interés).
2. Elige el **modo de viaje** (conduciendo, caminando o en bicicleta).
3. Pulsa **Calcular ruta** y obtén:
	- Trayectoria dibujada sobre un mapa interactivo (Leaflet + Folium).
	- Distancia y duración estimadas de la ruta.
	- Detalle de las ubicaciones geocodificadas y el modo elegido.

El cálculo usa servicios públicos de OpenStreetMap (Nominatim + OSRM). En caso de que una dirección no se encuentre o el servicio no esté disponible, la aplicación mostrará mensajes de ayuda con posibles causas y sugerencias.

## 🚀 Inicio Rápido

```bash
# Opción 1: Script completo con verificaciones (recomendado)
./start.sh

# Opción 2: Script minimalista
./start-simple.sh
```

**Primera vez:** `chmod +x start.sh start-simple.sh`

La aplicación se abrirá en `http://localhost:8501`

## 📊 Datos Incluidos

La base de datos contiene información actualizada de 2025:

### Distribución de Modelos
- **Total**: 1,218 modelos únicos
- **Marcas**: 37 fabricantes diferentes
- **Rango de potencia**: 85 HP - 963 HP
- **Rango de precios**: $12,000 - $1,100,000+

### Top 10 Marcas por Cantidad de Modelos
1. **Nissan** - 149 modelos
2. **Volkswagen** - 109 modelos
3. **Porsche** - 96 modelos
4. **Mazda** - 87 modelos
5. **Mercedes-Benz** - 82 modelos
6. **Ford** - 74 modelos
7. **BMW** - 69 modelos
8. **Audi** - 63 modelos
9. **Toyota** - 56 modelos
10. **Hyundai** - 54 modelos

### Tipos de Combustible
- **Petrol (Gasolina)**: 871 modelos
- **Diesel**: 106 modelos
- **Electric (Eléctrico)**: 97 modelos
- **Hybrid (Híbrido)**: 79 modelos
- **Otros**: 65 modelos

### Ejemplos Destacados
- **Ferrari SF90 Stradale**: 963 HP, $1,100,000 - El más potente
- **Rolls Royce Phantom**: 563 HP, $460,000 - Lujo extremo
- **Ford KA+**: 85 HP, $12,000-15,000 - Economía urbana
- **Porsche 911 Turbo S**: 640 HP - Deportivo icónico
- **Tesla Model S Plaid**: Eléctrico de alto rendimiento

## 💡 Ejemplos de Uso

### Preguntas Conversacionales (Sin gráficas)
```
Usuario: ¿Qué diferencia hay entre un motor híbrido y eléctrico?
Usuario: ¿Vale la pena comprar un Ferrari?
Usuario: Recomiéndame un auto familiar económico
Usuario: ¿Por qué Porsche tiene tantos modelos?
```

### Preguntas con Visualizaciones
```
Usuario: Muéstrame las marcas con más modelos
Usuario: Compara precios promedio por tipo de combustible
Usuario: ¿Qué autos tienen más de 500 HP?
Usuario: Grafica la distribución de precios de BMW
Usuario: Compara Toyota vs Honda en rendimiento
```

### Consultas Técnicas
```
Usuario: ¿Cuál es el auto más rápido de menos de $100,000?
Usuario: Muéstrame todos los híbridos de Toyota
Usuario: ¿Qué SUVs eléctricos hay disponibles?
Usuario: Compara la potencia de Ferrari vs Lamborghini
```

## 🛠️ Requisitos

### Dependencias Python
```bash
pip install -r requirements.txt
```

**Incluye:**
- streamlit
- pandas
- plotly
- ollama (Python client)
- sqlite3 (incluido en Python)
- folium (mapas interactivos)
- streamlit-folium (integración Folium + Streamlit)
- geopy (geocodificación OpenStreetMap)
- requests (consumo de API OSRM)

### Ollama
Debes tener Ollama instalado y corriendo:
```bash
# Verificar que Ollama esté corriendo
ollama list

# Si no tienes modelos, instala uno:
ollama pull llama3
ollama pull gemma3:12b
```

## 📁 Estructura de Archivos

```
Concurso-Ford/
├── app.py                    # Aplicación principal Streamlit
├── data.db                   # Base de datos SQLite con 1,218 modelos
├── update_database.py        # Script para actualizar la base de datos
├── requirements.txt          # Dependencias Python
├── start.sh                  # Script de inicio completo
├── start-simple.sh           # Script de inicio minimalista
├── README.md                 # Este archivo
├── GUIA_GRAFICAS.md         # Guía de gráficas
├── MEJORAS_CONVERSACION.md  # Mejoras del asistente
└── env/                      # Entorno virtual Python
```

## 🔧 Configuración Avanzada

### Actualizar Base de Datos
Si tienes un nuevo CSV con datos de autos:

```bash
# El script maneja múltiples encodings automáticamente
python update_database.py
```

El script:
- Crea backup automático de la base de datos actual
- Lee el CSV con detección automática de encoding (UTF-8, Latin-1, ISO-8859-1, CP1252)
- Limpia los datos (elimina unidades, maneja rangos)
- Crea tabla optimizada con índices
- Inserta todos los registros con barra de progreso
- Verifica la integridad de los datos

### Modelos de Ollama Recomendados

Para mejores resultados:
- **llama3:latest** - Modelo general balanceado
- **gemma3:12b** - Mejor razonamiento analítico
- **codellama:13b** - Mejor para consultas SQL complejas
- **llama3.2-vision:latest** - Si planeas agregar imágenes

### Personalizar el Asistente

Edita `app.py` línea ~62 para modificar el `system_prompt` y cambiar:
- Tono de las respuestas
- Enfoque (técnico, comercial, casual)
- Ejemplos de respuestas
- Reglas de comportamiento

## 🎯 Funcionalidades del Chat

### Selector de Modelos
- Panel lateral muestra todos tus modelos de Ollama instalados
- Cambio en tiempo real sin reiniciar la aplicación
- Métricas de uso (mensajes, gráficas, contexto)

### Gestión de Gráficas
- Hasta 5 gráficas activas simultáneas
- Botón "Limpiar Gráficas" para eliminar visualizaciones
- Botón "Nueva Conversación" para reiniciar contexto
- Expandibles para mejor organización

### Contexto Conversacional
- El asistente recuerda las últimas 3 interacciones
- Usa el contexto para respuestas más coherentes
- Se mantiene durante toda la sesión
- Se puede reiniciar cuando necesites

## 🐛 Solución de Problemas

### Ollama no detecta modelos
```bash
# Verificar servicio Ollama
brew services restart ollama
ollama list
```

### Error de base de datos
```bash
# La base de datos se recrea automáticamente si falta
# O puedes restaurar desde backup:
cp data_backup_*.db data.db
```

### Gráficas no se muestran
- Verifica que Plotly esté instalado: `pip install plotly`
- Revisa la consola de Streamlit para errores SQL
- Intenta con una pregunta más específica

### Script no ejecuta
```bash
# Dar permisos de ejecución
chmod +x start.sh start-simple.sh

# Ejecutar directamente con bash
bash start.sh
```

## 📚 Documentación Adicional

- [📜 SCRIPTS_INICIO.md](SCRIPTS_INICIO.md) - Comparación detallada de scripts de inicio
- [🤖 SELECTOR_MODELOS.md](SELECTOR_MODELOS.md) - Guía del selector de modelos Ollama
- [💬 COMPORTAMIENTO_ASISTENTE.md](COMPORTAMIENTO_ASISTENTE.md) - Cómo interactuar efectivamente
- [🚀 GUIA_START.md](GUIA_START.md) - Documentación completa de start.sh
- [📊 GUIA_GRAFICAS.md](GUIA_GRAFICAS.md) - Tipos de gráficas y ejemplos
- [🔧 MEJORAS_CONVERSACION.md](MEJORAS_CONVERSACION.md) - Mejoras implementadas

## 🎨 Capturas de Pantalla

### Interfaz Principal
- Chat conversacional con mensajes del usuario y asistente
- Panel lateral con selector de modelos y métricas
- Gráficas interactivas que se mantienen visibles

### Ejemplos de Gráficas
- Gráficas de barras para comparar marcas
- Gráficas de líneas para tendencias
- Gráficas de dispersión para correlaciones

### Selector de Modelos
- Lista desplegable con todos tus modelos
- Indicador del modelo actual en uso
- Cambio instantáneo sin perder conversación

## 🚀 Próximas Mejoras

- [ ] Agregar filtros por rango de precio
- [ ] Comparación lado a lado de hasta 4 modelos
- [ ] Exportar gráficas a PDF/PNG
- [ ] Modo "solo texto" sin SQL
- [ ] Historial de consultas favoritas
- [ ] Sugerencias automáticas de preguntas

## 📝 Licencia

Proyecto educativo para demostración de:
- Integración Streamlit + Ollama
- Consultas SQLite dinámicas con IA
- Visualizaciones interactivas con Plotly
- Gestión de contexto conversacional

## 👨‍💻 Autor

Creado como demostración de capacidades de IA local + análisis de datos.

---

**Versión**: 2.0 (Base de datos actualizada 2025)  
**Modelos soportados**: Todos los modelos compatibles con Ollama
