"""
Componente de Timeline
Muestra la línea de tiempo del video con controles de edición
"""

from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton, 
                             QSlider, QLabel, QFrame, QScrollArea, QFileDialog)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QFont
from PyQt6.QtWidgets import QStyle


class TimelineWidget(QWidget):
    """Widget de timeline para editar videos"""
    
    position_changed = pyqtSignal(float)  # Señal cuando cambia la posición
    
    def __init__(self, video_editor):
        super().__init__()
        self.video_editor = video_editor
        self.current_position = 0.0
        self.duration = 0.0
        self.is_playing = False
        self.zoom_level = 1.0
        
        self.init_ui()
        
    def init_ui(self):
        """Inicializar interfaz del timeline"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        # Barra de tiempo con regla
        self.time_ruler = TimeRuler(self)
        self.time_ruler.setMinimumHeight(30)
        self.time_ruler.position_changed.connect(self.on_ruler_position_changed)
        layout.addWidget(self.time_ruler)
        
        # Área de tracks con scroll
        tracks_scroll = QScrollArea()
        tracks_scroll.setWidgetResizable(True)
        tracks_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tracks_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #2d2d32;
            }
            QScrollBar:vertical {
                background-color: #2d2d32;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #4a4a50;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #5a5a60;
            }
        """)
        
        tracks_container = QWidget()
        self.tracks_layout = QVBoxLayout(tracks_container)
        self.tracks_layout.setContentsMargins(0, 0, 0, 0)
        self.tracks_layout.setSpacing(4)
        
        # Lista de tracks
        self.video_tracks = []
        self.audio_tracks = []
        
        # Track de video principal
        self.add_video_track()
        
        # Track de audio principal
        self.add_audio_track()
        
        tracks_scroll.setWidget(tracks_container)
        layout.addWidget(tracks_scroll, stretch=1)
        
        # Controles del timeline
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(12)
        
        # Botón de play/pause
        self.play_button = QPushButton()
        self.play_button.setFixedSize(40, 40)
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 20px;
                color: #dcdcdc;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
            QPushButton:pressed {
                background-color: #2a2a30;
            }
        """)
        self.play_button.setText("▶")
        self.play_button.clicked.connect(self.toggle_playback)
        controls_layout.addWidget(self.play_button)
        
        # Botón de stop
        self.stop_button = QPushButton()
        self.stop_button.setFixedSize(36, 36)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 18px;
                color: #dcdcdc;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        self.stop_button.setText("⏹")
        self.stop_button.clicked.connect(self.stop_playback)
        controls_layout.addWidget(self.stop_button)
        
        # Slider de posición
        self.position_slider = QSlider(Qt.Orientation.Horizontal)
        self.position_slider.setMinimum(0)
        self.position_slider.setMaximum(1000)
        self.position_slider.setSingleStep(1)
        self.position_slider.setPageStep(10)
        self.position_slider.setCursor(Qt.CursorShape.PointingHandCursor)
        self.position_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 8px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3a3a40, stop:1 #4a4a50);
                border-radius: 4px;
                margin: 2px 0;
            }
            QSlider::handle:horizontal {
                width: 20px;
                height: 20px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3a92ea, stop:1 #2a82da);
                border: 2px solid #1a72ca;
                border-radius: 10px;
                margin: -6px 0;
            }
            QSlider::handle:horizontal:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4aa2fa, stop:1 #3a92ea);
                border: 2px solid #2a82da;
                width: 22px;
                height: 22px;
                margin: -7px 0;
            }
            QSlider::handle:horizontal:pressed {
                background: #1a72ca;
                border: 2px solid #0a62ba;
            }
            QSlider::sub-page:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2a82da, stop:1 #3a92ea);
                border-radius: 4px;
            }
        """)
        self.position_slider.valueChanged.connect(self.on_slider_changed)
        self.position_slider.sliderPressed.connect(self.on_slider_pressed)
        self.position_slider.sliderReleased.connect(self.on_slider_released)
        controls_layout.addWidget(self.position_slider, stretch=1)
        
        # Label de tiempo
        self.time_label = QLabel("00:00:00 / 00:00:00")
        self.time_label.setStyleSheet("""
            QLabel {
                color: #dcdcdc;
                font-size: 13px;
                font-family: 'Monospace';
                background-color: #2a2a30;
                padding: 6px 12px;
                border-radius: 4px;
            }
        """)
        self.time_label.setMinimumWidth(180)
        controls_layout.addWidget(self.time_label)
        
        # Slider de zoom
        zoom_label = QLabel("Zoom:")
        zoom_label.setStyleSheet("color: #dcdcdc; font-size: 12px;")
        controls_layout.addWidget(zoom_label)
        
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setMinimum(1)
        self.zoom_slider.setMaximum(10)
        self.zoom_slider.setValue(5)
        self.zoom_slider.setFixedWidth(100)
        self.zoom_slider.valueChanged.connect(self.on_zoom_changed)
        controls_layout.addWidget(self.zoom_slider)
        
        # Separador
        controls_layout.addWidget(QFrame())
        
        # Botones de agregar tracks
        add_video_btn = QPushButton("+ Video")
        add_video_btn.setFixedSize(70, 28)
        add_video_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a8a3a;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4a9a4a;
            }
        """)
        add_video_btn.clicked.connect(self.add_video_track)
        controls_layout.addWidget(add_video_btn)
        
        add_audio_btn = QPushButton("+ Audio")
        add_audio_btn.setFixedSize(70, 28)
        add_audio_btn.setStyleSheet("""
            QPushButton {
                background-color: #8a6a3a;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #9a7a4a;
            }
        """)
        add_audio_btn.clicked.connect(self.add_audio_track)
        controls_layout.addWidget(add_audio_btn)
        
        layout.addLayout(controls_layout)
        
        # Timer para actualización durante reproducción
        self.playback_timer = QTimer()
        self.playback_timer.setInterval(50)  # 20 FPS
        self.playback_timer.timeout.connect(self.update_playback)
        
    def load_video(self, file_path):
        """Cargar video en el timeline"""
        self.duration = self.video_editor.get_duration()
        self.time_ruler.set_duration(self.duration)
        # Actualizar todos los tracks
        for track in self.video_tracks:
            track.set_duration(self.duration)
        for track in self.audio_tracks:
            track.set_duration(self.duration)
        self.update_time_display()
        
    def add_video_track(self):
        """Agregar nueva pista de video"""
        track_num = len(self.video_tracks) + 1
        new_track = VideoTrack(self, track_num)
        new_track.setMinimumHeight(60)
        self.video_tracks.append(new_track)
        self.tracks_layout.addWidget(new_track)
        
    def add_audio_track(self):
        """Agregar nueva pista de audio"""
        track_num = len(self.audio_tracks) + 1
        new_track = AudioTrack(self, track_num)
        new_track.setMinimumHeight(40)
        self.audio_tracks.append(new_track)
        self.tracks_layout.addWidget(new_track)
        
    def remove_video_track(self, track_num):
        """Eliminar pista de video específica"""
        # Encontrar y eliminar el track
        for i, track in enumerate(self.video_tracks):
            if track.track_num == track_num:
                self.tracks_layout.removeWidget(track)
                track.deleteLater()
                self.video_tracks.pop(i)
                # Reenumerar tracks restantes
                for j, remaining_track in enumerate(self.video_tracks):
                    remaining_track.track_num = j + 1
                    remaining_track.track_color = remaining_track.get_track_color(j + 1)
                    remaining_track.update()
                break
                
    def remove_audio_track(self, track_num):
        """Eliminar pista de audio específica"""
        # Encontrar y eliminar el track
        for i, track in enumerate(self.audio_tracks):
            if track.track_num == track_num:
                self.tracks_layout.removeWidget(track)
                track.deleteLater()
                self.audio_tracks.pop(i)
                # Reenumerar tracks restantes
                for j, remaining_track in enumerate(self.audio_tracks):
                    remaining_track.track_num = j + 1
                    remaining_track.track_color = remaining_track.get_track_color(j + 1)
                    remaining_track.update()
                break
        
    def on_ruler_position_changed(self, position):
        """Cuando cambia la posición en la regla"""
        self.current_position = position
        self.position_slider.blockSignals(True)
        self.position_slider.setValue(int((position / self.duration) * 1000) if self.duration > 0 else 0)
        self.position_slider.blockSignals(False)
        self.update_time_display()
        self.position_changed.emit(position)
        
    def on_slider_changed(self, value):
        """Cuando cambia el slider de posición"""
        if self.duration > 0:
            position = (value / 1000) * self.duration
            self.current_position = position
            self.time_ruler.set_position(position)
            self.update_time_display()
            self.position_changed.emit(position)
            
    def on_slider_pressed(self):
        """Cuando se presiona el slider"""
        # Pausar reproducción si está activa
        if self.is_playing:
            self.was_playing = True
            self.pause_playback()
        else:
            self.was_playing = False
            
    def on_slider_released(self):
        """Cuando se libera el slider"""
        # Reanudar reproducción si estaba activa
        if hasattr(self, 'was_playing') and self.was_playing:
            self.start_playback()
            
    def on_zoom_changed(self, value):
        """Cuando cambia el zoom"""
        self.zoom_level = value / 5.0
        self.time_ruler.set_zoom(self.zoom_level)
        # Actualizar todos los tracks
        for track in self.video_tracks:
            track.set_zoom(self.zoom_level)
        for track in self.audio_tracks:
            track.set_zoom(self.zoom_level)
        
    def toggle_playback(self):
        """Alternar reproducción"""
        if self.is_playing:
            self.pause_playback()
        else:
            self.start_playback()
            
    def start_playback(self):
        """Iniciar reproducción"""
        if self.duration > 0:
            self.is_playing = True
            self.play_button.setText("⏸")
            self.playback_timer.start()
            
    def pause_playback(self):
        """Pausar reproducción"""
        self.is_playing = False
        self.play_button.setText("▶")
        self.playback_timer.stop()
        
    def stop_playback(self):
        """Detener reproducción"""
        self.pause_playback()
        self.current_position = 0.0
        self.time_ruler.set_position(0)
        self.position_slider.setValue(0)
        self.update_time_display()
        self.position_changed.emit(0)
        
    def update_playback(self):
        """Actualizar posición durante reproducción"""
        if self.is_playing and self.duration > 0:
            self.current_position += 0.05  # 50ms
            if self.current_position >= self.duration:
                self.stop_playback()
            else:
                self.time_ruler.set_position(self.current_position)
                self.position_slider.blockSignals(True)
                self.position_slider.setValue(int((self.current_position / self.duration) * 1000))
                self.position_slider.blockSignals(False)
                self.update_time_display()
                self.position_changed.emit(self.current_position)
                
    def update_time_display(self):
        """Actualizar display de tiempo"""
        current = self.format_time(self.current_position)
        total = self.format_time(self.duration)
        self.time_label.setText(f"{current} / {total}")
        
    def format_time(self, seconds):
        """Formatear segundos a HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        
    def set_position(self, position):
        """Establecer posición externamente"""
        self.current_position = position
        self.time_ruler.set_position(position)
        self.position_slider.blockSignals(True)
        self.position_slider.setValue(int((position / self.duration) * 1000) if self.duration > 0 else 0)
        self.position_slider.blockSignals(False)
        self.update_time_display()


class TimeRuler(QWidget):
    """Regla de tiempo del timeline"""
    
    position_changed = pyqtSignal(float)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.duration = 0.0
        self.position = 0.0
        self.zoom = 1.0
        self.setMouseTracking(True)
        
    def set_duration(self, duration):
        self.duration = duration
        self.update()
        
    def set_position(self, position):
        self.position = position
        self.update()
        
    def set_zoom(self, zoom):
        self.zoom = zoom
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Fondo
        painter.fillRect(self.rect(), QColor(35, 35, 40))
        
        if self.duration <= 0:
            return
            
        # Dibujar marcas de tiempo
        width = self.width()
        height = self.height()
        
        # Calcular intervalo de marcas según zoom
        if self.zoom < 0.5:
            interval = 60  # Cada minuto
        elif self.zoom < 1.0:
            interval = 30
        elif self.zoom < 2.0:
            interval = 10
        else:
            interval = 5
            
        painter.setPen(QPen(QColor(100, 100, 110), 1))
        painter.setFont(QFont("Arial", 8))
        
        for i in range(0, int(self.duration) + 1, interval):
            x = int((i / self.duration) * width)
            painter.drawLine(x, height - 15, x, height)
            painter.drawText(x + 2, height - 5, f"{i}s")
            
        # Dibujar cursor de posición
        cursor_x = int((self.position / self.duration) * width) if self.duration > 0 else 0
        painter.setPen(QPen(QColor(42, 130, 218), 2))
        painter.drawLine(cursor_x, 0, cursor_x, height)
        
        # Triángulo en el cursor
        painter.setBrush(QBrush(QColor(42, 130, 218)))
        painter.setPen(Qt.PenStyle.NoPen)
        points = [
            (cursor_x - 6, 0),
            (cursor_x + 6, 0),
            (cursor_x, 8)
        ]
        from PyQt6.QtGui import QPolygon
        from PyQt6.QtCore import QPoint
        painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.duration > 0:
                new_position = (event.position().x() / self.width()) * self.duration
                self.position = max(0, min(new_position, self.duration))
                self.position_changed.emit(self.position)
                self.update()


class VideoTrack(QWidget):
    """Track de video"""
    
    def __init__(self, parent=None, track_num=1):
        super().__init__(parent)
        self.track_num = track_num
        self.duration = 0.0
        self.zoom = 1.0
        self.track_color = self.get_track_color(track_num)
        
        # Layout para el track
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Botón de eliminar
        self.delete_btn = QPushButton("×")
        self.delete_btn.setFixedSize(24, 24)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #8a3a3a;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #9a4a4a;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_track)
        layout.addWidget(self.delete_btn)
        
    def get_track_color(self, track_num):
        """Obtener color diferente para cada pista"""
        # Paleta de azules con variaciones
        colors = [
            (60, 100, 140),   # Azul base
            (70, 110, 150),   # Azul más claro
            (50, 90, 130),    # Azul más oscuro
            (80, 120, 160),   # Azul claro
            (40, 80, 120),    # Azul oscuro
            (90, 130, 170),   # Azul muy claro
            (55, 95, 135),    # Azul medio-oscuro
            (75, 115, 155),   # Azul medio-claro
        ]
        base_color = colors[(track_num - 1) % len(colors)]
        return QColor(*base_color)
        
    def delete_track(self):
        """Eliminar este track"""
        parent = self.parent()
        if parent and hasattr(parent, 'remove_video_track'):
            parent.remove_video_track(self.track_num)
        
    def set_duration(self, duration):
        self.duration = duration
        self.update()
        
    def set_zoom(self, zoom):
        self.zoom = zoom
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Fondo del track
        painter.fillRect(self.rect(), QColor(40, 40, 45))
        
        # Etiqueta del track con número
        painter.setPen(QColor(150, 150, 160))
        painter.setFont(QFont("Arial", 9))
        painter.drawText(30, 20, f"Video {self.track_num}")
        
        if self.duration > 0:
            # Clip de video
            clip_width = self.width() - 60
            clip_rect = (60, 8, clip_width, self.height() - 16)
            
            # Gradiente para el clip usando el color del track
            from PyQt6.QtGui import QLinearGradient
            base_color = self.track_color
            lighter_color = QColor(
                min(base_color.red() + 20, 255),
                min(base_color.green() + 20, 255),
                min(base_color.blue() + 20, 255)
            )
            gradient = QLinearGradient(60, 0, 60 + clip_width, 0)
            gradient.setColorAt(0, base_color)
            gradient.setColorAt(1, lighter_color)
            painter.setBrush(QBrush(gradient))
            painter.setPen(QPen(QColor(
                min(base_color.red() + 40, 255),
                min(base_color.green() + 40, 255),
                min(base_color.blue() + 40, 255)
            ), 1))
            painter.drawRect(*clip_rect)
            
            # Texto del clip
            painter.setPen(QColor(220, 220, 220))
            painter.drawText(70, 35, f"Clip Video {self.track_num}")


class AudioTrack(QWidget):
    """Track de audio"""
    
    def __init__(self, parent=None, track_num=1):
        super().__init__(parent)
        self.track_num = track_num
        self.duration = 0.0
        self.zoom = 1.0
        self.track_color = self.get_track_color(track_num)
        
        # Layout para el track
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Botón de eliminar
        self.delete_btn = QPushButton("×")
        self.delete_btn.setFixedSize(24, 24)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #8a3a3a;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #9a4a4a;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_track)
        layout.addWidget(self.delete_btn)
        
    def get_track_color(self, track_num):
        """Obtener color diferente para cada pista"""
        # Paleta de verdes con variaciones
        colors = [
            (100, 140, 60),   # Verde base
            (110, 150, 70),   # Verde más claro
            (90, 130, 50),    # Verde más oscuro
            (120, 160, 80),   # Verde claro
            (80, 120, 40),    # Verde oscuro
            (130, 170, 90),   # Verde muy claro
            (95, 135, 55),    # Verde medio-oscuro
            (115, 155, 75),   # Verde medio-claro
        ]
        base_color = colors[(track_num - 1) % len(colors)]
        return QColor(*base_color)
        
    def delete_track(self):
        """Eliminar este track"""
        parent = self.parent()
        if parent and hasattr(parent, 'remove_audio_track'):
            parent.remove_audio_track(self.track_num)
        
    def set_duration(self, duration):
        self.duration = duration
        self.update()
        
    def set_zoom(self, zoom):
        self.zoom = zoom
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Fondo del track
        painter.fillRect(self.rect(), QColor(40, 40, 45))
        
        # Etiqueta del track con número
        painter.setPen(QColor(150, 150, 160))
        painter.setFont(QFont("Arial", 9))
        painter.drawText(30, 20, f"Audio {self.track_num}")
        
        if self.duration > 0:
            # Clip de audio
            clip_width = self.width() - 60
            clip_rect = (60, 8, clip_width, self.height() - 16)
            
            # Gradiente para el clip usando el color del track
            from PyQt6.QtGui import QLinearGradient
            base_color = self.track_color
            lighter_color = QColor(
                min(base_color.red() + 20, 255),
                min(base_color.green() + 20, 255),
                min(base_color.blue() + 20, 255)
            )
            gradient = QLinearGradient(60, 0, 60 + clip_width, 0)
            gradient.setColorAt(0, base_color)
            gradient.setColorAt(1, lighter_color)
            painter.setBrush(QBrush(gradient))
            painter.setPen(QPen(QColor(
                min(base_color.red() + 40, 255),
                min(base_color.green() + 40, 255),
                min(base_color.blue() + 40, 255)
            ), 1))
            painter.drawRect(*clip_rect)
            
            # Representación de onda de audio (simulada)
            painter.setPen(QPen(QColor(
                min(base_color.red() + 80, 255),
                min(base_color.green() + 80, 255),
                min(base_color.blue() + 80, 255)
            ), 1))
            mid_y = self.height() // 2
            for i in range(60, 60 + clip_width, 4):
                import random
                amplitude = random.randint(2, 12)
                painter.drawLine(i, mid_y - amplitude, i, mid_y + amplitude)
