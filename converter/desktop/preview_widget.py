"""
Preview widget for images and videos.
"""

import os
from pathlib import Path
from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame, QSizePolicy
)
from PySide6.QtCore import Qt, QSize, QTimer
from PySide6.QtGui import QPixmap, QFont, QPainter, QPen

from ..core.utils import is_image_file, is_video_file
from ..core.image import ImageConverter
from ..core.video import VideoConverter


class PreviewWidget(QWidget):
    """Widget for previewing images and videos."""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Initialize converters
        self.image_converter = ImageConverter()
        self.video_converter = VideoConverter()
        
        # Current file
        self.current_file = None
        
        # Setup UI
        self.setup_ui()
        
        # Style
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f0f0;
                border: 1px solid #ccc;
            }
            QLabel {
                color: #666;
                font-size: 14px;
            }
        """)
    
    def setup_ui(self):
        """Setup the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Scroll area for content
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setFrameStyle(QFrame.NoFrame)
        
        # Content widget
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setAlignment(Qt.AlignCenter)
        
        self.scroll_area.setWidget(self.content_widget)
        layout.addWidget(self.scroll_area)
        
        # Default message
        self.show_default_message()
    
    def load_file(self, file_path: str):
        """Load a file for preview."""
        if not os.path.exists(file_path):
            self.show_error("File not found")
            return
        
        self.current_file = file_path
        
        try:
            if is_image_file(file_path):
                self.load_image(file_path)
            elif is_video_file(file_path):
                self.load_video(file_path)
            else:
                self.show_error("Unsupported file type")
        except Exception as e:
            self.show_error(f"Error loading file: {str(e)}")
    
    def load_image(self, image_path: str):
        """Load and display an image."""
        # Clear previous content
        self.clear_content()
        
        try:
            # Load image
            pixmap = QPixmap(image_path)
            
            if pixmap.isNull():
                self.show_error("Unable to load image")
                return
            
            # Create image label
            image_label = QLabel()
            image_label.setAlignment(Qt.AlignCenter)
            image_label.setScaledContents(False)
            
            # Scale image to fit widget
            scaled_pixmap = self.scale_pixmap_to_fit(pixmap)
            image_label.setPixmap(scaled_pixmap)
            
            # Add to layout
            self.content_layout.addWidget(image_label)
            
            # Add image info
            self.add_image_info(image_path, pixmap)
            
        except Exception as e:
            self.show_error(f"Error loading image: {str(e)}")
    
    def load_video(self, video_path: str):
        """Load and display video information."""
        # Clear previous content
        self.clear_content()
        
        try:
            # Get video info
            video_info = self.video_converter.get_video_info(video_path)
            
            if "error" in video_info:
                self.show_error(f"Error getting video info: {video_info['error']}")
                return
            
            # Create video info display
            info_widget = self.create_video_info_widget(video_info)
            self.content_layout.addWidget(info_widget)
            
            # Try to create thumbnail
            self.create_video_thumbnail(video_path)
            
        except Exception as e:
            self.show_error(f"Error loading video: {str(e)}")
    
    def create_video_thumbnail(self, video_path: str):
        """Create and display video thumbnail."""
        try:
            # Create temporary thumbnail
            import tempfile
            temp_dir = tempfile.gettempdir()
            thumbnail_path = os.path.join(temp_dir, "video_thumbnail.jpg")
            
            # Create thumbnail
            result = self.video_converter.create_thumbnail(
                video_path, thumbnail_path, "00:00:01", (320, 240)
            )
            
            if result["success"] and os.path.exists(thumbnail_path):
                # Load thumbnail
                pixmap = QPixmap(thumbnail_path)
                
                if not pixmap.isNull():
                    # Create thumbnail label
                    thumbnail_label = QLabel("Video Thumbnail")
                    thumbnail_label.setAlignment(Qt.AlignCenter)
                    thumbnail_label.setStyleSheet("font-weight: bold; margin-top: 20px;")
                    self.content_layout.addWidget(thumbnail_label)
                    
                    # Scale thumbnail
                    scaled_pixmap = self.scale_pixmap_to_fit(pixmap, max_size=(320, 240))
                    image_label = QLabel()
                    image_label.setAlignment(Qt.AlignCenter)
                    image_label.setPixmap(scaled_pixmap)
                    self.content_layout.addWidget(image_label)
                
                # Clean up temporary file
                try:
                    os.remove(thumbnail_path)
                except:
                    pass
            
        except Exception as e:
            # Thumbnail creation failed, but that's okay
            pass
    
    def create_video_info_widget(self, video_info: dict) -> QWidget:
        """Create widget displaying video information."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignCenter)
        
        # Title
        title_label = QLabel("Video Information")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setStyleSheet("color: #333; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Video details
        details = []
        
        if "width" in video_info and "height" in video_info:
            details.append(f"Resolution: {video_info['width']} x {video_info['height']}")
        
        if "duration" in video_info:
            duration = video_info["duration"]
            hours = int(duration // 3600)
            minutes = int((duration % 3600) // 60)
            seconds = int(duration % 60)
            if hours > 0:
                details.append(f"Duration: {hours:02d}:{minutes:02d}:{seconds:02d}")
            else:
                details.append(f"Duration: {minutes:02d}:{seconds:02d}")
        
        if "video_codec" in video_info:
            details.append(f"Video Codec: {video_info['video_codec']}")
        
        if "audio_codec" in video_info:
            details.append(f"Audio Codec: {video_info['audio_codec']}")
        
        if "fps" in video_info:
            details.append(f"Frame Rate: {video_info['fps']:.2f} fps")
        
        if "file_info" in video_info:
            file_size = video_info["file_info"]["size_mb"]
            details.append(f"File Size: {file_size:.2f} MB")
        
        # Add detail labels
        for detail in details:
            label = QLabel(detail)
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("margin: 2px; color: #555;")
            layout.addWidget(label)
        
        return widget
    
    def add_image_info(self, image_path: str, pixmap: QPixmap):
        """Add image information below the preview."""
        try:
            # Get image info
            image_info = self.image_converter.get_image_info(image_path)
            
            if "error" in image_info:
                return
            
            # Create info widget
            info_widget = QWidget()
            info_layout = QVBoxLayout(info_widget)
            info_layout.setAlignment(Qt.AlignCenter)
            
            # Title
            title_label = QLabel("Image Information")
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setFont(QFont("Arial", 14, QFont.Bold))
            title_label.setStyleSheet("color: #333; margin-top: 20px;")
            info_layout.addWidget(title_label)
            
            # Details
            details = []
            
            if "width" in image_info and "height" in image_info:
                details.append(f"Dimensions: {image_info['width']} x {image_info['height']}")
            
            if "format" in image_info:
                details.append(f"Format: {image_info['format']}")
            
            if "mode" in image_info:
                details.append(f"Color Mode: {image_info['mode']}")
            
            if "file_info" in image_info:
                file_size = image_info["file_info"]["size_mb"]
                details.append(f"File Size: {file_size:.2f} MB")
            
            # Add detail labels
            for detail in details:
                label = QLabel(detail)
                label.setAlignment(Qt.AlignCenter)
                label.setStyleSheet("margin: 2px; color: #555;")
                info_layout.addWidget(label)
            
            self.content_layout.addWidget(info_widget)
            
        except Exception as e:
            # Info display failed, but that's okay
            pass
    
    def scale_pixmap_to_fit(self, pixmap: QPixmap, max_size: tuple = None) -> QPixmap:
        """Scale pixmap to fit within the widget."""
        if max_size is None:
            max_size = (800, 600)
        
        max_width, max_height = max_size
        original_width = pixmap.width()
        original_height = pixmap.height()
        
        # Calculate scale factor
        scale_w = max_width / original_width
        scale_h = max_height / original_height
        scale = min(scale_w, scale_h, 1.0)  # Don't scale up
        
        # Calculate new size
        new_width = int(original_width * scale)
        new_height = int(original_height * scale)
        
        # Scale pixmap
        return pixmap.scaled(new_width, new_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    
    def show_default_message(self):
        """Show default message when no file is loaded."""
        self.clear_content()
        
        label = QLabel("Select a file to preview")
        label.setAlignment(Qt.AlignCenter)
        label.setFont(QFont("Arial", 16))
        label.setStyleSheet("color: #999;")
        
        self.content_layout.addWidget(label)
    
    def show_error(self, message: str):
        """Show error message."""
        self.clear_content()
        
        label = QLabel(f"Error: {message}")
        label.setAlignment(Qt.AlignCenter)
        label.setFont(QFont("Arial", 14))
        label.setStyleSheet("color: #d32f2f;")
        
        self.content_layout.addWidget(label)
    
    def clear_content(self):
        """Clear all content from the widget."""
        # Remove all widgets from layout
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
    
    def clear(self):
        """Clear the preview widget."""
        self.current_file = None
        self.show_default_message()
