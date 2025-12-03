# 🚀 Script de Inicio Rápido - start.sh

## 📋 Descripción

`start.sh` es un script bash que simplifica el inicio de la aplicación Ford Sales Intelligence, automatizando todas las verificaciones y configuraciones necesarias.

## 🎯 ¿Qué Hace?

El script ejecuta los siguientes pasos automáticamente:

1. **Verifica Ollama** 🔍
   - Comprueba si Ollama está corriendo
   - Si no está activo, lo inicia automáticamente
   - Espera 3 segundos para asegurar que esté listo

2. **Valida el Entorno Virtual** ✅
   - Verifica que existe el directorio `env/`
   - Muestra error claro si no encuentra el entorno
   - Proporciona instrucciones para crearlo

3. **Activa el Entorno** 🐍
   - Activa automáticamente el entorno virtual de Python
   - Configura todas las variables de entorno necesarias

4. **Verifica Dependencias** 📦
   - Comprueba que Streamlit esté instalado
   - Si falta, instala automáticamente las dependencias

5. **Inicia la Aplicación** 🚀
   - Ejecuta `streamlit run app.py`
   - Muestra mensajes de estado claros y coloridos
   - Te indica la URL para acceder

## 💻 Uso

### Primera vez

```bash
# Dar permisos de ejecución (solo una vez)
chmod +x start.sh
```

### Ejecutar

```bash
# Desde el directorio del proyecto
./start.sh
```

O con ruta completa:

```bash
# Desde cualquier ubicación
/Users/franciscotapia/Desktop/Basura/Predicciones/start.sh
```

## 📊 Salida del Script

Verás algo como esto:

```
🚗 Iniciando Ford Sales Intelligence...

📡 Verificando Ollama...
✅ Ollama está corriendo

🐍 Activando entorno virtual...
✅ Entorno virtual activado

🚀 Iniciando aplicación Streamlit...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Ford Sales Intelligence está listo!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 Abre tu navegador en: http://localhost:8501

💡 Presiona Ctrl+C para detener el servidor
```

## 🛑 Detener la Aplicación

Presiona `Ctrl + C` en la terminal donde está corriendo el script.

El script automáticamente:
- Cierra Streamlit correctamente
- Desactiva el entorno virtual
- Muestra un mensaje de despedida

## 🔧 Requisitos Previos

Antes de usar el script, asegúrate de tener:

1. **Python 3.8+** instalado
2. **Ollama** instalado en tu sistema
3. **Entorno virtual** creado:
   ```bash
   python3 -m venv env
   source env/bin/activate
   pip install -r requirements.txt
   ```

## ⚠️ Solución de Problemas

### Error: "Permission denied"

```bash
chmod +x start.sh
```

### Error: "No se encuentra el entorno virtual 'env'"

Crea el entorno virtual primero:

```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

### Error: "Ollama no responde"

Verifica que Ollama esté instalado:

```bash
ollama --version
```

Si no está instalado, descárgalo desde: https://ollama.ai

### Error: "Address already in use"

Otra instancia de Streamlit está corriendo. Ciérrala:

```bash
# Buscar el proceso
lsof -i :8501

# Matar el proceso (reemplaza PID)
kill -9 PID
```

O usa un puerto diferente editando el script:

```bash
streamlit run app.py --server.port 8502
```

## 🎨 Personalización

Puedes modificar el script para:

### Cambiar el Puerto

```bash
# Línea final del script
streamlit run app.py --server.port 8502
```

### Abrir el Navegador Automáticamente

```bash
# Agregar después de iniciar streamlit
open http://localhost:8501  # macOS
xdg-open http://localhost:8501  # Linux
start http://localhost:8501  # Windows (Git Bash)
```

### Configurar Variables de Entorno

```bash
# Antes de ejecutar streamlit
export STREAMLIT_THEME_BASE="dark"
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
```

## 📝 Código del Script

El script es completamente transparente. Puedes ver y modificar:

```bash
# Ver el contenido
cat start.sh

# Editar
nano start.sh
# o
code start.sh
```

## 🌟 Ventajas vs Inicio Manual

| Aspecto | Manual | Con start.sh |
|---------|--------|--------------|
| Pasos | 4-5 comandos | 1 comando |
| Verificaciones | Manual | Automáticas |
| Mensajes de error | Crípticos | Claros y coloridos |
| Activar entorno | Manual | Automático |
| Iniciar Ollama | Manual | Automático |
| Tiempo | ~30 segundos | ~5 segundos |

## 🔄 Integración con IDE

### VS Code

Agrega una tarea en `.vscode/tasks.json`:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Start Ford Sales",
      "type": "shell",
      "command": "./start.sh",
      "problemMatcher": [],
      "presentation": {
        "reveal": "always",
        "panel": "new"
      }
    }
  ]
}
```

### Alias de Bash/Zsh

Agrega a tu `~/.zshrc` o `~/.bashrc`:

```bash
alias ford-sales="cd /Users/franciscotapia/Desktop/Basura/Predicciones && ./start.sh"
```

Luego simplemente ejecuta:

```bash
ford-sales
```

## 📱 Crear Acceso Directo de Escritorio

### macOS

Crea un archivo `Ford Sales.command`:

```bash
#!/bin/bash
cd /Users/franciscotapia/Desktop/Basura/Predicciones
./start.sh
```

Dale permisos:

```bash
chmod +x "Ford Sales.command"
```

Haz doble clic para ejecutar.

## 🚀 Próximas Mejoras

Ideas para mejorar el script:

- [ ] Verificar versión de Python
- [ ] Actualizar dependencias automáticamente
- [ ] Mostrar logs de Ollama
- [ ] Opción para ejecutar en modo desarrollo
- [ ] Backup automático de la base de datos
- [ ] Verificar espacio en disco
- [ ] Mostrar estadísticas de uso

## 💡 Tips

1. **Ejecuta desde cualquier lugar**: Usa la ruta completa o crea un alias
2. **Monitorea logs**: Los mensajes te ayudan a diagnosticar problemas
3. **Personaliza colores**: Modifica las variables GREEN, YELLOW, RED
4. **Automatiza más**: Agrega tus propias verificaciones

---

**¿Problemas?** Abre un issue o revisa la sección de solución de problemas arriba.

**¿Sugerencias?** ¡Las contribuciones son bienvenidas! 🎉
