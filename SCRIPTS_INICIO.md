# 🎬 Scripts de Inicio

Este directorio incluye varios scripts para facilitar el inicio de la aplicación Ford Sales Intelligence.

## 📜 Scripts Disponibles

### 1️⃣ start.sh (Recomendado)

**Script completo con verificaciones automáticas**

```bash
./start.sh
```

**Características:**
- ✅ Verifica e inicia Ollama automáticamente
- ✅ Valida el entorno virtual
- ✅ Activa el entorno de Python
- ✅ Verifica dependencias instaladas
- ✅ Muestra mensajes coloridos y claros
- ✅ Inicia Streamlit
- ✅ Cleanup al salir

**Ideal para:** Uso diario, presentaciones, demostración a clientes

---

### 2️⃣ start-simple.sh

**Script minimalista sin verificaciones**

```bash
./start-simple.sh
```

**Características:**
- 🚀 Inicia directamente sin verificaciones
- 🎯 Solo 3 líneas de código
- ⚡ Más rápido (si todo está configurado)

**Ideal para:** Desarrollo, cuando sabes que todo funciona

---

## 🆚 Comparación

| Característica | start.sh | start-simple.sh |
|----------------|----------|-----------------|
| Líneas de código | ~70 | 3 |
| Verifica Ollama | ✅ | ❌ |
| Verifica entorno | ✅ | ❌ |
| Mensajes coloridos | ✅ | ❌ |
| Manejo de errores | ✅ | ❌ |
| Velocidad | Normal | Rápido |
| Para principiantes | ✅ | ❌ |
| Para desarrollo | ✅ | ✅ |

## 🚀 Inicio Rápido

### Primera Vez

```bash
# Dar permisos de ejecución
chmod +x start.sh
chmod +x start-simple.sh
```

### Uso Normal

```bash
# Opción 1: Script completo (recomendado)
./start.sh

# Opción 2: Script simple
./start-simple.sh
```

## 💻 Comandos Manuales Equivalentes

Si prefieres hacerlo manual:

```bash
# 1. Activar entorno
source env/bin/activate

# 2. Iniciar aplicación
streamlit run app.py
```

## 📋 Requisitos Previos

Ambos scripts requieren:

1. **Entorno virtual creado**: `env/`
2. **Dependencias instaladas**: `pip install -r requirements.txt`
3. **Ollama instalado** (start.sh lo verifica/inicia automáticamente)

## 🎯 ¿Cuál Elegir?

### Usa `start.sh` si:
- Es tu primera vez usando la aplicación
- Quieres diagnóstico automático de problemas
- Vas a hacer una demostración
- Prefieres seguridad sobre velocidad
- Eres nuevo en la línea de comandos

### Usa `start-simple.sh` si:
- Ya tienes todo configurado
- Sabes que Ollama está corriendo
- Quieres iniciar lo más rápido posible
- Prefieres código minimalista
- Eres desarrollador experimentado

## 🔧 Personalización

### Modificar Puerto

Edita el script y cambia la última línea:

```bash
# Puerto personalizado
streamlit run app.py --server.port 8502
```

### Abrir Navegador Automáticamente

Agrega antes de la última línea:

```bash
# macOS
open http://localhost:8501 &

# Linux
xdg-open http://localhost:8501 &

# Windows (Git Bash)
start http://localhost:8501
```

### Modo Desarrollo

Agrega flags de desarrollo:

```bash
streamlit run app.py --server.runOnSave true --server.fileWatcherType poll
```

## 🌟 Crear Alias Global

Para ejecutar desde cualquier carpeta:

```bash
# Agrega a ~/.zshrc o ~/.bashrc
alias ford-sales="cd /ruta/al/proyecto && ./start.sh"
alias ford-dev="cd /ruta/al/proyecto && ./start-simple.sh"
```

Luego usa:

```bash
ford-sales  # Inicio completo
ford-dev    # Inicio rápido
```

## 📱 Acceso Directo de Escritorio

### macOS

1. Crea `Ford Sales.command`:
   ```bash
   #!/bin/bash
   cd /Users/franciscotapia/Desktop/Basura/Predicciones
   ./start.sh
   ```

2. Dale permisos:
   ```bash
   chmod +x "Ford Sales.command"
   ```

3. Haz doble clic para ejecutar

### Linux

1. Crea `ford-sales.desktop`:
   ```ini
   [Desktop Entry]
   Type=Application
   Name=Ford Sales Intelligence
   Exec=/ruta/al/proyecto/start.sh
   Terminal=true
   Icon=utilities-terminal
   ```

2. Dale permisos:
   ```bash
   chmod +x ford-sales.desktop
   ```

## ⚠️ Solución de Problemas

### "Permission denied"
```bash
chmod +x start.sh start-simple.sh
```

### "No such file or directory: env/bin/activate"
```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

### "Ollama not found" (solo start.sh)
```bash
# macOS
brew install ollama

# O descarga desde: https://ollama.ai
```

### "Address already in use"
```bash
# Encuentra el proceso
lsof -i :8501

# Mata el proceso
kill -9 <PID>

# O usa otro puerto
streamlit run app.py --server.port 8502
```

## 📚 Documentación Adicional

- **GUIA_START.md**: Documentación completa de start.sh
- **README.md**: Documentación general del proyecto
- **SELECTOR_MODELOS.md**: Guía del selector de modelos de IA

## 🎓 Tutoriales

### Para Principiantes

```bash
# 1. Navega al proyecto
cd /Users/franciscotapia/Desktop/Basura/Predicciones

# 2. Da permisos (solo primera vez)
chmod +x start.sh

# 3. Ejecuta
./start.sh

# 4. Abre el navegador en http://localhost:8501
```

### Para Desarrolladores

```bash
# Inicio rápido
./start-simple.sh

# O directo
source env/bin/activate && streamlit run app.py
```

## 💡 Tips Profesionales

1. **Usa tmux/screen**: Para mantener la app corriendo en background
   ```bash
   tmux new -s ford-sales
   ./start.sh
   # Ctrl+B luego D para detach
   ```

2. **Logs detallados**:
   ```bash
   streamlit run app.py --logger.level=debug
   ```

3. **Auto-reload en desarrollo**:
   ```bash
   streamlit run app.py --server.runOnSave true
   ```

4. **Múltiples instancias**:
   ```bash
   streamlit run app.py --server.port 8502
   streamlit run app.py --server.port 8503
   ```

## 🔄 Actualizaciones

Los scripts se actualizan automáticamente cuando hagas `git pull`. No necesitas reconfigurar nada.

---

**¿Dudas?** Consulta la documentación completa en los archivos MD del proyecto.

**¿Sugerencias?** ¡Abre un issue o contribuye con mejoras! 🚀
