#!/bin/bash
# Script de ejecución para Mac y Linux
cd "$(dirname "$0")"

# Intentar con python3 primero, luego con python
if command -v python3 &> /dev/null; then
    python3 run.py
elif command -v python &> /dev/null; then
    python run.py
else
    echo "❌ Error: Python no encontrado"
    echo "   Por favor instala Python 3.7 o superior"
    exit 1
fi

