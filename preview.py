"""
Componente de Preview
Muestra el preview del video con controles de reproducción
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QSlider, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QFont, QImage
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget


class PreviewWidget(QWidget):
    """Widget de preview de video"""
    
    def __init__(self, video_editor):
        super().__init__()
        self.video_editor = video_editor
        self.current_file = None
        self.current_position = 0.0
        self.duration = 0.0
        
        self.init_ui()
        
    def init_ui(self):
        """Inicializar interfaz del preview"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header del preview
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #2d2d32;
                border-bottom: 1px solid #3d3d42;
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 8, 12, 8)
        
        title_label = QLabel("PREVIEW")
        title_label.setStyleSheet("""
            QLabel {
                color: #dcdcdc;
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 1px;
            }
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Info de resolución
        self.resolution_label = QLabel("1920x1080")
        self.resolution_label.setStyleSheet("""
            QLabel {
                color: #888;
                font-size: 10px;
                background-color: #1d1d22;
                padding: 4px 8px;
                border-radius: 3px;
            }
        """)
        header_layout.addWidget(self.resolution_label)
        
        # Info de FPS
        self.fps_label = QLabel("30 FPS")
        self.fps_label.setStyleSheet("""
            QLabel {
                color: #888;
                font-size: 10px;
                background-color: #1d1d22;
                padding: 4px 8px;
                border-radius: 3px;
            }
        """)
        header_layout.addWidget(self.fps_label)
        
        layout.addWidget(header)
        
        # Área de video
        self.video_area = VideoArea(self)
        self.video_area.setMinimumHeight(300)
        layout.addWidget(self.video_area, stretch=1)
        
        # Barra de controles del preview
        controls = QFrame()
        controls.setStyleSheet("""
            QFrame {
                background-color: #2d2d32;
                border-top: 1px solid #3d3d42;
            }
        """)
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(12, 8, 12, 8)
        controls_layout.setSpacing(8)
        
        # Botón de play/pause
        self.play_button = QPushButton()
        self.play_button.setFixedSize(32, 32)
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 16px;
                color: #dcdcdc;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        self.play_button.setText("▶")
        self.play_button.clicked.connect(self.toggle_playback)
        controls_layout.addWidget(self.play_button)
        
        # Botón de stop
        self.stop_button = QPushButton()
        self.stop_button.setFixedSize(28, 28)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 14px;
                color: #dcdcdc;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        self.stop_button.setText("⏹")
        self.stop_button.clicked.connect(self.stop_playback)
        controls_layout.addWidget(self.stop_button)
        
        # Slider de volumen
        volume_label = QLabel("🔊")
        volume_label.setStyleSheet("color: #dcdcdc; font-size: 14px;")
        controls_layout.addWidget(volume_label)
        
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setFixedWidth(80)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(80)
        self.volume_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 4px;
                background: #3a3a40;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 12px;
                height: 12px;
                background: #2a82da;
                border-radius: 6px;
                margin: -4px 0;
            }
        """)
        controls_layout.addWidget(self.volume_slider)
        
        controls_layout.addStretch()
        
        # Tiempo actual
        self.current_time_label = QLabel("00:00:00")
        self.current_time_label.setStyleSheet("""
            QLabel {
                color: #dcdcdc;
                font-size: 12px;
                font-family: 'Monospace';
            }
        """)
        controls_layout.addWidget(self.current_time_label)
        
        # Separador
        sep_label = QLabel("/")
        sep_label.setStyleSheet("color: #666; font-size: 12px;")
        controls_layout.addWidget(sep_label)
        
        # Tiempo total
        self.total_time_label = QLabel("00:00:00")
        self.total_time_label.setStyleSheet("""
            QLabel {
                color: #888;
                font-size: 12px;
                font-family: 'Monospace';
            }
        """)
        controls_layout.addWidget(self.total_time_label)
        
        layout.addWidget(controls)
        
    def load_video(self, file_path):
        """Cargar video en el preview"""
        self.current_file = file_path
        self.duration = self.video_editor.get_duration()
        self.video_area.load_video(file_path)
        
        # Actualizar info
        resolution = self.video_editor.get_resolution()
        fps = self.video_editor.get_fps()
        self.resolution_label.setText(f"{resolution[0]}x{resolution[1]}")
        self.fps_label.setText(f"{int(fps)} FPS")
        
        self.update_time_display()
        
    def seek_to(self, position):
        """Seek a posición específica"""
        self.current_position = position
        self.video_area.seek_to(position)
        self.update_time_display()
        
    def toggle_playback(self):
        """Alternar reproducción"""
        self.video_area.toggle_playback()
        if self.video_area.is_playing:
            self.play_button.setText("⏸")
        else:
            self.play_button.setText("▶")
            
    def stop_playback(self):
        """Detener reproducción"""
        self.video_area.stop_playback()
        self.play_button.setText("▶")
        self.current_position = 0.0
        self.update_time_display()
        
    def update_time_display(self):
        """Actualizar display de tiempo"""
        self.current_time_label.setText(self.format_time(self.current_position))
        self.total_time_label.setText(self.format_time(self.duration))
        
    def format_time(self, seconds):
        """Formatear segundos a HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"


class VideoArea(QWidget):
    """Área de visualización de video"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file = None
        self.is_playing = False
        self.current_position = 0.0
        self.duration = 0.0
        
        # Media player
        self.media_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)
        
        # Video widget
        self.video_widget = QVideoWidget()
        self.media_player.setVideoOutput(self.video_widget)
        
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.video_widget)
        
        # Timer para actualización
        self.update_timer = QTimer()
        self.update_timer.setInterval(100)
        self.update_timer.timeout.connect(self.update_position)
        
    def load_video(self, file_path):
        """Cargar video"""
        import os
        self.current_file = file_path
        
        if not os.path.exists(file_path):
            print(f"Error: El archivo no existe: {file_path}")
            return
            
        from PyQt6.QtCore import QUrl
        url = QUrl.fromLocalFile(file_path)
        print(f"Cargando video desde: {url.toString()}")
        
        self.media_player.setSource(url)
        
        # Conectar señales para monitorear el estado
        try:
            self.media_player.mediaStatusChanged.connect(self.on_media_status_changed)
            self.media_player.errorOccurred.connect(self.on_error_occurred)
            self.media_player.playbackStateChanged.connect(self.on_playback_state_changed)
        except Exception as e:
            print(f"Error conectando señales: {e}")
        
    def on_media_status_changed(self, status):
        """Cuando cambia el estado del media"""
        from PyQt6.QtMultimedia import QMediaPlayer
        print(f"Estado del media cambiado: {status}")
        
        if status == QMediaPlayer.MediaStatus.LoadedMedia:
            self.duration = self.media_player.duration() / 1000.0
            print(f"Video cargado: {self.current_file}, duración: {self.duration}s")
            # Forzar que el video widget sea visible y se actualice
            self.video_widget.setVisible(True)
            self.video_widget.raise_()
            self.video_widget.update()
            self.update()
            # Forzar repintado
            self.video_widget.repaint()
            # Reproducir brevemente para asegurar que se muestre
            self.media_player.play()
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(100, lambda: self.media_player.pause())
        elif status == QMediaPlayer.MediaStatus.InvalidMedia:
            print("Error: Media inválido")
        elif status == QMediaPlayer.MediaStatus.NoMedia:
            print("Error: No hay media")
            
    def on_error_occurred(self, error, error_string):
        """Cuando ocurre un error"""
        print(f"Error en media player: {error} - {error_string}")
        
    def on_playback_state_changed(self, state):
        """Cuando cambia el estado de reproducción"""
        from PyQt6.QtMultimedia import QMediaPlayer
        print(f"Estado de reproducción: {state}")
        
    def seek_to(self, position):
        """Seek a posición"""
        self.current_position = position
        self.media_player.setPosition(int(position * 1000))
        
    def toggle_playback(self):
        """Alternar reproducción"""
        if self.is_playing:
            self.media_player.pause()
            self.is_playing = False
            self.update_timer.stop()
        else:
            self.media_player.play()
            self.is_playing = True
            self.update_timer.start()
            
    def stop_playback(self):
        """Detener reproducción"""
        self.media_player.stop()
        self.is_playing = False
        self.current_position = 0.0
        self.update_timer.stop()
        
    def update_position(self):
        """Actualizar posición desde el player"""
        self.current_position = self.media_player.position() / 1000.0
        
    def paintEvent(self, event):
        """Override para dibujar placeholder cuando no hay video"""
        # No dibujar nada si hay un video cargado, dejar que el video widget se encargue
        if not self.current_file:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            # Fondo
            painter.fillRect(self.rect(), QColor(20, 20, 25))
            
            # Texto de placeholder
            painter.setPen(QColor(80, 80, 90))
            painter.setFont(QFont("Arial", 14))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, 
                           "Importa un video para comenzar")
