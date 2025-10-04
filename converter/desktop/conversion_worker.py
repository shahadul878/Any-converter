"""
Worker thread for handling file conversions.
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from PySide6.QtCore import QThread, pyqtSignal

from ..core.image import ImageConverter
from ..core.video import VideoConverter
from ..core.utils import is_image_file, is_video_file, get_safe_filename


class ConversionWorker(QThread):
    """Worker thread for file conversion operations."""
    
    # Signals
    progress_updated = pyqtSignal(int, int, str)  # current, total, filename
    file_completed = pyqtSignal(dict)  # result dictionary
    conversion_finished = pyqtSignal(list)  # all results
    error_occurred = pyqtSignal(str)  # error message
    
    def __init__(self, files: List[str], output_dir: str, settings: Dict[str, Any],
                 image_converter: ImageConverter, video_converter: VideoConverter):
        super().__init__()
        
        self.files = files
        self.output_dir = output_dir
        self.settings = settings
        self.image_converter = image_converter
        self.video_converter = video_converter
        
        self.results = []
    
    def run(self):
        """Run the conversion process."""
        try:
            total_files = len(self.files)
            
            for i, file_path in enumerate(self.files):
                # Update progress
                filename = os.path.basename(file_path)
                self.progress_updated.emit(i + 1, total_files, filename)
                
                # Convert file
                result = self.convert_single_file(file_path)
                self.results.append(result)
                
                # Emit file completed signal
                self.file_completed.emit(result)
            
            # Emit conversion finished signal
            self.conversion_finished.emit(self.results)
            
        except Exception as e:
            self.error_occurred.emit(str(e))
    
    def convert_single_file(self, file_path: str) -> Dict[str, Any]:
        """Convert a single file."""
        try:
            # Generate output filename
            input_path = Path(file_path)
            output_filename = get_safe_filename(input_path.stem)
            
            # Determine output extension
            if "format" in self.settings:
                output_ext = f".{self.settings['format']}"
            else:
                output_ext = input_path.suffix
            
            output_path = os.path.join(self.output_dir, f"{output_filename}{output_ext}")
            
            # Ensure output directory exists
            os.makedirs(self.output_dir, exist_ok=True)
            
            # Convert based on file type
            if is_image_file(file_path):
                result = self.image_converter.convert(file_path, output_path, self.settings)
            elif is_video_file(file_path):
                result = self.video_converter.convert(file_path, output_path, self.settings)
            else:
                result = {
                    "success": False,
                    "error": "Unsupported file type",
                    "input_path": file_path,
                    "output_path": output_path
                }
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "input_path": file_path,
                "output_path": ""
            }
