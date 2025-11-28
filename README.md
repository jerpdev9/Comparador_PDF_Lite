# Comparador PDF Lite

Aplicación web simple para comparar PDFs de dos carpetas diferentes. Permite gestionar carpetas de PDFs, subir archivos comprimidos (ZIP) y comparar documentos lado a lado.

## Requisitos Previos

- Python 3.7 o superior
- Navegador web moderno (Chrome, Firefox, Edge, Safari)

### Verificar Python

**Windows:**
```bash
python --version
```

**Mac / Linux:**
```bash
python3 --version
```

Si no tienes Python instalado, descárgalo desde [python.org](https://www.python.org/downloads/)

## Instalación

### ⚡ Instalación Rápida (Recomendada)

**No necesitas instalar nada manualmente.** Simplemente ejecuta el script `run.py` y este se encargará de todo:

- Verifica Python
- Instala dependencias automáticamente
- Crea carpetas necesarias
- Inicia la aplicación

Ve directamente a la sección [**Uso**](#uso) para ejecutar la aplicación.

### 📦 Instalación Manual (Opcional)

Si prefieres usar un entorno virtual manualmente:

#### Windows

1. **Abrir PowerShell o CMD** en la carpeta del proyecto

2. **Crear un entorno virtual:**
```bash
python -m venv venv
```

3. **Activar el entorno virtual:**
```bash
venv\Scripts\activate
```
   - Verás `(venv)` al inicio de la línea de comandos cuando esté activado

4. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

#### Mac / Linux

1. **Abrir Terminal** en la carpeta del proyecto

2. **Crear un entorno virtual:**
```bash
python3 -m venv venv
```

3. **Activar el entorno virtual:**
```bash
source venv/bin/activate
```
   - Verás `(venv)` al inicio de la línea de comandos cuando esté activado

4. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

## Uso

### Método Rápido (Recomendado) - Ejecutable Multiplataforma

El proyecto incluye scripts ejecutables que funcionan en todos los sistemas operativos:

**Windows:**
- **Opción 1 (Más fácil):** Doble clic en `run.bat`
- **Opción 2:** Ejecutar en CMD/PowerShell:
  ```bash
  python run.py
  ```

**Mac / Linux:**
- **Opción 1 (Más fácil):** Ejecutar en Terminal:
  ```bash
  chmod +x run.sh
  ./run.sh
  ```
- **Opción 2:** Ejecutar directamente:
  ```bash
  python3 run.py
  ```
  O hacer ejecutable y ejecutar:
  ```bash
  chmod +x run.py
  ./run.py
  ```

**El script automáticamente:**
- ✅ Verifica la versión de Python
- ✅ Instala las dependencias necesarias si no están instaladas
- ✅ Crea la carpeta PDFs si no existe
- ✅ Inicia el servidor web

**Abrir en el navegador:**
```
http://localhost:5000
```

💡 **Nota:** La primera vez que ejecutes el script, puede tardar un poco mientras instala las dependencias. Las siguientes veces será más rápido.

### Método Manual (Con Entorno Virtual)

Si prefieres usar un entorno virtual:

1. **Asegúrate de tener el entorno virtual activado** (verás `(venv)` en tu terminal)

2. **Ejecutar la aplicación:**
   - **Windows:**
   ```bash
   python app.py
   ```
   - **Mac / Linux:**
   ```bash
   python3 app.py
   ```

3. **Abrir en el navegador:**
   ```
   http://localhost:5000
   ```

### Gestión de Carpetas (Página de Inicio)

La aplicación se abre en la página de gestión donde puedes:

1. **Ver carpetas disponibles:**
   - Selecciona una carpeta del menú desplegable
   - La carpeta seleccionada se oscurecerá
   - Aparecerá un botón "Eliminar Carpeta" debajo

2. **Subir una nueva carpeta de PDFs:**
   - Haz clic en "Elegir archivo" y selecciona un archivo ZIP que contenga tus PDFs
   - Ingresa el nombre que deseas para la carpeta
   - Haz clic en "Crear Carpeta"
   - El sistema descomprimirá el ZIP y extraerá solo los archivos PDF

3. **Eliminar una carpeta:**
   - Selecciona la carpeta del menú desplegable
   - Haz clic en "Eliminar Carpeta"
   - Confirma la eliminación (esta acción no se puede deshacer)

4. **Ir al Comparador:**
   - Haz clic en el botón "Ir al Comparador" para abrir la herramienta de comparación

### Comparar PDFs

1. **Seleccionar carpetas:**
   - En el panel izquierdo, selecciona "Carpeta 1" del menú desplegable
   - En el panel derecho, selecciona "Carpeta 2" del menú desplegable

2. **Seleccionar PDFs:**
   - En cada panel, selecciona el PDF que deseas visualizar del menú desplegable "PDFs disponibles"
   - Los PDFs se mostrarán en los visores inferiores

3. **Comparar:**
   - Los visores muestran los PDFs en tamaño A4
   - Puedes hacer scroll en cada visor para ver el contenido completo
   - Compara los documentos lado a lado

4. **Volver a Gestión:**
   - Haz clic en "Gestión de Carpetas" en la esquina superior derecha para volver a la página de inicio

## Estructura del Proyecto

```
Comparador_PDF_Lite/
├── run.py                # ⭐ Script ejecutable multiplataforma (PRINCIPAL)
├── run.bat               # Script de ejecución para Windows
├── run.sh                 # Script de ejecución para Mac/Linux
├── app.py                 # Aplicación Flask principal
├── requirements.txt       # Dependencias del proyecto
├── README.md             # Este archivo
├── PDFs/                 # Carpeta donde se almacenan las carpetas de PDFs
│   ├── Carpeta1/
│   │   ├── archivo1.pdf
│   │   └── archivo2.pdf
│   └── Carpeta2/
│       └── archivo1.pdf
├── templates/            # Plantillas HTML
│   ├── index.html        # Página del comparador
│   └── landing.html      # Página de gestión
├── static/               # Archivos estáticos
│   ├── style.css         # Estilos del comparador
│   ├── landing.css       # Estilos de la página de gestión
│   ├── script.js         # JavaScript del comparador
│   ├── landing.js        # JavaScript de la página de gestión
│   └── logo.png         # Logo de la aplicación
└── venv/                 # Entorno virtual (opcional, se crea durante la instalación manual)
```

## Solución de Problemas

### Error: "python no se reconoce como comando"
- **Windows:** 
  - Usa `py` en lugar de `python`: `py run.py`
  - O ejecuta directamente `run.bat` con doble clic
- **Mac/Linux:** 
  - Usa `python3` en lugar de `python`: `python3 run.py`
  - O ejecuta `./run.sh` después de hacerlo ejecutable: `chmod +x run.sh`

### Error: "No se puede activar el entorno virtual"
- **Windows:** Asegúrate de ejecutar PowerShell o CMD como administrador
- **Mac/Linux:** Verifica que tengas permisos de ejecución: `chmod +x venv/bin/activate`

### Error: "Puerto 5000 ya está en uso"
- Cambia el puerto en `app.py` (línea final):
  ```python
  app.run(debug=True, port=5001)  # Cambia 5000 por otro puerto
  ```
- Luego accede a `http://localhost:5001`

### El logo no aparece
- Asegúrate de que el archivo `logo.png` esté en la carpeta `static/`
- Verifica que el archivo se llame exactamente `logo.png`

### No se ven las carpetas
- Verifica que exista la carpeta `PDFs/` en el directorio raíz del proyecto
- Asegúrate de que las carpetas dentro de `PDFs/` contengan al menos un archivo PDF

## Notas Importantes

- Las carpetas de PDFs se almacenan en la carpeta `PDFs/` del proyecto
- Solo se extraen archivos PDF de los ZIPs subidos
- El tamaño máximo de archivo ZIP es 500 MB
- Los PDFs se muestran en tamaño A4 para facilitar la comparación
- La aplicación funciona completamente en el navegador, no requiere instalación adicional

## Desactivar el Entorno Virtual

Cuando termines de usar la aplicación:

- **Windows:**
```bash
deactivate
```

- **Mac / Linux:**
```bash
deactivate
```

## Soporte

Para problemas o preguntas, revisa la sección de "Solución de Problemas" o consulta la documentación de Flask.

