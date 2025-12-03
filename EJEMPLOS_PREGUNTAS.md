# 📝 Ejemplos de Preguntas - Car Specs Intelligence

Esta guía contiene ejemplos de preguntas que puedes hacer al asistente, organizadas por tipo.

## ✅ Mejoras Implementadas

### Manejo de Errores Mejorado
- ✅ Detección automática de columnas incorrectas en SQL
- ✅ Mensajes de error claros con sugerencias
- ✅ Respuesta conversacional alternativa cuando falla SQL
- ✅ Información sobre columnas disponibles en la base de datos

### System Prompt Actualizado
- ✅ Lista explícita de columnas disponibles
- ✅ Advertencia sobre columnas que NO existen (est_ventas, Units_Sold_US, etc.)
- ✅ Ejemplos actualizados con la estructura correcta de la base de datos
- ✅ Mejor contexto sobre marcas y tipos de combustible disponibles

## 🗣️ Preguntas Conversacionales (Sin Gráficas)

Estas preguntas el asistente las responderá de forma conversacional, sin generar SQL ni gráficas:

```
¿Qué diferencia hay entre un motor híbrido y eléctrico?

¿Vale la pena comprar un Ferrari?

¿Por qué Porsche tiene tantos modelos?

Recomiéndame un auto familiar económico

¿Qué marca es mejor para deportivos, BMW o Mercedes?

Explícame qué es el torque y cómo afecta el rendimiento

¿Cuál es la diferencia entre displacement y horsepower?

¿Por qué los autos eléctricos son más caros?

¿Qué significa 0-100 km/h en 3 segundos?

Dame consejos para comprar mi primer auto
```

## 📊 Preguntas con Visualizaciones

Estas preguntas generarán gráficas automáticamente:

### Comparaciones de Marcas

```
Muéstrame las marcas con más modelos

Compara BMW vs Mercedes en cantidad de modelos

Grafica las 5 marcas más representadas en la base de datos

¿Qué marcas tienen más modelos eléctricos?

Compara la potencia promedio de Ferrari vs Lamborghini
```

### Análisis por Tipo de Combustible

```
Compara precios promedio por tipo de combustible

Muéstrame la distribución de modelos por combustible

¿Cuántos modelos eléctricos hay vs híbridos?

Grafica el precio promedio de Electric vs Petrol

Compara el horsepower promedio por tipo de combustible
```

### Análisis de Rendimiento

```
¿Qué autos tienen más de 500 HP?

Muéstrame los 10 autos más potentes

Grafica los autos con mejor aceleración (0-100 km/h)

¿Qué modelos superan los 300 km/h de velocidad máxima?

Compara el torque de los 15 autos más potentes
```

### Análisis de Precios

```
Muéstrame los 10 autos más caros

Compara precios de Ferrari vs Rolls Royce

¿Qué marca tiene el precio promedio más alto?

Grafica la distribución de precios en autos de lujo

¿Cuáles son los autos más económicos por marca?
```

### Consultas Específicas por Marca

```
Muéstrame todos los modelos de Toyota

¿Cuántos modelos tiene Nissan en total?

Compara la potencia de todos los Porsche

Grafica los precios de los modelos de BMW

¿Qué modelos de Ford están disponibles?
```

### Análisis Combinados

```
Muéstrame autos eléctricos con más de 400 HP

¿Qué híbridos cuestan menos de $50,000?

Compara deportivos (>400 HP) por marca

Grafica autos de lujo (>$200,000) por potencia

¿Qué autos de menos de $30,000 tienen más de 200 HP?
```

## 🎯 Preguntas Técnicas Específicas

```
¿Cuál es el auto más rápido de menos de $100,000?

¿Qué modelos tienen más de 7 asientos?

Muéstrame autos con torque superior a 600 Nm

¿Qué marca ofrece más variedad en híbridos?

¿Cuál es el auto más económico con más de 300 HP?

¿Qué deportivos tienen mejor relación precio/potencia?

Compara la aceleración de los top 5 más caros

¿Qué autos eléctricos tienen el mejor rendimiento?
```

## 🔧 Consultas SQL Avanzadas (Para Usuarios Técnicos)

Si conoces SQL, puedes hacer consultas muy específicas:

```
Muéstrame autos con precio entre $50,000 y $100,000 ordenados por potencia

Compara el precio promedio de cada marca solo en autos de más de 400 HP

¿Cuál es la correlación entre displacement y horsepower?

Grafica la relación entre precio y velocidad máxima

Muéstrame marcas con más de 50 modelos y su precio promedio
```

## 📋 Columnas Disponibles

Recuerda que estas son las columnas exactas en la base de datos:

- `id` - ID único del modelo
- `brand` - Marca (Ferrari, Ford, Toyota, etc.)
- `model` - Modelo específico
- `engine_type` - Tipo de motor
- `displacement` - Cilindrada en cc
- `horsepower` - Potencia en HP
- `top_speed` - Velocidad máxima en km/h
- `acceleration` - Aceleración 0-100 km/h en segundos
- `price` - Precio en USD
- `fuel_type` - Tipo de combustible (Petrol, Diesel, Electric, Hybrid)
- `seats` - Número de asientos
- `torque` - Torque en Nm
- `year` - Año del modelo

## ⚠️ Columnas que NO Existen

Estas columnas causarán errores si las menciona el SQL:
- ❌ `Units_Sold_US` (era de la base de datos anterior)
- ❌ `Sales`, `est_ventas`, `ventas`
- ❌ `Year` (se llama `year` en minúscula)

## 💡 Tips para Mejores Resultados

1. **Sé específico**: "Muéstrame los 10 autos más potentes" es mejor que "Dime sobre autos potentes"

2. **Usa palabras clave**: "grafica", "muéstrame", "compara" activan visualizaciones

3. **Combina criterios**: "Autos eléctricos con más de 400 HP y menos de $100,000"

4. **Pide análisis**: El asistente puede interpretar los datos, no solo mostrarlos

5. **Prueba conversacional primero**: Si no estás seguro, pregunta de forma natural

## 🐛 Si Ves un Error

El sistema ahora maneja errores de forma inteligente:

1. **Te mostrará el error SQL** con explicación clara
2. **Te sugerirá las columnas correctas** si usaste una incorrecta
3. **Intentará responder de forma conversacional** como alternativa
4. **Te dará consejos** sobre cómo reformular la pregunta

### Ejemplo de Error Manejado:

**Pregunta incorrecta:**
```
"Si ese carro lo hiciera electrocutado crea una gráfica de cómo estimaras 
las ventas de ese carro ante los demás eléctricos de otras marcas"
```

**Problema:** 
- Intenta usar columna `est_ventas` que no existe
- La base de datos NO tiene datos de ventas, solo especificaciones

**Solución del sistema:**
1. ✅ Muestra error: "no such column: est_ventas"
2. ✅ Lista columnas disponibles
3. ✅ Ofrece respuesta conversacional alternativa
4. ✅ Explica que no hay datos de ventas, solo especificaciones técnicas

## 🎨 Tipos de Gráficas

El asistente puede crear:

- **Gráficas de barras** (`bar`) - Para comparaciones
- **Gráficas de líneas** (`line`) - Para tendencias
- **Gráficas de dispersión** (`scatter`) - Para correlaciones

Se seleccionan automáticamente según el tipo de datos.

## 📱 Ejemplo de Flujo Completo

```
Usuario: "Hola, necesito un auto deportivo pero no muy caro"

Asistente: [Responde conversacionalmente con recomendaciones]

Usuario: "Muéstrame gráficamente opciones entre $40,000 y $80,000 con más de 300 HP"

Asistente: [Genera SQL, crea gráfica, analiza resultados]

Usuario: "¿Cuál tiene mejor aceleración de esos?"

Asistente: [Usa contexto previo, responde específicamente]
```

## 🔄 Nueva Conversación

Si quieres empezar de cero:
- Usa el botón "🔄 Nueva Conversación" en la interfaz
- Esto limpiará el contexto y las gráficas

## 📚 Más Información

- **README.md** - Documentación completa del proyecto
- **GUIA_GRAFICAS.md** - Guía detallada sobre visualizaciones
- **COMPORTAMIENTO_ASISTENTE.md** - Cómo funciona el asistente

---

**Última actualización:** Octubre 2, 2025  
**Versión:** 2.0 con manejo mejorado de errores
