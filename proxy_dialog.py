"""
Diálogo de Progreso de Proxy
Muestra el progreso de generación de proxy
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QProgressBar, QPushButton, QFrame)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
import subprocess
import os


class ProxyGeneratorThread(QThread):
    """Hilo para generar proxy en segundo plano"""
    
    progress_updated = pyqtSignal(int)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, input_file, output_file, quality):
        super().__init__()
        self.input_file = input_file
        self.output_file = output_file
        self.quality = quality
        
    def run(self):
        """Generar proxy usando FFmpeg"""
        try:
            # Calcular escala según calidad
            quality_scales = {
                "10%": "iw*0.1:ih*0.1",
                "25%": "iw*0.25:ih*0.25",
                "50%": "iw*0.5:ih*0.5",
                "75%": "iw*0.75:ih*0.75",
                "80%": "iw*0.8:ih*0.8"
            }
            
            scale = quality_scales.get(self.quality, "iw*0.5:ih*0.5")
            
            # Comando FFmpeg para generar proxy
            cmd = [
                'ffmpeg',
                '-i', self.input_file,
                '-vf', f'scale={scale}',
                '-c:v', 'libx264',
                '-preset', 'ultrafast',
                '-crf', '28',
                '-c:a', 'aac',
                '-b:a', '128k',
                '-movflags', '+faststart',
                '-y',
                self.output_file
            ]
            
            # Ejecutar FFmpeg
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # Monitorear progreso
            duration = None
            for line in process.stderr:
                if 'Duration:' in line:
                    # Extraer duración total
                    try:
                        parts = line.split('Duration:')[1].split(',')[0].strip()
                        time_parts = parts.split(':')
                        if len(time_parts) == 3:
                            h, m, s = time_parts
                            duration = float(h) * 3600 + float(m) * 60 + float(s)
                    except:
                        pass
                
                if 'time=' in line and duration:
                    try:
                        # Extraer tiempo actual
                        time_str = line.split('time=')[1].split(' ')[0]
                        time_parts = time_str.split(':')
                        if len(time_parts) == 3:
                            h, m, s = time_parts
                            current_time = float(h) * 3600 + float(m) * 60 + float(s)
                            
                            # Calcular progreso
                            progress = int((current_time / duration) * 100)
                            self.progress_updated.emit(min(progress, 99))
                    except:
                        pass
            
            process.wait()
            
            if process.returncode == 0:
                self.progress_updated.emit(100)
                self.finished.emit(True, self.output_file)
            else:
                self.finished.emit(False, "Error al generar proxy")
                
        except Exception as e:
            self.finished.emit(False, str(e))


class ProxyProgressDialog(QDialog):
    """Diálogo de progreso de generación de proxy"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        """Inicializar interfaz"""
        self.setWindowTitle("Generando Proxy")
        self.setMinimumSize(400, 150)
        self.setStyleSheet("""
            QDialog {
                background-color: #2d2d32;
                color: #dcdcdc;
            }
            QLabel {
                color: #dcdcdc;
                font-size: 12px;
            }
            QProgressBar {
                background-color: #3a3a40;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                text-align: center;
                color: #dcdcdc;
                font-size: 11px;
            }
            QProgressBar::chunk {
                background-color: #2a82da;
                border-radius: 3px;
            }
            QPushButton {
                background-color: #4a4a50;
                color: #dcdcdc;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #5a5a60;
            }
            QPushButton:disabled {
                background-color: #3a3a40;
                color: #666;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Título
        title = QLabel("Generando Proxy de Video")
        title.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #dcdcdc;
            }
        """)
        layout.addWidget(title)
        
        # Descripción
        self.description = QLabel("Preparando...")
        self.description.setStyleSheet("color: #aaa; font-size: 11px;")
        layout.addWidget(self.description)
        
        # Barra de progreso
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        # Label de porcentaje
        self.percent_label = QLabel("0%")
        self.percent_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.percent_label.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(self.percent_label)
        
        # Botón cancelar
        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.setEnabled(False)
        layout.addWidget(self.cancel_button)
        
    def set_description(self, text):
        """Establecer descripción"""
        self.description.setText(text)
        
    def update_progress(self, value):
        """Actualizar progreso"""
        self.progress_bar.setValue(value)
        self.percent_label.setText(f"{value}%")
        
    def enable_cancel(self, enabled):
        """Habilitar/deshabilitar botón cancelar"""
        self.cancel_button.setEnabled(enabled)
