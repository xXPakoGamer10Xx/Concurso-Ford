# Selector de Modelos de Ollama

## 🎯 Nueva Funcionalidad

La aplicación ahora incluye un **selector de modelos de IA** en la barra lateral que te permite elegir entre todos los modelos de Ollama que tengas instalados en tu sistema.

## 📍 Ubicación

El selector se encuentra en la **barra lateral izquierda** de la aplicación, en la sección "⚙️ Configuración".

## 🚀 Cómo Usar

1. **Iniciar la aplicación**:
   ```bash
   streamlit run app.py
   ```

2. **Ver modelos disponibles**:
   - Abre la barra lateral (si no está visible, haz clic en la flecha `>` en la esquina superior izquierda)
   - Verás un dropdown con el título "🤖 Modelo de IA"

3. **Seleccionar un modelo**:
   - Haz clic en el dropdown
   - Elige el modelo que deseas usar
   - La aplicación confirmará el cambio con un mensaje verde

4. **Continuar conversando**:
   - Todos los mensajes nuevos usarán el modelo seleccionado
   - El historial previo se mantiene intacto

## 📊 Estadísticas en Tiempo Real

La barra lateral también muestra:
- **Mensajes**: Cantidad de mensajes en la conversación actual
- **Gráficas activas**: Número de visualizaciones visibles
- **Contexto**: Cantidad de interacciones en el contexto

## 🔄 Instalar Nuevos Modelos

Para agregar más modelos a tu selección:

```bash
# Ver modelos instalados
ollama list

# Instalar un nuevo modelo
ollama pull <nombre-del-modelo>
```

### Modelos Recomendados

- **llama3:latest** (por defecto) - Excelente para análisis general
- **mistral:latest** - Rápido y eficiente
- **codellama:latest** - Especializado en código y SQL
- **phi:latest** - Ligero y rápido
- **llama2:latest** - Alternativa estable

## ⚙️ Características Técnicas

### Detección Automática
- La aplicación detecta automáticamente todos los modelos instalados usando `ollama.list()`
- Si no puede conectarse a Ollama, usa `llama3:latest` como predeterminado

### Estado Persistente
- El modelo seleccionado se guarda en `st.session_state.selected_model`
- Se mantiene durante toda la sesión
- Se reinicia cuando cierras y vuelves a abrir la aplicación

### Manejo de Errores
- Si un modelo no está disponible, muestra una advertencia
- Automáticamente selecciona el primer modelo disponible
- Proporciona feedback visual cuando cambias de modelo

## 💡 Consejos de Uso

### Elige el Modelo Según tu Necesidad

- **Análisis rápido**: Usa modelos ligeros como `phi` o `mistral`
- **Análisis profundo**: Usa `llama3` o modelos más grandes
- **Consultas SQL complejas**: Prueba `codellama`
- **Conversación natural**: `llama3` es ideal

### Experimenta con Diferentes Modelos

Cada modelo tiene sus fortalezas:
- Algunos son mejores para generar SQL
- Otros son mejores para análisis narrativo
- Prueba varios para encontrar tu favorito

### Cambia de Modelo Durante la Conversación

- Puedes cambiar el modelo en cualquier momento
- El historial se mantiene
- Solo los mensajes nuevos usarán el nuevo modelo

## 🐛 Solución de Problemas

### El dropdown está vacío
```bash
# Verifica que Ollama esté corriendo
ollama serve

# Instala al menos un modelo
ollama pull llama3:latest
```

### Error al cambiar modelo
- Asegúrate de que el modelo esté completamente descargado
- Reinicia Ollama si es necesario
- Verifica que no haya conflictos de versión

### No veo la barra lateral
- Haz clic en la flecha `>` en la esquina superior izquierda
- O presiona `[` en tu teclado

## 📝 Notas Importantes

1. **El modelo solo afecta mensajes nuevos**: Los mensajes anteriores fueron generados con el modelo que estaba activo en ese momento.

2. **Rendimiento**: Modelos más grandes ofrecen mejor calidad pero son más lentos.

3. **Memoria**: Asegúrate de tener suficiente RAM para el modelo seleccionado.

4. **Contexto**: El contexto de conversación se mantiene independientemente del modelo.

## 🎨 Interfaz Visual

```
┌─────────────────────────────┐
│ ⚙️ Configuración            │
├─────────────────────────────┤
│ 🤖 Modelo de IA            │
│ ┌─────────────────────────┐│
│ │ llama3:latest        ▼ ││
│ └─────────────────────────┘│
│                             │
│ ──────────────────────────  │
│ Modelo actual:              │
│ `llama3:latest`             │
│ ──────────────────────────  │
│                             │
│ 📊 Estadísticas             │
│ Mensajes: 5                 │
│ Gráficas activas: 2         │
│ Contexto: 3                 │
└─────────────────────────────┘
```

¡Disfruta de la flexibilidad de elegir el modelo perfecto para cada análisis! 🚀
