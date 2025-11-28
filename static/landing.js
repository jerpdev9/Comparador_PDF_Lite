// Variable para almacenar el archivo ZIP seleccionado
let archivoZipSeleccionado = null;

// Cargar carpetas al iniciar
document.addEventListener('DOMContentLoaded', function() {
    cargarCarpetas();
    
    // Event listener para el select de carpetas
    const select = document.getElementById('carpetas-select');
    const botonContainer = document.getElementById('boton-eliminar-container');
    
    if (select) {
        select.addEventListener('change', function() {
            if (this.value) {
                // Agregar clase para oscurecer
                this.classList.add('selected');
                // Mostrar botón de eliminar
                botonContainer.style.display = 'block';
            } else {
                // Remover clase
                this.classList.remove('selected');
                // Ocultar botón de eliminar
                botonContainer.style.display = 'none';
            }
        });
    }
    
    // Event listener para cuando se selecciona un archivo ZIP
    document.getElementById('archivo-zip').addEventListener('change', function(e) {
        const archivo = e.target.files[0];
        if (archivo) {
            if (!archivo.name.toLowerCase().endsWith('.zip')) {
                mostrarMensaje('Por favor, selecciona un archivo ZIP', 'error');
                e.target.value = '';
                return;
            }
            archivoZipSeleccionado = archivo;
            document.getElementById('nombre-carpeta-container').style.display = 'block';
            // Sugerir nombre basado en el nombre del archivo ZIP
            const nombreSugerido = archivo.name.replace(/\.zip$/i, '');
            document.getElementById('nombre-carpeta-zip').value = nombreSugerido;
        }
    });
    
    // Permitir procesar con Enter
    document.getElementById('nombre-carpeta-zip').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            procesarZip();
        }
    });
});

// Cargar lista de carpetas disponibles
async function cargarCarpetas() {
    try {
        const response = await fetch('/api/carpetas');
        const carpetas = await response.json();
        
        const select = document.getElementById('carpetas-select');
        const botonContainer = document.getElementById('boton-eliminar-container');
        
        // Limpiar opciones existentes excepto la primera
        select.innerHTML = '<option value="">Seleccione una carpeta...</option>';
        
        if (carpetas.length === 0) {
            select.disabled = true;
            botonContainer.style.display = 'none';
            // Agregar mensaje cuando no hay carpetas
            const emptyOption = document.createElement('option');
            emptyOption.value = '';
            emptyOption.textContent = 'No hay carpetas con PDFs disponibles';
            emptyOption.disabled = true;
            select.appendChild(emptyOption);
            return;
        }
        
        select.disabled = false;
        
        carpetas.forEach(carpeta => {
            const option = document.createElement('option');
            option.value = carpeta;
            option.textContent = carpeta;
            select.appendChild(option);
        });
        
        // Ocultar botón si no hay selección
        if (!select.value) {
            botonContainer.style.display = 'none';
        }
        
    } catch (error) {
        console.error('Error al cargar carpetas:', error);
    }
}



// Eliminar carpeta seleccionada
async function eliminarCarpetaSeleccionada() {
    const select = document.getElementById('carpetas-select');
    const nombre = select.value;
    
    if (!nombre) {
        mostrarMensaje('Por favor, selecciona una carpeta', 'error');
        return;
    }
    
    if (!confirm(`¿Estás seguro de que deseas eliminar la carpeta "${nombre}" y todos sus PDFs? Esta acción no se puede deshacer.`)) {
        return;
    }
    
    try {
        const response = await fetch('/api/carpeta/eliminar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ carpeta: nombre })
        });
        
        let data;
        try {
            data = await response.json();
        } catch (jsonError) {
            // Si la respuesta no es JSON válido, intentar leer como texto
            const text = await response.text();
            console.error('Respuesta del servidor:', text);
            throw new Error('Error en la respuesta del servidor');
        }
        
        if (!response.ok && !data.success) {
            // Si hay un error HTTP pero la respuesta es JSON
            mostrarMensaje(data.message || 'Error al eliminar la carpeta', 'error');
            return;
        }
        
        if (data.success) {
            mostrarMensaje(data.message, 'success');
            // Limpiar selección
            select.value = '';
            select.classList.remove('selected');
            document.getElementById('boton-eliminar-container').style.display = 'none';
            // Recargar carpetas
            cargarCarpetas();
        } else {
            mostrarMensaje(data.message || 'Error al eliminar la carpeta', 'error');
        }
        
    } catch (error) {
        console.error('Error al eliminar carpeta:', error);
        // Verificar si la carpeta fue eliminada de todas formas
        // Recargar la lista para verificar
        setTimeout(() => {
            cargarCarpetas();
            const selectAfter = document.getElementById('carpetas-select');
            if (!selectAfter.value || selectAfter.value !== nombre) {
                // La carpeta ya no está en la lista, probablemente se eliminó
                mostrarMensaje('Carpeta eliminada (verificando estado...)', 'success');
                selectAfter.value = '';
                selectAfter.classList.remove('selected');
                document.getElementById('boton-eliminar-container').style.display = 'none';
            } else {
                mostrarMensaje('Error al eliminar la carpeta. Por favor, intenta nuevamente.', 'error');
            }
        }, 500);
    }
}

// Procesar archivo ZIP
async function procesarZip() {
    if (!archivoZipSeleccionado) {
        mostrarMensaje('Por favor, selecciona un archivo ZIP', 'error');
        return;
    }
    
    const nombreInput = document.getElementById('nombre-carpeta-zip');
    const nombreCarpeta = nombreInput.value.trim();
    
    if (!nombreCarpeta) {
        mostrarMensaje('Por favor, ingresa un nombre para la carpeta', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('archivo', archivoZipSeleccionado);
    formData.append('nombre_carpeta', nombreCarpeta);
    
    try {
        mostrarMensaje('Procesando archivo ZIP...', 'success');
        
        const response = await fetch('/api/zip/subir', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarMensaje(data.message, 'success');
            // Limpiar formulario
            document.getElementById('archivo-zip').value = '';
            nombreInput.value = '';
            document.getElementById('nombre-carpeta-container').style.display = 'none';
            archivoZipSeleccionado = null;
            // Recargar lista de carpetas
            cargarCarpetas();
        } else {
            mostrarMensaje(data.message, 'error');
        }
        
    } catch (error) {
        console.error('Error al procesar ZIP:', error);
        mostrarMensaje('Error al procesar el archivo ZIP', 'error');
    }
}

// Cancelar subida
function cancelarSubida() {
    document.getElementById('archivo-zip').value = '';
    document.getElementById('nombre-carpeta-zip').value = '';
    document.getElementById('nombre-carpeta-container').style.display = 'none';
    archivoZipSeleccionado = null;
    mostrarMensaje('', '');
}

// Mostrar mensaje
function mostrarMensaje(mensaje, tipo) {
    const mensajeDiv = document.getElementById('mensaje-subida');
    mensajeDiv.textContent = mensaje;
    mensajeDiv.className = `mensaje ${tipo}`;
    
    setTimeout(() => {
        mensajeDiv.className = 'mensaje';
    }, 5000);
}

// Escapar HTML para prevenir XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}


