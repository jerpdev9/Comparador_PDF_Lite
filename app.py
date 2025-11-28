from flask import Flask, render_template, jsonify, send_file, request
import os
import shutil
import zipfile
import tempfile
from pathlib import Path
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Ruta base donde están las carpetas con PDFs
BASE_DIR = Path(__file__).parent
PDFS_DIR = BASE_DIR / 'PDFs'

# Asegurar que la carpeta PDFs existe
PDFS_DIR.mkdir(exist_ok=True)

# Configuración para subida de archivos
ALLOWED_EXTENSIONS = {'zip'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB para archivos ZIP

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/app')
def index():
    return render_template('index.html')

@app.route('/api/carpetas')
def get_carpetas():
    """Obtiene la lista de carpetas disponibles que contienen PDFs"""
    try:
        carpetas = []
        
        # Verificar que la carpeta PDFs existe
        if not PDFS_DIR.exists():
            PDFS_DIR.mkdir(parents=True, exist_ok=True)
            return jsonify([])
        
        if not PDFS_DIR.is_dir():
            return jsonify([])
        
        # Buscar carpetas dentro de PDFs
        try:
            items = os.listdir(PDFS_DIR)
        except (PermissionError, OSError) as e:
            return jsonify([])
        
        for item in items:
            item_path = PDFS_DIR / item
            if item_path.is_dir() and not item.startswith('.'):
                # Verificar que la carpeta contiene al menos un PDF
                tiene_pdfs = False
                try:
                    files = os.listdir(item_path)
                    for file in files:
                        if file.lower().endswith('.pdf'):
                            tiene_pdfs = True
                            break
                except (PermissionError, OSError):
                    continue
                
                if tiene_pdfs:
                    carpetas.append(item)
        
        return jsonify(sorted(carpetas))
    except Exception as e:
        return jsonify([])

@app.route('/api/pdfs/<carpeta>')
def get_pdfs(carpeta):
    """Obtiene la lista de PDFs en una carpeta"""
    carpeta_path = PDFS_DIR / carpeta
    if not carpeta_path.exists() or not carpeta_path.is_dir():
        return jsonify([])
    
    pdfs = []
    try:
        for file in os.listdir(carpeta_path):
            if file.lower().endswith('.pdf'):
                pdfs.append(file)
    except (PermissionError, OSError):
        return jsonify([])
    
    return jsonify(sorted(pdfs))

@app.route('/api/pdf/<carpeta>/<path:nombre_pdf>')
def serve_pdf(carpeta, nombre_pdf):
    """Sirve el archivo PDF"""
    pdf_path = PDFS_DIR / carpeta / nombre_pdf
    if pdf_path.exists() and pdf_path.is_file():
        return send_file(pdf_path, mimetype='application/pdf')
    return "PDF no encontrado", 404

@app.route('/api/carpeta/eliminar', methods=['POST'])
def eliminar_carpeta():
    """Elimina una carpeta y todos sus PDFs"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Datos no proporcionados'}), 400
        
        carpeta = data.get('carpeta')
        
        if not carpeta:
            return jsonify({'success': False, 'message': 'Nombre de carpeta no proporcionado'}), 400
        
        carpeta = carpeta.strip()
        if not carpeta:
            return jsonify({'success': False, 'message': 'Nombre de carpeta inválido'}), 400
        
        # Usar secure_filename para sanitizar el nombre
        carpeta_sanitizada = secure_filename(carpeta)
        if not carpeta_sanitizada or carpeta_sanitizada != carpeta:
            return jsonify({'success': False, 'message': 'Nombre de carpeta contiene caracteres inválidos'}), 400
        
        carpeta_path = PDFS_DIR / carpeta_sanitizada
        
        # Validar que la ruta está dentro de PDFS_DIR (seguridad)
        # Usar una validación más simple y robusta
        try:
            carpeta_abs = os.path.abspath(str(carpeta_path))
            pdfs_abs = os.path.abspath(str(PDFS_DIR))
            if not carpeta_abs.startswith(pdfs_abs):
                return jsonify({'success': False, 'message': 'Ruta inválida'}), 400
        except Exception as e:
            return jsonify({'success': False, 'message': f'Error al validar ruta: {str(e)}'}), 400
        
        # Verificar si la carpeta existe
        if not carpeta_path.exists():
            # Si la carpeta ya no existe, considerarlo éxito
            return jsonify({'success': True, 'message': 'Carpeta eliminada correctamente'})
        
        if not carpeta_path.is_dir():
            return jsonify({'success': False, 'message': 'La ruta no es una carpeta'}), 400
        
        # Eliminar la carpeta
        try:
            shutil.rmtree(str(carpeta_path))
        except Exception as e:
            return jsonify({'success': False, 'message': f'Error al eliminar carpeta: {str(e)}'}), 500
        
        # Verificar que se eliminó correctamente
        if carpeta_path.exists():
            return jsonify({'success': False, 'message': 'No se pudo eliminar completamente la carpeta'}), 500
        
        return jsonify({'success': True, 'message': 'Carpeta eliminada correctamente'})
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Error inesperado: {error_msg}'}), 500

@app.route('/api/carpeta/crear', methods=['POST'])
def crear_carpeta():
    """Crea una nueva carpeta"""
    data = request.get_json()
    nombre_carpeta = data.get('nombre')
    
    if not nombre_carpeta:
        return jsonify({'success': False, 'message': 'Nombre de carpeta no proporcionado'}), 400
    
    nombre_carpeta = secure_filename(nombre_carpeta.strip())
    
    if not nombre_carpeta:
        return jsonify({'success': False, 'message': 'Nombre de carpeta inválido'}), 400
    
    carpeta_path = PDFS_DIR / nombre_carpeta
    
    if carpeta_path.exists():
        return jsonify({'success': False, 'message': 'La carpeta ya existe'}), 400
    
    try:
        carpeta_path.mkdir(parents=True, exist_ok=False)
        return jsonify({'success': True, 'message': 'Carpeta creada correctamente'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error al crear carpeta: {str(e)}'}), 500

@app.route('/api/zip/subir', methods=['POST'])
def subir_zip():
    """Sube un archivo ZIP, lo descomprime y crea una carpeta con el nombre especificado"""
    if 'archivo' not in request.files:
        return jsonify({'success': False, 'message': 'No se proporcionó archivo'}), 400
    
    archivo = request.files['archivo']
    
    if archivo.filename == '':
        return jsonify({'success': False, 'message': 'No se seleccionó ningún archivo'}), 400
    
    if not allowed_file(archivo.filename):
        return jsonify({'success': False, 'message': 'El archivo debe ser un ZIP (.zip)'}), 400
    
    # Verificar tamaño del archivo
    archivo.seek(0, os.SEEK_END)
    size = archivo.tell()
    archivo.seek(0)
    
    if size > MAX_FILE_SIZE:
        return jsonify({'success': False, 'message': f'Archivo demasiado grande (máximo {MAX_FILE_SIZE // (1024*1024)}MB)'}), 400
    
    nombre_carpeta = request.form.get('nombre_carpeta', '').strip()
    if not nombre_carpeta:
        return jsonify({'success': False, 'message': 'No se proporcionó el nombre de la carpeta'}), 400
    
    nombre_carpeta = secure_filename(nombre_carpeta)
    
    if not nombre_carpeta:
        return jsonify({'success': False, 'message': 'Nombre de carpeta inválido'}), 400
    
    carpeta_destino = PDFS_DIR / nombre_carpeta
    
    if carpeta_destino.exists():
        return jsonify({'success': False, 'message': 'Ya existe una carpeta con ese nombre'}), 400
    
    # Crear directorio temporal para descomprimir
    temp_dir = None
    try:
        temp_dir = tempfile.mkdtemp()
        zip_path = Path(temp_dir) / secure_filename(archivo.filename)
        
        # Guardar el archivo ZIP temporalmente
        archivo.save(str(zip_path))
        
        # Verificar que es un ZIP válido
        if not zipfile.is_zipfile(zip_path):
            return jsonify({'success': False, 'message': 'El archivo no es un ZIP válido'}), 400
        
        # Descomprimir el ZIP
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Extraer a un directorio temporal
            extract_dir = Path(temp_dir) / 'extracted'
            extract_dir.mkdir()
            zip_ref.extractall(extract_dir)
        
        # Buscar PDFs en el directorio extraído
        pdfs_encontrados = []
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                if file.lower().endswith('.pdf'):
                    pdfs_encontrados.append(Path(root) / file)
        
        if not pdfs_encontrados:
            return jsonify({'success': False, 'message': 'No se encontraron archivos PDF en el ZIP'}), 400
        
        # Crear la carpeta destino
        carpeta_destino.mkdir(parents=True, exist_ok=True)
        
        # Mover solo los PDFs a la carpeta destino
        pdfs_movidos = 0
        for pdf_path in pdfs_encontrados:
            try:
                nombre_pdf = secure_filename(pdf_path.name)
                destino_pdf = carpeta_destino / nombre_pdf
                
                # Si ya existe un archivo con ese nombre, agregar un número
                contador = 1
                while destino_pdf.exists():
                    nombre_base = pdf_path.stem
                    extension = pdf_path.suffix
                    nombre_pdf = secure_filename(f"{nombre_base}_{contador}{extension}")
                    destino_pdf = carpeta_destino / nombre_pdf
                    contador += 1
                
                shutil.move(str(pdf_path), str(destino_pdf))
                pdfs_movidos += 1
            except Exception as e:
                continue
        
        if pdfs_movidos == 0:
            # Si no se movió ningún PDF, eliminar la carpeta creada
            if carpeta_destino.exists():
                shutil.rmtree(carpeta_destino)
            return jsonify({'success': False, 'message': 'No se pudieron extraer los PDFs del ZIP'}), 400
        
        return jsonify({
            'success': True,
            'message': f'Carpeta "{nombre_carpeta}" creada con {pdfs_movidos} PDF(s)',
            'carpeta': nombre_carpeta,
            'pdfs': pdfs_movidos
        })
        
    except zipfile.BadZipFile:
        return jsonify({'success': False, 'message': 'El archivo ZIP está corrupto'}), 400
    except Exception as e:
        # Limpiar en caso de error
        if carpeta_destino.exists():
            try:
                shutil.rmtree(carpeta_destino)
            except:
                pass
        return jsonify({'success': False, 'message': f'Error al procesar el ZIP: {str(e)}'}), 500
    finally:
        # Limpiar directorio temporal
        if temp_dir and Path(temp_dir).exists():
            try:
                shutil.rmtree(temp_dir)
            except:
                pass

if __name__ == '__main__':
    import webbrowser
    import threading
    import time
    
    def open_browser():
        """Abre el navegador predeterminado después de un breve delay"""
        time.sleep(1.5)
        webbrowser.open('http://localhost:5000')
    
    # Abrir navegador en un hilo separado
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)

