#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script GUI para configurar el entorno virtual y dependencias
Muestra una ventana con barra de progreso
"""

import sys
import os
import subprocess
import threading
import time
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import ttk
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False

def check_python_version():
    """Verifica que la versión de Python sea compatible"""
    if sys.version_info < (3, 7):
        return False, f"Se requiere Python 3.7 o superior. Versión actual: {sys.version}"
    return True, f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

def setup_venv(progress_callback=None, status_callback=None):
    """Configura el entorno virtual y las dependencias"""
    base_dir = Path(__file__).parent
    venv_dir = base_dir / "venv"
    requirements_file = base_dir / "requirements.txt"
    
    steps = []
    current_step = 0
    
    def update_progress(message, step_increment=0):
        nonlocal current_step
        if progress_callback:
            current_step += step_increment
            progress_callback(current_step, message)
        if status_callback:
            status_callback(message)
    
    # Paso 1: Verificar Python
    update_progress("Verificando Python...", 10)
    success, message = check_python_version()
    if not success:
        return False, message
    time.sleep(0.3)
    
    # Paso 2: Verificar/Crear venv
    update_progress("Verificando entorno virtual...", 10)
    
    if sys.platform == "win32":
        venv_python = venv_dir / "Scripts" / "python.exe"
        venv_pip = venv_dir / "Scripts" / "pip.exe"
    else:
        venv_python = venv_dir / "bin" / "python"
        venv_pip = venv_dir / "bin" / "pip"
    
    venv_exists = venv_dir.exists() and venv_python.exists()
    
    if not venv_exists:
        update_progress("Creando entorno virtual...", 10)
        try:
            subprocess.check_call([
                sys.executable, "-m", "venv", str(venv_dir)
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            time.sleep(0.5)
            # Actualizar rutas después de crear
            if sys.platform == "win32":
                venv_python = venv_dir / "Scripts" / "python.exe"
                venv_pip = venv_dir / "Scripts" / "pip.exe"
            else:
                venv_python = venv_dir / "bin" / "python"
                venv_pip = venv_dir / "bin" / "pip"
        except subprocess.CalledProcessError as e:
            return False, f"Error al crear el entorno virtual: {e}"
    else:
        update_progress("Entorno virtual encontrado", 10)
    time.sleep(0.3)
    
    # Paso 3: Actualizar pip
    update_progress("Actualizando pip...", 10)
    try:
        subprocess.check_call([
            str(venv_python), "-m", "pip", "install", "--upgrade", "pip", "--quiet"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        time.sleep(0.3)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        # No crítico, continuar
        pass
    
    # Paso 4: Instalar dependencias
    if requirements_file.exists():
        update_progress("Instalando dependencias...", 20)
        try:
            result = subprocess.run([
                str(venv_python), "-m", "pip", "install", "-r", str(requirements_file)
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                return False, f"Error al instalar dependencias: {result.stderr}"
            time.sleep(0.5)
        except Exception as e:
            return False, f"Error al instalar dependencias: {str(e)}"
    else:
        update_progress("requirements.txt no encontrado, saltando instalación", 20)
    time.sleep(0.3)
    
    # Paso 5: Verificar carpeta PDFs
    update_progress("Verificando carpeta PDFs...", 10)
    pdfs_dir = base_dir / "PDFs"
    pdfs_dir.mkdir(exist_ok=True)
    time.sleep(0.2)
    
    # Paso 6: Completado
    update_progress("Configuración completada", 20)
    time.sleep(0.3)
    
    return True, "Configuración completada exitosamente"

def run_setup_with_gui():
    """Ejecuta la configuración con interfaz gráfica"""
    root = tk.Tk()
    root.title("Comparador PDF Lite - Configuración")
    root.geometry("500px")
    root.resizable(False, False)
    
    # Centrar ventana
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (500 // 2)
    y = (root.winfo_screenheight() // 2) - (150 // 2)
    root.geometry(f"500x150+{x}+{y}")
    
    # Frame principal
    frame = ttk.Frame(root, padding="20")
    frame.pack(fill=tk.BOTH, expand=True)
    
    # Título
    title = ttk.Label(frame, text="Configurando Comparador PDF Lite...", font=("Arial", 12, "bold"))
    title.pack(pady=(0, 10))
    
    # Barra de progreso
    progress_var = tk.DoubleVar()
    progress_bar = ttk.Progressbar(frame, variable=progress_var, maximum=100, length=400)
    progress_bar.pack(pady=5)
    
    # Etiqueta de estado
    status_label = ttk.Label(frame, text="Iniciando...", font=("Arial", 9))
    status_label.pack(pady=5)
    
    result = [None, None]
    
    def update_progress(value, message):
        progress_var.set(value)
        root.update_idletasks()
    
    def update_status(message):
        status_label.config(text=message)
        root.update_idletasks()
    
    def run_setup():
        success, message = setup_venv(update_progress, update_status)
        result[0] = success
        result[1] = message
        
        if success:
            status_label.config(text="✓ " + message, foreground="green")
            progress_var.set(100)
            root.after(1000, root.destroy)
        else:
            status_label.config(text="✗ " + message, foreground="red")
            progress_var.set(100)
            root.after(3000, root.destroy)
    
    # Ejecutar configuración en hilo separado
    thread = threading.Thread(target=run_setup)
    thread.daemon = True
    thread.start()
    
    root.mainloop()
    
    return result[0], result[1]

def run_setup_console():
    """Ejecuta la configuración sin GUI (modo consola)"""
    print("=" * 60)
    print("  Configurando Comparador PDF Lite")
    print("=" * 60)
    print()
    
    success, message = setup_venv()
    
    if success:
        print(f"✓ {message}")
        print()
        return True
    else:
        print(f"✗ {message}")
        print()
        return False

if __name__ == "__main__":
    if GUI_AVAILABLE:
        success, message = run_setup_with_gui()
    else:
        success = run_setup_console()
    
    sys.exit(0 if success else 1)

