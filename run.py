#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de ejecución multiplataforma para Comparador PDF Lite
Funciona en Windows, Mac y Linux
"""

import sys
import os
import subprocess
import platform
import webbrowser
import threading
import time
from pathlib import Path

def print_header():
    """Imprime el encabezado de la aplicación"""
    print("=" * 60)
    print("  Comparador PDF Lite")
    print("=" * 60)
    print()

def check_python_version():
    """Verifica que la versión de Python sea compatible"""
    if sys.version_info < (3, 7):
        print("❌ Error: Se requiere Python 3.7 o superior")
        print(f"   Versión actual: {sys.version}")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} detectado")

def setup_environment():
    """Configura el entorno virtual usando setup_gui.py"""
    try:
        # Importar setup_gui como módulo
        import setup_gui
        
        # Verificar si GUI está disponible
        if setup_gui.GUI_AVAILABLE:
            # Ejecutar con GUI
            success, message = setup_gui.run_setup_with_gui()
            return success
        else:
            # Ejecutar sin GUI (modo consola)
            return setup_gui.run_setup_console()
    except ImportError:
        print("⚠️  Advertencia: No se pudo importar setup_gui.py")
        print("   Intentando ejecutar como script...")
        setup_script = Path(__file__).parent / "setup_gui.py"
        
        if not setup_script.exists():
            print("❌ Error: No se encontró setup_gui.py")
            return False
        
        try:
            result = subprocess.run([
                sys.executable, str(setup_script)
            ])
            return result.returncode == 0
        except Exception as e:
            print(f"❌ Error al ejecutar setup: {e}")
            return False
    except Exception as e:
        print(f"❌ Error al configurar entorno: {e}")
        return False

def venv_exists():
    """Verifica si el entorno virtual existe"""
    base_dir = Path(__file__).parent
    venv_dir = base_dir / "venv"
    
    if sys.platform == "win32":
        venv_python = venv_dir / "Scripts" / "python.exe"
    else:
        venv_python = venv_dir / "bin" / "python"
    
    return venv_python.exists()

def get_venv_python():
    """Obtiene la ruta al Python del venv"""
    base_dir = Path(__file__).parent
    venv_dir = base_dir / "venv"
    
    if sys.platform == "win32":
        venv_python = venv_dir / "Scripts" / "python.exe"
    else:
        venv_python = venv_dir / "bin" / "python"
    
    if venv_python.exists():
        return str(venv_python)
    return None

def check_pdfs_directory():
    """Verifica que exista la carpeta PDFs"""
    pdfs_dir = Path(__file__).parent / "PDFs"
    if not pdfs_dir.exists():
        print("📁 Creando carpeta PDFs...")
        pdfs_dir.mkdir(exist_ok=True)
        print("✓ Carpeta PDFs creada")
    else:
        print("✓ Carpeta PDFs encontrada")

def open_browser():
    """Abre el navegador predeterminado después de un breve delay"""
    time.sleep(1.5)  # Esperar a que el servidor se inicie
    url = "http://localhost:5000"
    print(f"🌐 Abriendo navegador en {url}...")
    webbrowser.open(url)


def main():
    """Función principal"""
    # Cambiar al directorio del script
    os.chdir(Path(__file__).parent)
    
    print_header()
    
    # Verificar Python
    check_python_version()
    print()
    
    # Verificar si el venv existe
    if not venv_exists():
        print("📦 El entorno virtual no existe. Configurando...")
        print()
        # Configurar entorno virtual (con GUI)
        # La GUI se mostrará automáticamente si está disponible
        if not setup_environment():
            print("❌ Error en la configuración del entorno")
            sys.exit(1)
        print()
    else:
        print("✓ Entorno virtual encontrado")
        print()
    
    # Verificar carpeta PDFs
    check_pdfs_directory()
    print()
    
    # Obtener Python del venv
    venv_python = get_venv_python()
    if not venv_python:
        print("❌ Error: No se encontró el entorno virtual")
        print("   Por favor, ejecuta setup_gui.py manualmente")
        sys.exit(1)
    
    # Ejecutar aplicación usando el venv
    print("🚀 Iniciando servidor...")
    print()
    print("=" * 60)
    print("  La aplicación está disponible en:")
    print("  http://localhost:5000")
    print("=" * 60)
    print()
    print("💡 Presiona Ctrl+C para detener el servidor")
    print()
    
    # Abrir navegador en un hilo separado
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Ejecutar aplicación usando el venv
    try:
        subprocess.run([venv_python, "app.py"])
    except KeyboardInterrupt:
        print()
        print("👋 Servidor detenido. ¡Hasta luego!")
    except Exception as e:
        print(f"❌ Error al iniciar la aplicación: {e}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 ¡Hasta luego!")
        sys.exit(0)

