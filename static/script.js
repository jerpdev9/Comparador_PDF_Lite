// Almacenar la carpeta seleccionada para cada panel
const carpetasSeleccionadas = { '1': '', '2': '' };

// Cargar lista de carpetas disponibles
async function cargarCarpetas() {
    try {
        const response = await fetch('/api/carpetas');
        const carpetas = await response.json();
        
        const select1 = document.getElementById('carpeta1');
        const select2 = document.getElementById('carpeta2');
        
        // Limpiar opciones existentes
        select1.innerHTML = '<option value="">Seleccione una carpeta...</option>';
        select2.innerHTML = '<option value="">Seleccione una carpeta...</option>';
        
        if (carpetas.length === 0) {
            const emptyOption1 = document.createElement('option');
            emptyOption1.value = '';
            emptyOption1.textContent = 'No hay carpetas disponibles';
            emptyOption1.disabled = true;
            select1.appendChild(emptyOption1);
            
            const emptyOption2 = document.createElement('option');
            emptyOption2.value = '';
            emptyOption2.textContent = 'No hay carpetas disponibles';
            emptyOption2.disabled = true;
            select2.appendChild(emptyOption2);
            return;
        }
        
        carpetas.forEach(carpeta => {
            const option1 = document.createElement('option');
            option1.value = carpeta;
            option1.textContent = carpeta;
            select1.appendChild(option1);
            
            const option2 = document.createElement('option');
            option2.value = carpeta;
            option2.textContent = carpeta;
            select2.appendChild(option2);
        });
        
        // Agregar event listeners
        select1.addEventListener('change', () => cargarPDFs('1', select1.value));
        select2.addEventListener('change', () => cargarPDFs('2', select2.value));
        
    } catch (error) {
        console.error('Error al cargar carpetas:', error);
    }
}

// Cargar PDFs de una carpeta
async function cargarPDFs(panel, carpeta) {
    const pdfSelector = document.getElementById(`pdfs${panel}`);
    const viewer = document.getElementById(`viewer${panel}`);
    
    // Guardar la carpeta seleccionada
    carpetasSeleccionadas[panel] = carpeta;
    
    if (!carpeta) {
        pdfSelector.innerHTML = '<option value="">Seleccione una carpeta primero...</option>';
        viewer.src = '';
        return;
    }
    
    try {
        const response = await fetch(`/api/pdfs/${encodeURIComponent(carpeta)}`);
        const pdfs = await response.json();
        
        pdfSelector.innerHTML = '';
        
        if (pdfs.length === 0) {
            pdfSelector.innerHTML = '<option value="">No hay PDFs en esta carpeta</option>';
        } else {
            pdfs.forEach(pdf => {
                const option = document.createElement('option');
                option.value = pdf;
                option.textContent = pdf;
                pdfSelector.appendChild(option);
            });
        }
        
        viewer.src = '';
        
    } catch (error) {
        console.error('Error al cargar PDFs:', error);
        pdfSelector.innerHTML = '<option value="">Error al cargar PDFs</option>';
    }
}

// Función para manejar la selección de PDF
function seleccionarPDF(panel) {
    const pdfSelector = document.getElementById(`pdfs${panel}`);
    const viewer = document.getElementById(`viewer${panel}`);
    const carpeta = carpetasSeleccionadas[panel];
    const pdfSeleccionado = pdfSelector.value;
    
    if (pdfSeleccionado && carpeta) {
        viewer.src = `/api/pdf/${encodeURIComponent(carpeta)}/${encodeURIComponent(pdfSeleccionado)}`;
    } else {
        viewer.src = '';
    }
}

// Inicializar la aplicación al cargar la página
document.addEventListener('DOMContentLoaded', function() {
    cargarCarpetas();
    // Configurar event listeners para los selectores de PDF
    document.getElementById('pdfs1').addEventListener('change', () => seleccionarPDF('1'));
    document.getElementById('pdfs2').addEventListener('change', () => seleccionarPDF('2'));
});

