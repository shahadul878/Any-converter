"""
Main window for the desktop application.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QPushButton, QLabel, QProgressBar, QListWidget, QListWidgetItem,
    QFileDialog, QMessageBox, QGroupBox, QComboBox, QSpinBox,
    QCheckBox, QSlider, QTextEdit, QSplitter, QFrame, QGridLayout,
    QFormLayout, QScrollArea
)
from PySide6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSize
from PySide6.QtGui import QPixmap, QFont, QDragEnterEvent, QDropEvent, QIcon

from ..core import ImageConverter, VideoConverter, ConversionPresets
from ..core.utils import is_image_file, is_video_file, get_file_info, format_file_size
from .preview_widget import PreviewWidget
from .conversion_worker import ConversionWorker


class MainWindow(QMainWindow):
    """Main window of the desktop application."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Convert Any - Image & Video Converter")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)
        
        # Initialize converters
        self.image_converter = ImageConverter()
        self.video_converter = VideoConverter()
        self.presets = ConversionPresets()
        
        # Conversion queue
        self.conversion_queue = []
        self.current_conversion = None
        
        # Setup UI
        self.setup_ui()
        self.setup_connections()
        self.setup_drag_drop()
        
        # Status
        self.setStatusBar(self.statusBar())
        self.statusBar().showMessage("Ready")
    
    def setup_ui(self):
        """Setup the user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Create splitter
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel - File list and controls
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - Preview and settings
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        # Set splitter proportions
        splitter.setSizes([400, 800])
    
    def create_left_panel(self) -> QWidget:
        """Create the left panel with file list and controls."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # File operations group
        file_group = QGroupBox("File Operations")
        file_layout = QVBoxLayout(file_group)
        
        # Add files button
        self.add_files_btn = QPushButton("Add Files")
        self.add_files_btn.setMinimumHeight(40)
        file_layout.addWidget(self.add_files_btn)
        
        # Add folder button
        self.add_folder_btn = QPushButton("Add Folder")
        self.add_folder_btn.setMinimumHeight(40)
        file_layout.addWidget(self.add_folder_btn)
        
        # Clear list button
        self.clear_list_btn = QPushButton("Clear List")
        self.clear_list_btn.setMinimumHeight(40)
        file_layout.addWidget(self.clear_list_btn)
        
        layout.addWidget(file_group)
        
        # File list
        files_group = QGroupBox("Files to Convert")
        files_layout = QVBoxLayout(files_group)
        
        self.file_list = QListWidget()
        self.file_list.setDragDropMode(QListWidget.InternalMove)
        files_layout.addWidget(self.file_list)
        
        layout.addWidget(files_group)
        
        # Conversion controls
        conversion_group = QGroupBox("Conversion")
        conversion_layout = QVBoxLayout(conversion_group)
        
        # Start conversion button
        self.start_conversion_btn = QPushButton("Start Conversion")
        self.start_conversion_btn.setMinimumHeight(50)
        self.start_conversion_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        conversion_layout.addWidget(self.start_conversion_btn)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        conversion_layout.addWidget(self.progress_bar)
        
        # Progress label
        self.progress_label = QLabel("")
        self.progress_label.setVisible(False)
        conversion_layout.addWidget(self.progress_label)
        
        layout.addWidget(conversion_group)
        
        # Output directory
        output_group = QGroupBox("Output")
        output_layout = QVBoxLayout(output_group)
        
        output_layout.addWidget(QLabel("Output Directory:"))
        
        output_dir_layout = QHBoxLayout()
        self.output_dir_label = QLabel("~/Downloads/Converted")
        self.output_dir_label.setStyleSheet("border: 1px solid #ccc; padding: 5px;")
        output_dir_layout.addWidget(self.output_dir_label)
        
        self.browse_output_btn = QPushButton("Browse")
        output_dir_layout.addWidget(self.browse_output_btn)
        
        output_layout.addLayout(output_dir_layout)
        
        layout.addWidget(output_group)
        
        # Set default output directory
        self.output_directory = str(Path.home() / "Downloads" / "Converted")
        self.update_output_directory()
        
        layout.addStretch()
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """Create the right panel with tabs and settings."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # Image tab
        self.image_tab = self.create_image_tab()
        self.tab_widget.addTab(self.image_tab, "Image Conversion")
        
        # Video tab
        self.video_tab = self.create_video_tab()
        self.tab_widget.addTab(self.video_tab, "Video Conversion")
        
        # Preview tab
        self.preview_tab = self.create_preview_tab()
        self.tab_widget.addTab(self.preview_tab, "Preview")
        
        return panel
    
    def create_image_tab(self) -> QWidget:
        """Create the image conversion tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Presets
        presets_group = QGroupBox("Presets")
        presets_layout = QVBoxLayout(presets_group)
        
        self.image_preset_combo = QComboBox()
        image_presets = self.presets.get_image_presets()
        for preset_name, preset in image_presets.items():
            self.image_preset_combo.addItem(preset.name, preset_name)
        presets_layout.addWidget(self.image_preset_combo)
        
        layout.addWidget(presets_group)
        
        # Format settings
        format_group = QGroupBox("Format Settings")
        format_layout = QFormLayout(format_group)
        
        # Output format
        self.image_format_combo = QComboBox()
        self.image_format_combo.addItems(["jpg", "png", "webp", "tiff", "bmp", "gif"])
        format_layout.addRow("Output Format:", self.image_format_combo)
        
        # Quality
        self.image_quality_slider = QSlider(Qt.Horizontal)
        self.image_quality_slider.setRange(1, 100)
        self.image_quality_slider.setValue(85)
        self.image_quality_label = QLabel("85")
        quality_layout = QHBoxLayout()
        quality_layout.addWidget(self.image_quality_slider)
        quality_layout.addWidget(self.image_quality_label)
        format_layout.addRow("Quality:", quality_layout)
        
        # Optimize
        self.image_optimize_check = QCheckBox("Optimize")
        self.image_optimize_check.setChecked(True)
        format_layout.addRow("", self.image_optimize_check)
        
        # Progressive
        self.image_progressive_check = QCheckBox("Progressive")
        format_layout.addRow("", self.image_progressive_check)
        
        layout.addWidget(format_group)
        
        # Resize settings
        resize_group = QGroupBox("Resize Settings")
        resize_layout = QFormLayout(resize_group)
        
        # Enable resize
        self.image_resize_check = QCheckBox("Enable Resize")
        resize_layout.addRow("", self.image_resize_check)
        
        # Max width
        self.image_max_width_spin = QSpinBox()
        self.image_max_width_spin.setRange(1, 10000)
        self.image_max_width_spin.setValue(1920)
        resize_layout.addRow("Max Width:", self.image_max_width_spin)
        
        # Max height
        self.image_max_height_spin = QSpinBox()
        self.image_max_height_spin.setRange(1, 10000)
        self.image_max_height_spin.setValue(1080)
        resize_layout.addRow("Max Height:", self.image_max_height_spin)
        
        layout.addWidget(resize_group)
        
        layout.addStretch()
        
        return tab
    
    def create_video_tab(self) -> QWidget:
        """Create the video conversion tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Presets
        presets_group = QGroupBox("Presets")
        presets_layout = QVBoxLayout(presets_group)
        
        self.video_preset_combo = QComboBox()
        video_presets = self.presets.get_video_presets()
        for preset_name, preset in video_presets.items():
            self.video_preset_combo.addItem(preset.name, preset_name)
        presets_layout.addWidget(self.video_preset_combo)
        
        layout.addWidget(presets_group)
        
        # Format settings
        format_group = QGroupBox("Format Settings")
        format_layout = QFormLayout(format_group)
        
        # Output format
        self.video_format_combo = QComboBox()
        self.video_format_combo.addItems(["mp4", "avi", "mov", "webm", "mkv"])
        format_layout.addRow("Output Format:", self.video_format_combo)
        
        # CRF
        self.video_crf_slider = QSlider(Qt.Horizontal)
        self.video_crf_slider.setRange(0, 51)
        self.video_crf_slider.setValue(23)
        self.video_crf_label = QLabel("23")
        crf_layout = QHBoxLayout()
        crf_layout.addWidget(self.video_crf_slider)
        crf_layout.addWidget(self.video_crf_label)
        format_layout.addRow("CRF (Quality):", crf_layout)
        
        # Preset
        self.video_preset_combo2 = QComboBox()
        self.video_preset_combo2.addItems(["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"])
        self.video_preset_combo2.setCurrentText("medium")
        format_layout.addRow("Encoding Preset:", self.video_preset_combo2)
        
        layout.addWidget(format_group)
        
        # Audio settings
        audio_group = QGroupBox("Audio Settings")
        audio_layout = QFormLayout(audio_group)
        
        # Audio codec
        self.video_audio_codec_combo = QComboBox()
        self.video_audio_codec_combo.addItems(["aac", "mp3", "copy"])
        format_layout.addRow("Audio Codec:", self.video_audio_codec_combo)
        
        # Audio bitrate
        self.video_audio_bitrate_combo = QComboBox()
        self.video_audio_bitrate_combo.addItems(["64k", "96k", "128k", "192k", "256k", "320k"])
        self.video_audio_bitrate_combo.setCurrentText("128k")
        format_layout.addRow("Audio Bitrate:", self.video_audio_bitrate_combo)
        
        layout.addWidget(audio_group)
        
        # Resize settings
        resize_group = QGroupBox("Resize Settings")
        resize_layout = QFormLayout(resize_group)
        
        # Enable resize
        self.video_resize_check = QCheckBox("Enable Resize")
        resize_layout.addRow("", self.video_resize_check)
        
        # Max width
        self.video_max_width_spin = QSpinBox()
        self.video_max_width_spin.setRange(1, 10000)
        self.video_max_width_spin.setValue(1920)
        resize_layout.addRow("Max Width:", self.video_max_width_spin)
        
        # Max height
        self.video_max_height_spin = QSpinBox()
        self.video_max_height_spin.setRange(1, 10000)
        self.video_max_height_spin.setValue(1080)
        resize_layout.addRow("Max Height:", self.video_max_height_spin)
        
        layout.addWidget(resize_group)
        
        layout.addStretch()
        
        return tab
    
    def create_preview_tab(self) -> QWidget:
        """Create the preview tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Preview widget
        self.preview_widget = PreviewWidget()
        layout.addWidget(self.preview_widget)
        
        # File info
        info_group = QGroupBox("File Information")
        info_layout = QVBoxLayout(info_group)
        
        self.file_info_text = QTextEdit()
        self.file_info_text.setReadOnly(True)
        self.file_info_text.setMaximumHeight(200)
        info_layout.addWidget(self.file_info_text)
        
        layout.addWidget(info_group)
        
        return tab
    
    def setup_connections(self):
        """Setup signal connections."""
        # File operations
        self.add_files_btn.clicked.connect(self.add_files)
        self.add_folder_btn.clicked.connect(self.add_folder)
        self.clear_list_btn.clicked.connect(self.clear_file_list)
        self.browse_output_btn.clicked.connect(self.browse_output_directory)
        
        # Conversion
        self.start_conversion_btn.clicked.connect(self.start_conversion)
        
        # File list selection
        self.file_list.currentRowChanged.connect(self.on_file_selected)
        
        # Settings changes
        self.image_quality_slider.valueChanged.connect(
            lambda v: self.image_quality_label.setText(str(v))
        )
        self.video_crf_slider.valueChanged.connect(
            lambda v: self.video_crf_label.setText(str(v))
        )
        
        # Preset changes
        self.image_preset_combo.currentTextChanged.connect(self.apply_image_preset)
        self.video_preset_combo.currentTextChanged.connect(self.apply_video_preset)
    
    def setup_drag_drop(self):
        """Setup drag and drop functionality."""
        self.setAcceptDrops(True)
        self.file_list.setAcceptDrops(True)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def dropEvent(self, event: QDropEvent):
        """Handle drop event."""
        files = []
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if os.path.isfile(file_path):
                files.append(file_path)
        
        if files:
            self.add_files_to_list(files)
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def add_files(self):
        """Add files to the conversion list."""
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Files to Convert",
            "", "All Supported (*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp *.mp4 *.avi *.mov *.wmv *.flv *.webm *.mkv);;"
                "Image Files (*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp);;"
                "Video Files (*.mp4 *.avi *.mov *.wmv *.flv *.webm *.mkv);;"
                "All Files (*)"
        )
        
        if files:
            self.add_files_to_list(files)
    
    def add_folder(self):
        """Add all files from a folder to the conversion list."""
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        
        if folder:
            files = []
            for root, dirs, filenames in os.walk(folder):
                for filename in filenames:
                    file_path = os.path.join(root, filename)
                    if is_image_file(file_path) or is_video_file(file_path):
                        files.append(file_path)
            
            if files:
                self.add_files_to_list(files)
            else:
                QMessageBox.information(self, "No Files", "No supported files found in the selected folder.")
    
    def add_files_to_list(self, files: List[str]):
        """Add files to the conversion list."""
        for file_path in files:
            if is_image_file(file_path) or is_video_file(file_path):
                # Check if file already exists in list
                existing_items = [
                    self.file_list.item(i).data(Qt.UserRole) 
                    for i in range(self.file_list.count())
                ]
                
                if file_path not in existing_items:
                    item = QListWidgetItem()
                    item.setText(os.path.basename(file_path))
                    item.setData(Qt.UserRole, file_path)
                    
                    # Add file type icon
                    if is_image_file(file_path):
                        item.setIcon(QIcon(":/icons/image.png"))
                    else:
                        item.setIcon(QIcon(":/icons/video.png"))
                    
                    self.file_list.addItem(item)
        
        self.update_conversion_button_state()
    
    def clear_file_list(self):
        """Clear the file list."""
        self.file_list.clear()
        self.preview_widget.clear()
        self.file_info_text.clear()
        self.update_conversion_button_state()
    
    def browse_output_directory(self):
        """Browse for output directory."""
        directory = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        
        if directory:
            self.output_directory = directory
            self.update_output_directory()
    
    def update_output_directory(self):
        """Update the output directory display."""
        self.output_dir_label.setText(self.output_directory)
    
    def on_file_selected(self, row: int):
        """Handle file selection in the list."""
        if row >= 0:
            item = self.file_list.item(row)
            if item:
                file_path = item.data(Qt.UserRole)
                self.preview_widget.load_file(file_path)
                self.update_file_info(file_path)
    
    def update_file_info(self, file_path: str):
        """Update file information display."""
        try:
            info = get_file_info(file_path)
            
            info_text = f"""
File: {info['name']}
Size: {format_file_size(info['size'])}
Type: {'Image' if info['is_image'] else 'Video'}
Modified: {info['modified']}
            """.strip()
            
            if info['is_image']:
                img_info = self.image_converter.get_image_info(file_path)
                if 'error' not in img_info:
                    info_text += f"\nDimensions: {img_info['width']} x {img_info['height']}"
                    info_text += f"\nFormat: {img_info['format']}"
                    info_text += f"\nMode: {img_info['mode']}"
            else:
                video_info = self.video_converter.get_video_info(file_path)
                if 'error' not in video_info:
                    info_text += f"\nDimensions: {video_info.get('width', 'N/A')} x {video_info.get('height', 'N/A')}"
                    info_text += f"\nDuration: {video_info.get('duration', 'N/A'):.2f}s"
                    info_text += f"\nCodec: {video_info.get('video_codec', 'N/A')}"
            
            self.file_info_text.setText(info_text)
            
        except Exception as e:
            self.file_info_text.setText(f"Error loading file info: {str(e)}")
    
    def apply_image_preset(self, preset_name: str):
        """Apply image preset settings."""
        try:
            preset = self.presets.get_preset("image", preset_name)
            
            # Update format
            format_index = self.image_format_combo.findText(preset.settings.get("format", "webp"))
            if format_index >= 0:
                self.image_format_combo.setCurrentIndex(format_index)
            
            # Update quality
            if "quality" in preset.settings:
                self.image_quality_slider.setValue(preset.settings["quality"])
            
            # Update checkboxes
            self.image_optimize_check.setChecked(preset.settings.get("optimize", False))
            self.image_progressive_check.setChecked(preset.settings.get("progressive", False))
            
            # Update resize settings
            if "max_width" in preset.settings:
                self.image_max_width_spin.setValue(preset.settings["max_width"])
            if "max_height" in preset.settings:
                self.image_max_height_spin.setValue(preset.settings["max_height"])
            
        except Exception as e:
            QMessageBox.warning(self, "Preset Error", f"Error applying preset: {str(e)}")
    
    def apply_video_preset(self, preset_name: str):
        """Apply video preset settings."""
        try:
            preset = self.presets.get_preset("video", preset_name)
            
            # Update format
            format_index = self.video_format_combo.findText(preset.settings.get("format", "mp4"))
            if format_index >= 0:
                self.video_format_combo.setCurrentIndex(format_index)
            
            # Update CRF
            if "crf" in preset.settings:
                self.video_crf_slider.setValue(preset.settings["crf"])
            
            # Update preset
            preset_index = self.video_preset_combo2.findText(preset.settings.get("preset", "medium"))
            if preset_index >= 0:
                self.video_preset_combo2.setCurrentIndex(preset_index)
            
            # Update audio settings
            if "audio_codec" in preset.settings:
                audio_index = self.video_audio_codec_combo.findText(preset.settings["audio_codec"])
                if audio_index >= 0:
                    self.video_audio_codec_combo.setCurrentIndex(audio_index)
            
            if "audio_bitrate" in preset.settings:
                bitrate_index = self.video_audio_bitrate_combo.findText(preset.settings["audio_bitrate"])
                if bitrate_index >= 0:
                    self.video_audio_bitrate_combo.setCurrentIndex(bitrate_index)
            
            # Update resize settings
            if "max_width" in preset.settings:
                self.video_max_width_spin.setValue(preset.settings["max_width"])
            if "max_height" in preset.settings:
                self.video_max_height_spin.setValue(preset.settings["max_height"])
            
        except Exception as e:
            QMessageBox.warning(self, "Preset Error", f"Error applying preset: {str(e)}")
    
    def get_conversion_settings(self) -> Dict[str, Any]:
        """Get current conversion settings based on selected tab."""
        if self.tab_widget.currentIndex() == 0:  # Image tab
            settings = {
                "format": self.image_format_combo.currentText(),
                "quality": self.image_quality_slider.value(),
                "optimize": self.image_optimize_check.isChecked(),
                "progressive": self.image_progressive_check.isChecked(),
            }
            
            if self.image_resize_check.isChecked():
                settings["resize"] = {
                    "max_width": self.image_max_width_spin.value(),
                    "max_height": self.image_max_height_spin.value()
                }
            
            return settings
        
        else:  # Video tab
            settings = {
                "format": self.video_format_combo.currentText(),
                "crf": self.video_crf_slider.value(),
                "preset": self.video_preset_combo2.currentText(),
                "audio_codec": self.video_audio_codec_combo.currentText(),
                "audio_bitrate": self.video_audio_bitrate_combo.currentText(),
            }
            
            if self.video_resize_check.isChecked():
                settings["resize"] = {
                    "max_width": self.video_max_width_spin.value(),
                    "max_height": self.video_max_height_spin.value()
                }
            
            return settings
    
    def start_conversion(self):
        """Start the conversion process."""
        if self.file_list.count() == 0:
            QMessageBox.warning(self, "No Files", "Please add files to convert.")
            return
        
        # Get files to convert
        files_to_convert = []
        for i in range(self.file_list.count()):
            item = self.file_list.item(i)
            files_to_convert.append(item.data(Qt.UserRole))
        
        # Get settings
        settings = self.get_conversion_settings()
        
        # Create conversion worker
        self.conversion_worker = ConversionWorker(
            files_to_convert, self.output_directory, settings, self.image_converter, self.video_converter
        )
        
        # Connect signals
        self.conversion_worker.progress_updated.connect(self.update_progress)
        self.conversion_worker.file_completed.connect(self.on_file_completed)
        self.conversion_worker.conversion_finished.connect(self.on_conversion_finished)
        self.conversion_worker.error_occurred.connect(self.on_conversion_error)
        
        # Start conversion
        self.conversion_worker.start()
        
        # Update UI
        self.start_conversion_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_label.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_label.setText("Starting conversion...")
        
        self.statusBar().showMessage("Conversion in progress...")
    
    def update_progress(self, current: int, total: int, filename: str):
        """Update progress display."""
        progress = int((current / total) * 100) if total > 0 else 0
        self.progress_bar.setValue(progress)
        self.progress_label.setText(f"Converting {filename} ({current}/{total})")
    
    def on_file_completed(self, result: Dict[str, Any]):
        """Handle file conversion completion."""
        if result["success"]:
            self.statusBar().showMessage(f"Completed: {os.path.basename(result['output_path'])}")
        else:
            self.statusBar().showMessage(f"Failed: {os.path.basename(result['input_path'])}")
    
    def on_conversion_finished(self, results: List[Dict[str, Any]]):
        """Handle conversion completion."""
        successful = sum(1 for r in results if r["success"])
        total = len(results)
        
        self.start_conversion_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)
        
        self.statusBar().showMessage(f"Conversion completed: {successful}/{total} files successful")
        
        # Show completion message
        QMessageBox.information(
            self, "Conversion Complete",
            f"Conversion completed!\n\nSuccessful: {successful}\nFailed: {total - successful}\n\nOutput directory: {self.output_directory}"
        )
    
    def on_conversion_error(self, error: str):
        """Handle conversion error."""
        self.start_conversion_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)
        
        self.statusBar().showMessage("Conversion failed")
        
        QMessageBox.critical(self, "Conversion Error", f"Conversion failed: {error}")
    
    def update_conversion_button_state(self):
        """Update the state of the conversion button."""
        has_files = self.file_list.count() > 0
        self.start_conversion_btn.setEnabled(has_files)
