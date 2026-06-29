#!/usr/bin/env python3
"""
Video Editor Linux - Editor de video moderno para Linux
Interfaz limpia y moderna con PyQt6
"""

import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QSlider, 
                             QFileDialog, QSplitter, QFrame, QScrollArea,
                             QStyleFactory, QDockWidget, QDialog)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QIcon, QFont, QPalette, QColor
from video_editor import VideoEditor
from timeline import TimelineWidget
from preview import PreviewWidget
from controls import ControlPanel
from import_dialog import ImportDialog
from proxy_dialog import ProxyProgressDialog, ProxyGeneratorThread


class ModernStyle:
    """Estilo moderno y limpio para la aplicación"""
    
    @staticmethod
    def apply_style(app):
        app.setStyle(QStyleFactory.create('Fusion'))
        
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(30, 30, 35))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Base, QColor(40, 40, 45))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 50))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Text, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Button, QColor(55, 55, 60))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
        palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        app.setPalette(palette)


class VideoEditorApp(QMainWindow):
    """Aplicación principal del editor de video"""
    
    def __init__(self):
        super().__init__()
        self.video_editor = VideoEditor()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Video Editor Linux')
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Barra de menú superior
        self.create_menu_bar()
        
        # Splitter principal
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.setHandleWidth(1)
        
        # Panel de controles (izquierda)
        self.control_panel = ControlPanel(self.video_editor)
        self.control_panel.setFixedWidth(280)
        main_splitter.addWidget(self.control_panel)
        
        # Área central (preview + timeline)
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        
        # Preview de video
        self.preview = PreviewWidget(self.video_editor)
        self.preview.setMinimumHeight(400)
        center_layout.addWidget(self.preview, stretch=2)
        
        # Timeline
        self.timeline = TimelineWidget(self.video_editor)
        self.timeline.setMinimumHeight(250)
        center_layout.addWidget(self.timeline, stretch=1)
        
        main_splitter.addWidget(center_widget)
        main_splitter.setStretchFactor(1, 3)
        
        main_layout.addWidget(main_splitter)
        
        # Conectar señales
        self.control_panel.import_clicked.connect(self.on_import_video)
        self.control_panel.export_clicked.connect(self.on_export_video)
        self.timeline.position_changed.connect(self.on_timeline_position_changed)
        
    def create_menu_bar(self):
        """Crear barra de menú"""
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #2d2d32;
                color: #dcdcdc;
                border-bottom: 1px solid #3d3d42;
                padding: 4px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QMenuBar::item:selected {
                background-color: #3d3d42;
            }
        """)
        
        # Menú Archivo
        file_menu = menubar.addMenu('Archivo')
        
        import_action = file_menu.addAction('Importar Video')
        import_action.setShortcut('Ctrl+I')
        import_action.triggered.connect(self.on_import_video)
        
        export_action = file_menu.addAction('Exportar Video')
        export_action.setShortcut('Ctrl+E')
        export_action.triggered.connect(self.on_export_video)
        
        file_menu.addSeparator()
        
        exit_action = file_menu.addAction('Salir')
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        
        # Menú Editar
        edit_menu = menubar.addMenu('Editar')
        
        cut_action = edit_menu.addAction('Cortar')
        cut_action.setShortcut('Ctrl+X')
        
        copy_action = edit_menu.addAction('Copiar')
        copy_action.setShortcut('Ctrl+C')
        
        paste_action = edit_menu.addAction('Pegar')
        paste_action.setShortcut('Ctrl+V')
        
        # Menú Ver
        view_menu = menubar.addMenu('Ver')
        
        fullscreen_action = view_menu.addAction('Pantalla Completa')
        fullscreen_action.setShortcut('F11')
        fullscreen_action.triggered.connect(self.toggle_fullscreen)
        
        # Menú Ayuda
        help_menu = menubar.addMenu('Ayuda')
        
        about_action = help_menu.addAction('Acerca de')
        about_action.triggered.connect(self.show_about)
        
    def on_import_video(self):
        """Importar video"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            'Importar Video',
            '',
            'Videos (*.mp4 *.avi *.mov *.mkv *.webm);;Todos los archivos (*)'
        )
        
        if file_path:
            # Mostrar diálogo de configuración
            dialog = ImportDialog(self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                settings = dialog.get_settings()
                print(f"Importando video con aspecto: {settings['aspect']}, proxy: {settings['proxy']}")
                
                # Configurar video editor
                self.video_editor.set_aspect_ratio(settings['aspect'])
                self.video_editor.set_proxy_quality(settings['proxy'])
                
                # Generar proxy si se seleccionó
                if settings['proxy'] != "No generar Proxy (Predeterminado)":
                    proxy_file = self.generate_proxy(file_path, settings['proxy'], settings['proxy_folder'])
                    if proxy_file:
                        file_path = proxy_file
                
                # Cargar video
                self.video_editor.load_video(file_path)
                self.preview.load_video(file_path)
                self.timeline.load_video(file_path)
                
    def generate_proxy(self, input_file, proxy_quality, proxy_folder):
        """Generar proxy del video"""
        import os
        
        # Usar la carpeta especificada para el proxy
        proxy_filename = f"proxy_{os.path.basename(input_file)}"
        proxy_file = os.path.join(proxy_folder, proxy_filename)
        
        # Extraer porcentaje de calidad
        quality_percent = proxy_quality.split('(')[1].split('%')[0].strip()
        
        # Mostrar diálogo de progreso
        progress_dialog = ProxyProgressDialog(self)
        progress_dialog.set_description(f"Generando proxy al {quality_percent}%...")
        progress_dialog.show()
        
        # Crear hilo de generación
        proxy_thread = ProxyGeneratorThread(input_file, proxy_file, quality_percent)
        proxy_thread.progress_updated.connect(progress_dialog.update_progress)
        proxy_thread.finished.connect(lambda success, result: self.on_proxy_finished(success, result, progress_dialog, input_file))
        proxy_thread.start()
        
        # Esperar a que termine (bloqueante)
        while proxy_thread.isRunning():
            QApplication.processEvents()
            
        return proxy_file if os.path.exists(proxy_file) else input_file
        
    def on_proxy_finished(self, success, result, dialog, original_file):
        """Cuando termina la generación de proxy"""
        dialog.close()
        if success:
            print(f"Proxy generado exitosamente: {result}")
        else:
            print(f"Error generando proxy: {result}")
            dialog.set_description(f"Error: {result}")
            
    def on_export_video(self):
        """Exportar video"""
        if not self.video_editor.has_video():
            return
            
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            'Exportar Video',
            '',
            'Videos (*.mp4);;Todos los archivos (*)'
        )
        
        if file_path:
            self.video_editor.export_video(file_path)
            
    def on_timeline_position_changed(self, position):
        """Actualizar posición del preview"""
        self.preview.seek_to(position)
        
    def toggle_fullscreen(self):
        """Alternar pantalla completa"""
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
            
    def show_about(self):
        """Mostrar diálogo acerca de"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            'Acerca de Video Editor Linux',
            'Video Editor Linux v1.0\n\n'
            'Editor de video moderno para Linux\n'
            'Interfaz limpia y fácil de usar\n\n'
            'Desarrollado con PyQt6 y FFmpeg'
        )


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('Video Editor Linux')
    
    # Aplicar estilo moderno
    ModernStyle.apply_style(app)
    
    # Crear ventana principal
    window = VideoEditorApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
