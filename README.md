# Video Editor Linux

Editor de video moderno para Linux con interfaz limpia y legible.

## Características

- **Interfaz Moderna**: Diseño oscuro limpio y fácil de usar
- **Timeline Interactivo**: Línea de tiempo con tracks de video y audio
- **Preview en Tiempo Real**: Visualización del video con controles de reproducción
- **Herramientas de Edición**: Recorte, copiar, pegar, eliminar
- **Efectos**: Ajuste de brillo, contraste, saturación y velocidad
- **Exportación Flexible**: Múltiples formatos (MP4, WebM, AVI, MOV)
- **Control de Calidad**: Ajuste de resolución y bitrate

## Requisitos

- Python 3.8 o superior
- FFmpeg (instalado en el sistema)
- Sistema Linux

## Instalación

### 1. Instalar dependencias de Python

```bash
cd video-editor-linux
pip install -r requirements.txt
```

### 2. Instalar FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Fedora:**
```bash
sudo dnf install ffmpeg
```

**Arch Linux:**
```bash
sudo pacman -S ffmpeg
```

## Uso

### Ejecutar la aplicación

```bash
python main.py
```

### Importar un video

1. Haz clic en el botón "📁 Importar Video" en el panel izquierdo
2. Selecciona un archivo de video (MP4, AVI, MOV, MKV, WebM)
3. El video aparecerá en el preview y en el timeline

### Editar video

**Recortar:**
1. Usa los controles de "Inicio" y "Fin" en el panel de edición
2. Haz clic en "Aplicar Recorte"

**Ajustar efectos:**
1. Usa los sliders de brillo, contraste y saturación
2. Cambia la velocidad con el selector de velocidad

**Navegar en el timeline:**
1. Arrastra el cursor en la regla de tiempo
2. Usa los botones de reproducción (▶, ⏹)
3. Ajusta el zoom con el slider de zoom

### Exportar video

1. Selecciona el formato deseado (MP4, WebM, AVI, MOV)
2. Elige la calidad (Baja, Media, Alta, Ultra)
3. Selecciona la resolución
4. Haz clic en "💾 Exportar Video"
5. Elige la ubicación y nombre del archivo

## Atajos de Teclado

- `Ctrl+I` - Importar video
- `Ctrl+E` - Exportar video
- `Ctrl+Q` - Salir
- `F11` - Pantalla completa

## Estructura del Proyecto

```
video-editor-linux/
├── main.py           # Aplicación principal
├── video_editor.py   # Lógica de procesamiento de video
├── timeline.py       # Componente de timeline
├── preview.py        # Componente de preview
├── controls.py       # Panel de controles
├── requirements.txt  # Dependencias de Python
└── README.md         # Este archivo
```

## Tecnologías

- **PyQt6**: Framework de interfaz gráfica
- **MoviePy**: Procesamiento de video
- **FFmpeg**: Codec de video (backend)
- **imageio-ffmpeg**: Wrapper de FFmpeg para Python

## Notas

- La aplicación requiere FFmpeg instalado en el sistema para funcionar correctamente
- Los videos grandes pueden tardar en exportarse dependiendo de la calidad seleccionada
- Se recomienda tener al menos 4GB de RAM para editar videos HD

## Licencia

Este proyecto es de código abierto y está disponible para uso personal y educativo.

## Contribuciones

Las contribuciones son bienvenidas. Por favor, abre un issue para reportar bugs o sugerir mejoras.
