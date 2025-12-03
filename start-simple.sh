#!/bin/bash
# Script simple para iniciar Ford Sales Intelligence

cd "$(dirname "$0")"
source env/bin/activate
streamlit run app.py
