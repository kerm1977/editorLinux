"""
Diálogo de Importación de Video
Modal para seleccionar aspecto y opciones de proxy
"""

import os
import json
from pathlib import Path
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QComboBox, QPushButton, QButtonGroup, QRadioButton,
                             QFrame, QGridLayout, QGroupBox, QFileDialog,
                             QListWidget, QListWidgetItem, QInputDialog, QLineEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class ImportDialog(QDialog):
    """Diálogo para configurar importación de video"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_aspect = "16:9"
        self.proxy_quality = "No generar Proxy"
        self.proxy_folder = self.get_default_proxy_folder()
        self.favorite_folders = self.load_favorite_folders()
        self.init_ui()
        
    def init_ui(self):
        """Inicializar interfaz del diálogo"""
        self.setWindowTitle("Configurar Importación")
        self.setMinimumSize(550, 600)
        self.setStyleSheet("""
            QDialog {
                background-color: #2d2d32;
                color: #dcdcdc;
            }
            QLabel {
                color: #dcdcdc;
                font-size: 12px;
            }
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
            QComboBox {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                padding: 6px;
                font-size: 12px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3a3a40;
                color: #dcdcdc;
                selection-background-color: #2a82da;
            }
            QRadioButton {
                color: #dcdcdc;
                font-size: 11px;
                spacing: 8px;
            }
            QRadioButton::indicator {
                width: 16px;
                height: 16px;
                border: 2px solid #4a4a50;
                border-radius: 8px;
                background-color: #3a3a40;
            }
            QRadioButton::indicator:checked {
                background-color: #2a82da;
                border: 2px solid #2a82da;
            }
            QPushButton {
                background-color: #2a82da;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a92ea;
            }
            QPushButton:pressed {
                background-color: #1a72ca;
            }
            QPushButton#cancelBtn {
                background-color: #4a4a50;
            }
            QPushButton#cancelBtn:hover {
                background-color: #5a5a60;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Título
        title = QLabel("Configuración de Importación")
        title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #dcdcdc;
            }
        """)
        layout.addWidget(title)
        
        # Sección de aspecto
        aspect_group = QGroupBox("Relación de Aspecto")
        aspect_layout = QVBoxLayout(aspect_group)
        aspect_layout.setSpacing(8)
        
        # Grid de botones de aspecto
        aspect_grid = QGridLayout()
        aspect_grid.setSpacing(8)
        
        aspects = [
            ("1:1", "Cuadrado"),
            ("4:5", "Portrait"),
            ("9:16", "Móvil"),
            ("16:9", "Widescreen"),
            ("4:3", "Clásico"),
            ("2:1", "Cinemático"),
            ("3:4", "Portrait"),
            ("3:2", "Clásico"),
            ("2:3", "Portrait"),
            ("1:2", "Portrait"),
            ("5:4", "Clásico"),
            ("21:9", "Ultrawide")
        ]
        
        self.aspect_buttons = QButtonGroup(self)
        self.aspect_buttons.setExclusive(True)
        
        row, col = 0, 0
        for aspect, description in aspects:
            btn = QRadioButton(f"{aspect}\n<span style='color: #888; font-size: 9px;'>{description}</span>")
            self.aspect_buttons.addButton(btn)
            if aspect == "16:9":
                btn.setChecked(True)
            aspect_grid.addWidget(btn, row, col)
            col += 1
            if col >= 3:
                col = 0
                row += 1
                
        aspect_layout.addLayout(aspect_grid)
        layout.addWidget(aspect_group)
        
        # Sección de proxy
        proxy_group = QGroupBox("Generación de Proxy")
        proxy_layout = QVBoxLayout(proxy_group)
        proxy_layout.setSpacing(8)
        
        proxy_label = QLabel("Calidad del proxy (para edición fluida):")
        proxy_label.setStyleSheet("color: #aaa; font-size: 10px;")
        proxy_layout.addWidget(proxy_label)
        
        self.proxy_combo = QComboBox()
        self.proxy_combo.addItems([
            "No generar Proxy (Predeterminado)",
            "Proxy 10% (Ultra rápido)",
            "Proxy 25% (Muy rápido)",
            "Proxy 50% (Rápido)",
            "Proxy 75% (Balanceado)",
            "Proxy 80% (Alta calidad)"
        ])
        self.proxy_combo.setCurrentIndex(0)
        proxy_layout.addWidget(self.proxy_combo)
        
        proxy_info = QLabel("Los proxies son versiones de baja resolución para editar más fluidamente.")
        proxy_info.setStyleSheet("color: #888; font-size: 9px; font-style: italic;")
        proxy_info.setWordWrap(True)
        proxy_layout.addWidget(proxy_info)
        
        # Selector de carpeta de proxy
        folder_layout = QHBoxLayout()
        
        folder_label = QLabel("Carpeta de proxy:")
        folder_label.setStyleSheet("color: #aaa; font-size: 10px;")
        folder_layout.addWidget(folder_label)
        
        self.folder_path_label = QLabel(self.proxy_folder)
        self.folder_path_label.setStyleSheet("""
            QLabel {
                color: #2a82da;
                font-size: 10px;
                background-color: #1d1d22;
                padding: 4px 8px;
                border-radius: 3px;
            }
        """)
        self.folder_path_label.setWordWrap(True)
        folder_layout.addWidget(self.folder_path_label, stretch=1)
        
        browse_btn = QPushButton("📁")
        browse_btn.setFixedSize(28, 28)
        browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                border: none;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        browse_btn.clicked.connect(self.browse_proxy_folder)
        folder_layout.addWidget(browse_btn)
        
        proxy_layout.addLayout(folder_layout)
        
        # Lista de carpetas favoritas
        favorites_layout = QVBoxLayout()
        favorites_label = QLabel("Carpetas favoritas:")
        favorites_label.setStyleSheet("color: #aaa; font-size: 10px;")
        favorites_layout.addWidget(favorites_label)
        
        self.favorites_list = QListWidget()
        self.favorites_list.setMaximumHeight(80)
        self.favorites_list.setStyleSheet("""
            QListWidget {
                background-color: #3a3a40;
                border: 1px solid #4a4a50;
                border-radius: 4px;
                color: #dcdcdc;
                font-size: 10px;
            }
            QListWidget::item {
                padding: 4px;
                border-radius: 2px;
            }
            QListWidget::item:selected {
                background-color: #2a82da;
            }
            QListWidget::item:hover {
                background-color: #4a4a50;
            }
        """)
        self.favorites_list.itemDoubleClicked.connect(self.on_favorite_selected)
        favorites_layout.addWidget(self.favorites_list)
        
        # Botones de favoritos
        fav_buttons_layout = QHBoxLayout()
        
        add_fav_btn = QPushButton("⭐ Agregar actual")
        add_fav_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: none;
                border-radius: 4px;
                padding: 6px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        add_fav_btn.clicked.connect(self.add_current_to_favorites)
        fav_buttons_layout.addWidget(add_fav_btn)
        
        new_folder_btn = QPushButton("➕ Nueva carpeta")
        new_folder_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: none;
                border-radius: 4px;
                padding: 6px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        new_folder_btn.clicked.connect(self.create_new_folder)
        fav_buttons_layout.addWidget(new_folder_btn)
        
        remove_fav_btn = QPushButton("🗑️ Eliminar")
        remove_fav_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: none;
                border-radius: 4px;
                padding: 6px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        remove_fav_btn.clicked.connect(self.remove_favorite)
        fav_buttons_layout.addWidget(remove_fav_btn)
        
        restore_btn = QPushButton("🔄 Restaurar predeterminado")
        restore_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a40;
                color: #dcdcdc;
                border: none;
                border-radius: 4px;
                padding: 6px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #4a4a50;
            }
        """)
        restore_btn.clicked.connect(self.restore_default_folder)
        fav_buttons_layout.addWidget(restore_btn)
        
        favorites_layout.addLayout(fav_buttons_layout)
        proxy_layout.addLayout(favorites_layout)
        
        # Cargar favoritos en la lista
        self.update_favorites_list()
        
        layout.addWidget(proxy_group)
        
        layout.addStretch()
        
        # Botones
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(12)
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        import_btn = QPushButton("Importar Video")
        import_btn.clicked.connect(self.accept)
        buttons_layout.addWidget(import_btn)
        
        layout.addLayout(buttons_layout)
        
        # Conectar señal de selección de aspecto
        self.aspect_buttons.buttonClicked.connect(self.on_aspect_selected)
        
    def on_aspect_selected(self, button):
        """Cuando se selecciona un aspecto"""
        text = button.text().split('\n')[0]
        self.selected_aspect = text
        
    def get_settings(self):
        """Obtener configuración seleccionada"""
        # Obtener aspecto seleccionado
        for btn in self.aspect_buttons.buttons():
            if btn.isChecked():
                self.selected_aspect = btn.text().split('\n')[0]
                break
                
        # Obtener calidad de proxy
        self.proxy_quality = self.proxy_combo.currentText()
        
        return {
            'aspect': self.selected_aspect,
            'proxy': self.proxy_quality,
            'proxy_folder': self.proxy_folder
        }
        
    def get_default_proxy_folder(self):
        """Obtener carpeta predeterminada para proxies"""
        # Crear carpeta "Video" en el home del usuario
        home = Path.home()
        video_folder = home / "Video" / "Proxies"
        video_folder.mkdir(parents=True, exist_ok=True)
        return str(video_folder)
        
    def load_favorite_folders(self):
        """Cargar carpetas favoritas desde archivo"""
        config_file = Path.home() / ".video_editor" / "proxy_favorites.json"
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
        
    def save_favorite_folders(self):
        """Guardar carpetas favoritas en archivo"""
        config_file = Path.home() / ".video_editor" / "proxy_favorites.json"
        config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(config_file, 'w') as f:
            json.dump(self.favorite_folders, f)
            
    def update_favorites_list(self):
        """Actualizar lista de favoritos en la UI"""
        self.favorites_list.clear()
        for folder in self.favorite_folders:
            item = QListWidgetItem(folder)
            self.favorites_list.addItem(item)
            
    def browse_proxy_folder(self):
        """Seleccionar carpeta para proxies"""
        folder = QFileDialog.getExistingDirectory(
            self,
            'Seleccionar carpeta para proxies',
            self.proxy_folder
        )
        if folder:
            self.proxy_folder = folder
            self.folder_path_label.setText(folder)
            
    def on_favorite_selected(self, item):
        """Cuando se selecciona un favorito"""
        self.proxy_folder = item.text()
        self.folder_path_label.setText(item.text())
        
    def add_current_to_favorites(self):
        """Agregar carpeta actual a favoritos"""
        if self.proxy_folder not in self.favorite_folders:
            self.favorite_folders.append(self.proxy_folder)
            self.save_favorite_folders()
            self.update_favorites_list()
            
    def create_new_folder(self):
        """Crear nueva carpeta para proxies"""
        folder_name, ok = QInputDialog.getText(
            self,
            'Nueva carpeta',
            'Nombre de la carpeta:',
            QLineEdit.EchoMode.Normal
        )
        if ok and folder_name:
            new_folder = Path(self.proxy_folder) / folder_name
            new_folder.mkdir(parents=True, exist_ok=True)
            self.proxy_folder = str(new_folder)
            self.folder_path_label.setText(str(new_folder))
            
    def remove_favorite(self):
        """Eliminar carpeta seleccionada de favoritos"""
        current_row = self.favorites_list.currentRow()
        if current_row >= 0:
            item = self.favorites_list.takeItem(current_row)
            if item:
                folder = item.text()
                if folder in self.favorite_folders:
                    self.favorite_folders.remove(folder)
                    self.save_favorite_folders()
                    self.update_favorites_list()
                    
    def restore_default_folder(self):
        """Restaurar carpeta predeterminada"""
        self.proxy_folder = self.get_default_proxy_folder()
        self.folder_path_label.setText(self.proxy_folder)
