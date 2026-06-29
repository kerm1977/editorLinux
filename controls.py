"""
Panel de Controles
Panel lateral con herramientas de edición
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QSlider, QFrame, QScrollArea, QGroupBox,
                             QSpinBox, QDoubleSpinBox, QComboBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class ControlPanel(QWidget):
    """Panel de controles y herramientas"""
    
    import_clicked = pyqtSignal()
    export_clicked = pyqtSignal()
    
    def __init__(self, video_editor):
        super().__init__()
        self.video_editor = video_editor
        self.init_ui()
        
    def init_ui(self):
        """Inicializar interfaz del panel"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Scroll area para contenido
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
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
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(12, 12, 12, 12)
        content_layout.setSpacing(16)
        
        # Sección de archivo
        self.create_file_section(content_layout)
        
        # Sección de edición
        self.create_edit_section(content_layout)
        
        # Sección de efectos
        self.create_effects_section(content_layout)
        
        # Sección de exportación
        self.create_export_section(content_layout)
        
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll)
        
    def create_file_section(self, layout):
        """Crear sección de archivo"""
        section = QGroupBox("ARCHIVO")
        section.setStyleSheet("""
            QGroupBox {
                color: #dcdcdc;
                font-size: 11px;
                font-weight: bold;
                border: 1px solid #3d3d42;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 8px;
                background-color: #25252a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px;
            }
        """)
        
        section_layout = QVBoxLayout(section)
        section_layout.setSpacing(8)
        
        # Botón importar
        import_btn = QPushButton("📁 Importar Video")
        import_btn.setStyleSheet("""
            QPushButton {
                background-color: #2a82da;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a92ea;
            }
            QPushButton:pressed {
                background-color: #1a72ca;
            }
        """)
        import_btn.clicked.connect(self.import_clicked.emit)
        section_layout.addWidget(import_btn)
        
        # Botón exportar
        export_btn = QPushButton("💾 Exportar Video")
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a8a3a;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4a9a4a;
            }
            QPushButton:pressed {
                background-color: #2a7a2a;
            }
        """)
        export_btn.clicked.connect(self.export_clicked.emit)
        section_layout.addWidget(export_btn)
        
        layout.addWidget(section)
        
    def create_edit_section(self, layout):
        """Crear sección de edición"""
        section = QGroupBox("EDICIÓN")
        section.setStyleSheet("""
            QGroupBox {
                color: #dcdcdc;
                font-size: 11px;
                font-weight: bold;
                border: 1px solid #3d3d42;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 8px;
                background-color: #25252a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px;
            }
        """)
        
        section_layout = QVBoxLayout(section)
        section_layout.setSpacing(10)
        
        # Herramientas de recorte
        trim_label = QLabel("Recortar")
        trim_label.setStyleSheet("color: #dcdcdc; font-size: 11px; font-weight: bold;")
        section_layout.addWidget(trim_label)
        
        # Tiempo de inicio
        start_layout = QHBoxLayout()
        start_label = QLabel("Inicio:")
        start_label.setStyleSheet("color: #aaa; font-size: 10px;")
        start_layout.addWidget(start_label)
        
        self.start_time = QDoubleSpinBox()
        self.start_time.setRange(0, 9999)
        self.start_time.setSuffix(" s")
        self.start_time.setStyleSheet("""
            QDoubleSpinBox {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                padding: 4px;
            }
        """)
        start_layout.addWidget(self.start_time)
        section_layout.addLayout(start_layout)
        
        # Tiempo de fin
        end_layout = QHBoxLayout()
        end_label = QLabel("Fin:")
        end_label.setStyleSheet("color: #aaa; font-size: 10px;")
        end_layout.addWidget(end_label)
        
        self.end_time = QDoubleSpinBox()
        self.end_time.setRange(0, 9999)
        self.end_time.setSuffix(" s")
        self.end_time.setStyleSheet("""
            QDoubleSpinBox {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                padding: 4px;
            }
        """)
        end_layout.addWidget(self.end_time)
        section_layout.addLayout(end_layout)
        
        # Botón aplicar recorte
        apply_trim_btn = QPushButton("Aplicar Recorte")
        apply_trim_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a4a50;
                color: #dcdcdc;
                border: none;
                border-radius: 4px;
                padding: 8px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #5a5a60;
            }
        """)
        section_layout.addWidget(apply_trim_btn)
        
        # Herramientas básicas
        tools_label = QLabel("Herramientas")
        tools_label.setStyleSheet("color: #dcdcdc; font-size: 11px; font-weight: bold;")
        section_layout.addWidget(tools_label)
        
        # Botones de herramientas
        tools_grid = QHBoxLayout()
        
        cut_btn = QPushButton("✂️")
        cut_btn.setFixedSize(40, 40)
        cut_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 8px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        tools_grid.addWidget(cut_btn)
        
        copy_btn = QPushButton("📋")
        copy_btn.setFixedSize(40, 40)
        copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 8px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        tools_grid.addWidget(copy_btn)
        
        paste_btn = QPushButton("📌")
        paste_btn.setFixedSize(40, 40)
        paste_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 8px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        tools_grid.addWidget(paste_btn)
        
        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedSize(40, 40)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 8px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        tools_grid.addWidget(delete_btn)
        
        section_layout.addLayout(tools_grid)
        
        layout.addWidget(section)
        
    def create_effects_section(self, layout):
        """Crear sección de efectos"""
        section = QGroupBox("EFECTOS")
        section.setStyleSheet("""
            QGroupBox {
                color: #dcdcdc;
                font-size: 11px;
                font-weight: bold;
                border: 1px solid #3d3d42;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 8px;
                background-color: #25252a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px;
            }
        """)
        
        section_layout = QVBoxLayout(section)
        section_layout.setSpacing(10)
        
        # Brillo
        brightness_layout = QVBoxLayout()
        brightness_label = QLabel("Brillo")
        brightness_label.setStyleSheet("color: #dcdcdc; font-size: 10px;")
        brightness_layout.addWidget(brightness_label)
        
        self.brightness_slider = QSlider(Qt.Orientation.Horizontal)
        self.brightness_slider.setRange(-100, 100)
        self.brightness_slider.setValue(0)
        self.brightness_slider.setStyleSheet("""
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
        brightness_layout.addWidget(self.brightness_slider)
        section_layout.addLayout(brightness_layout)
        
        # Contraste
        contrast_layout = QVBoxLayout()
        contrast_label = QLabel("Contraste")
        contrast_label.setStyleSheet("color: #dcdcdc; font-size: 10px;")
        contrast_layout.addWidget(contrast_label)
        
        self.contrast_slider = QSlider(Qt.Orientation.Horizontal)
        self.contrast_slider.setRange(-100, 100)
        self.contrast_slider.setValue(0)
        self.contrast_slider.setStyleSheet("""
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
        contrast_layout.addWidget(self.contrast_slider)
        section_layout.addLayout(contrast_layout)
        
        # Saturación
        saturation_layout = QVBoxLayout()
        saturation_label = QLabel("Saturación")
        saturation_label.setStyleSheet("color: #dcdcdc; font-size: 10px;")
        saturation_layout.addWidget(saturation_label)
        
        self.saturation_slider = QSlider(Qt.Orientation.Horizontal)
        self.saturation_slider.setRange(-100, 100)
        self.saturation_slider.setValue(0)
        self.saturation_slider.setStyleSheet("""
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
        saturation_layout.addWidget(self.saturation_slider)
        section_layout.addLayout(saturation_layout)
        
        # Velocidad
        speed_layout = QVBoxLayout()
        speed_label = QLabel("Velocidad")
        speed_label.setStyleSheet("color: #dcdcdc; font-size: 10px;")
        speed_layout.addWidget(speed_label)
        
        self.speed_combo = QComboBox()
        self.speed_combo.addItems(["0.25x", "0.5x", "0.75x", "1.0x", "1.25x", "1.5x", "2.0x"])
        self.speed_combo.setCurrentIndex(3)
        self.speed_combo.setStyleSheet("""
            QComboBox {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                padding: 4px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3a3a40;
                color: #dcdcdc;
                selection-background-color: #2a82da;
            }
        """)
        speed_layout.addWidget(self.speed_combo)
        section_layout.addLayout(speed_layout)
        
        layout.addWidget(section)
        
    def create_export_section(self, layout):
        """Crear sección de exportación"""
        section = QGroupBox("EXPORTAR")
        section.setStyleSheet("""
            QGroupBox {
                color: #dcdcdc;
                font-size: 11px;
                font-weight: bold;
                border: 1px solid #3d3d42;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 8px;
                background-color: #25252a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px;
            }
        """)
        
        section_layout = QVBoxLayout(section)
        section_layout.setSpacing(10)
        
        # Formato
        format_layout = QVBoxLayout()
        format_label = QLabel("Formato")
        format_label.setStyleSheet("color: #dcdcdc; font-size: 10px;")
        format_layout.addWidget(format_label)
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP4 (H.264)", "WebM (VP9)", "AVI", "MOV"])
        self.format_combo.setCurrentIndex(0)
        self.format_combo.setStyleSheet("""
            QComboBox {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                padding: 4px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3a3a40;
                color: #dcdcdc;
                selection-background-color: #2a82da;
            }
        """)
        format_layout.addWidget(self.format_combo)
        section_layout.addLayout(format_layout)
        
        # Calidad
        quality_layout = QVBoxLayout()
        quality_label = QLabel("Calidad")
        quality_label.setStyleSheet("color: #dcdcdc; font-size: 10px;")
        quality_layout.addWidget(quality_label)
        
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Baja (2 Mbps)", "Media (5 Mbps)", "Alta (10 Mbps)", "Ultra (20 Mbps)"])
        self.quality_combo.setCurrentIndex(1)
        self.quality_combo.setStyleSheet("""
            QComboBox {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                padding: 4px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3a3a40;
                color: #dcdcdc;
                selection-background-color: #2a82da;
            }
        """)
        quality_layout.addWidget(self.quality_combo)
        section_layout.addLayout(quality_layout)
        
        # Resolución
        resolution_layout = QVBoxLayout()
        resolution_label = QLabel("Resolución")
        resolution_label.setStyleSheet("color: #dcdcdc; font-size: 10px;")
        resolution_layout.addWidget(resolution_label)
        
        self.resolution_combo = QComboBox()
        self.resolution_combo.addItems(["Original", "4K (3840x2160)", "1080p (1920x1080)", "720p (1280x720)", "480p (854x480)"])
        self.resolution_combo.setCurrentIndex(0)
        self.resolution_combo.setStyleSheet("""
            QComboBox {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                padding: 4px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3a3a40;
                color: #dcdcdc;
                selection-background-color: #2a82da;
            }
        """)
        resolution_layout.addWidget(self.resolution_combo)
        section_layout.addLayout(resolution_layout)
        
        layout.addWidget(section)
