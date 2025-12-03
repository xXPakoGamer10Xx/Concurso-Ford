#!/bin/bash

# Script para iniciar Ford Sales Intelligence de forma rápida
# Uso: ./start.sh

echo "🚗 Iniciando Ford Sales Intelligence..."
echo ""

# Colores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar que Ollama esté corriendo
echo "📡 Verificando Ollama..."
if ! pgrep -x "ollama" > /dev/null; then
    echo -e "${YELLOW}⚠️  Ollama no está corriendo. Iniciándolo...${NC}"
    ollama serve &
    sleep 3
    echo -e "${GREEN}✅ Ollama iniciado${NC}"
else
    echo -e "${GREEN}✅ Ollama está corriendo${NC}"
fi

echo ""

# Verificar que exista el entorno virtual
if [ ! -d "env" ]; then
    echo -e "${RED}❌ Error: No se encuentra el entorno virtual 'env'${NC}"
    echo "Ejecuta primero: python3 -m venv env && source env/bin/activate && pip install -r requirements.txt"
    exit 1
fi

echo "🐍 Activando entorno virtual..."

# Activar entorno virtual y ejecutar Streamlit
cd "$(dirname "$0")"
source env/bin/activate

echo -e "${GREEN}✅ Entorno virtual activado${NC}"
echo ""

# Verificar que streamlit esté instalado
if ! command -v streamlit &> /dev/null; then
    echo -e "${RED}❌ Error: Streamlit no está instalado${NC}"
    echo "Instalando dependencias..."
    pip install -r requirements.txt
fi

echo "🚀 Iniciando aplicación Streamlit..."
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  Ford Sales Intelligence está listo!${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "📊 Abre tu navegador en: http://localhost:8501"
echo ""
echo "💡 Presiona Ctrl+C para detener el servidor"
echo ""

# Ejecutar Streamlit
streamlit run app.py

# Cleanup al salir
echo ""
echo "👋 Cerrando aplicación..."
deactivate 2>/dev/null || true
