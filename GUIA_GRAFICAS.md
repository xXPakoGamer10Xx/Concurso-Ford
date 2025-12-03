# 📊 Guía Rápida: Cómo Hacer que la IA Genere Gráficas

## ✅ Problema Resuelto

Los errores de importación de `streamlit` y `plotly.express` eran solo advertencias de VS Code. Las librerías están correctamente instaladas en el entorno virtual.

## 🎯 Mejoras Implementadas

### 1. **Generación Automática de Gráficas**
La IA ahora está configurada para crear gráficas automáticamente cuando consulta datos.

### 2. **Nuevo Tipo de Acción: `query_and_chart`**
La IA puede ejecutar consultas SQL y crear gráficas en un solo paso.

### 3. **Mejoras en el Prompt**
El sistema ahora instruye a la IA para que SIEMPRE cree visualizaciones cuando trabaja con datos numéricos.

## 📝 Ejemplos de Preguntas que Generan Gráficas Automáticamente

### Tendencias Temporales (Línea)
```
"¿Cómo han sido las ventas de Ford por año?"
"Muestra la evolución de ventas del F-Series"
"¿Cuál ha sido la tendencia de precios?"
```

### Comparaciones (Barras)
```
"Compara Ford vs Toyota vs Volkswagen"
"¿Qué modelos de Ford vendieron más en 2020?"
"Compara las ventas por segmento"
```

### Análisis de Correlación (Dispersión)
```
"Relación entre precio y ventas"
"¿Cómo se relaciona el MPG con las ventas?"
```

## 🚀 Cómo Usar la Aplicación

### 1. Iniciar Ollama
```bash
ollama serve
```

### 2. Ejecutar la Aplicación
```bash
cd /Users/franciscotapia/Desktop/Basura/Predicciones
./env/bin/python -m streamlit run app.py
```

### 3. Abrir en el Navegador
http://localhost:8501

## 💡 Tips para Obtener Mejores Gráficas

### ✅ Preguntas Específicas
- **Bueno**: "Muestra las ventas de Ford por año en una gráfica de líneas"
- **Mejor**: "¿Cómo han evolucionado las ventas del F-Series desde 2008?"

### ✅ Comparaciones Claras
- **Bueno**: "Compara las marcas"
- **Mejor**: "Compara las ventas totales de Ford, Toyota y Volkswagen"

### ✅ Solicitar Predicciones
- "¿Cómo proyectas las ventas de Ford para 2025?"
- "¿Qué tendencia ves en los SUVs híbridos?"

## 🔧 Solución de Problemas

### Errores de Importación en VS Code
Los errores de `streamlit` y `plotly.express` son solo advertencias de Pylance. Las librerías funcionan correctamente.

**Solución**: Se agregó configuración en `.vscode/settings.json` para que VS Code reconozca el entorno virtual.

### La IA No Genera Gráficas
**Posibles causas**:
1. Ollama no está corriendo
2. El modelo no está generando el JSON correcto
3. Los datos no tienen columnas numéricas

**Solución**: 
- Verifica que Ollama esté corriendo: `ollama list`
- Revisa los logs de Streamlit en la terminal
- Asegúrate de que tu pregunta sea específica sobre datos numéricos

### Gráfica No Se Muestra
**Solución**: 
- Limpia las gráficas con el botón "🗑️ Limpiar Gráficas"
- Recarga la página
- Verifica que los datos tengan columnas válidas para X e Y

## 📊 Tipos de Gráficas Disponibles

### 1. Líneas (`line`)
- Ideal para tendencias temporales
- Muestra evolución a lo largo del tiempo
- Ejemplo: Ventas por año

### 2. Barras (`bar`)
- Ideal para comparaciones
- Muestra diferencias entre categorías
- Ejemplo: Ventas por marca

### 3. Dispersión (`scatter`)
- Ideal para correlaciones
- Muestra relación entre dos variables
- Ejemplo: Precio vs Ventas

## 🎨 Características de las Gráficas

- **Colores Automáticos**: Por categoría cuando se especifica
- **Tooltips Interactivos**: Hover para ver detalles
- **Zoom y Pan**: Interacción con la gráfica
- **Descarga**: Botón para exportar como PNG
- **Responsive**: Se adapta al tamaño de la ventana

## 📈 Panel de Visualizaciones

- **Hasta 5 gráficas activas**: Las más recientes
- **Expandibles**: Click para ver/ocultar
- **Persistentes**: Se mantienen durante la sesión
- **Limpiar Todo**: Botón para resetear

## 🔥 Mejores Prácticas

1. **Sé Específico**: Menciona qué datos quieres ver
2. **Indica el Tipo**: Si prefieres barras, líneas o dispersión
3. **Especifica Períodos**: "entre 2020 y 2024" para filtrar
4. **Pide Comparaciones**: Ford vs competidores
5. **Solicita Insights**: "¿Qué recomendaciones tienes?"

¡Disfruta del asistente de IA con gráficas automáticas para Ford! 🚗📊✨
