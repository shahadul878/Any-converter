"""
Image conversion engine using Pillow and pyvips.
"""

import os
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, Union
from PIL import Image, ImageOps, ExifTags
import pyvips
from .utils import get_file_info, ensure_directory, get_safe_filename
from .presets import ConversionPreset


class ImageConverter:
    """Image conversion engine with support for multiple formats and operations."""
    
    # Supported input formats
    SUPPORTED_INPUT_FORMATS = {
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', 
        '.webp', '.ico', '.heic', '.heif', '.avif', '.svg'
    }
    
    # Supported output formats
    SUPPORTED_OUTPUT_FORMATS = {
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', 
        '.webp', '.ico', '.heic', '.avif'
    }
    
    def __init__(self):
        """Initialize the image converter."""
        self.temp_dir = tempfile.gettempdir()
    
    def convert(self, input_path: str, output_path: str, 
                settings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Convert an image with given settings.
        
        Args:
            input_path: Path to input image
            output_path: Path for output image
            settings: Conversion settings
            
        Returns:
            Dictionary with conversion results
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        # Validate input format
        input_ext = Path(input_path).suffix.lower()
        if input_ext not in self.SUPPORTED_INPUT_FORMATS:
            raise ValueError(f"Unsupported input format: {input_ext}")
        
        # Default settings
        default_settings = {
            "quality": 85,
            "optimize": True,
            "progressive": False,
            "format": None,
            "resize": None,
            "crop": None,
            "rotate": 0,
            "flip": None,
            "enhance": False,
            "strip_metadata": False,
            "dpi": None,
            "background": None
        }
        
        if settings:
            default_settings.update(settings)
        
        settings = default_settings
        
        # Ensure output directory exists
        ensure_directory(os.path.dirname(output_path))
        
        try:
            # Choose conversion method based on format
            if self._should_use_pyvips(input_path, output_path, settings):
                result = self._convert_with_pyvips(input_path, output_path, settings)
            else:
                result = self._convert_with_pillow(input_path, output_path, settings)
            
            # Get output file info
            output_info = get_file_info(output_path)
            
            return {
                "success": True,
                "input_path": input_path,
                "output_path": output_path,
                "input_size": get_file_info(input_path)["size"],
                "output_size": output_info["size"],
                "compression_ratio": round(
                    (1 - output_info["size"] / get_file_info(input_path)["size"]) * 100, 2
                ),
                "settings_used": settings
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "input_path": input_path,
                "output_path": output_path
            }
    
    def convert_with_preset(self, input_path: str, output_path: str, 
                           preset: ConversionPreset) -> Dict[str, Any]:
        """
        Convert image using a preset.
        
        Args:
            input_path: Path to input image
            output_path: Path for output image
            preset: ConversionPreset object
            
        Returns:
            Dictionary with conversion results
        """
        # Update output path with preset extension if needed
        if not output_path.endswith(preset.file_extension):
            output_path = str(Path(output_path).with_suffix(f".{preset.file_extension}"))
        
        return self.convert(input_path, output_path, preset.settings)
    
    def batch_convert(self, input_files: list, output_dir: str, 
                     settings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Convert multiple images in batch.
        
        Args:
            input_files: List of input file paths
            output_dir: Output directory
            settings: Conversion settings
            
        Returns:
            Dictionary with batch conversion results
        """
        results = []
        successful = 0
        failed = 0
        
        ensure_directory(output_dir)
        
        for input_file in input_files:
            try:
                # Generate output filename
                input_path = Path(input_file)
                output_filename = get_safe_filename(input_path.stem)
                
                # Determine output extension
                if settings and "format" in settings:
                    output_ext = f".{settings['format']}"
                else:
                    output_ext = input_path.suffix
                
                output_path = os.path.join(output_dir, f"{output_filename}{output_ext}")
                
                # Convert
                result = self.convert(input_file, output_path, settings)
                results.append(result)
                
                if result["success"]:
                    successful += 1
                else:
                    failed += 1
                    
            except Exception as e:
                results.append({
                    "success": False,
                    "error": str(e),
                    "input_path": input_file
                })
                failed += 1
        
        return {
            "total_files": len(input_files),
            "successful": successful,
            "failed": failed,
            "results": results
        }
    
    def get_image_info(self, image_path: str) -> Dict[str, Any]:
        """
        Get detailed image information.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with image information
        """
        try:
            with Image.open(image_path) as img:
                info = {
                    "format": img.format,
                    "mode": img.mode,
                    "size": img.size,
                    "width": img.width,
                    "height": img.height,
                    "has_transparency": img.mode in ('RGBA', 'LA') or 'transparency' in img.info,
                    "exif": self._get_exif_data(img),
                    "file_info": get_file_info(image_path)
                }
                
                # Calculate aspect ratio
                if img.width and img.height:
                    info["aspect_ratio"] = round(img.width / img.height, 2)
                
                return info
                
        except Exception as e:
            return {
                "error": str(e),
                "file_info": get_file_info(image_path)
            }
    
    def create_thumbnail(self, image_path: str, output_path: str, 
                        size: Tuple[int, int] = (200, 200)) -> Dict[str, Any]:
        """
        Create a thumbnail of an image.
        
        Args:
            image_path: Path to input image
            output_path: Path for thumbnail
            size: Thumbnail size (width, height)
            
        Returns:
            Dictionary with thumbnail creation results
        """
        try:
            with Image.open(image_path) as img:
                # Create thumbnail maintaining aspect ratio
                img.thumbnail(size, Image.Resampling.LANCZOS)
                
                # Save thumbnail
                ensure_directory(os.path.dirname(output_path))
                img.save(output_path, optimize=True, quality=85)
                
                return {
                    "success": True,
                    "input_path": image_path,
                    "output_path": output_path,
                    "thumbnail_size": img.size
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "input_path": image_path,
                "output_path": output_path
            }
    
    def _convert_with_pillow(self, input_path: str, output_path: str, 
                           settings: Dict[str, Any]) -> None:
        """Convert image using Pillow."""
        with Image.open(input_path) as img:
            # Handle rotation based on EXIF data
            if not settings.get("strip_metadata", False):
                img = ImageOps.exif_transpose(img)
            
            # Apply rotation
            if settings.get("rotate", 0) != 0:
                img = img.rotate(settings["rotate"], expand=True)
            
            # Apply flip
            if settings.get("flip"):
                flip_type = settings["flip"]
                if flip_type == "horizontal":
                    img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                elif flip_type == "vertical":
                    img = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            
            # Apply resize
            if settings.get("resize"):
                resize_settings = settings["resize"]
                if isinstance(resize_settings, tuple):
                    img = img.resize(resize_settings, Image.Resampling.LANCZOS)
                elif isinstance(resize_settings, dict):
                    width = resize_settings.get("width")
                    height = resize_settings.get("height")
                    max_width = resize_settings.get("max_width")
                    max_height = resize_settings.get("max_height")
                    
                    if width and height:
                        img = img.resize((width, height), Image.Resampling.LANCZOS)
                    elif max_width or max_height:
                        img.thumbnail((max_width or img.width, max_height or img.height), 
                                    Image.Resampling.LANCZOS)
            
            # Apply crop
            if settings.get("crop"):
                crop_box = settings["crop"]
                img = img.crop(crop_box)
            
            # Handle format conversion
            output_format = settings.get("format")
            if output_format:
                # Handle format-specific conversions
                if output_format.upper() == "JPEG" and img.mode in ('RGBA', 'LA'):
                    # JPEG doesn't support transparency
                    background = settings.get("background", (255, 255, 255))
                    if isinstance(background, str):
                        background = Image.new('RGB', img.size, background)
                    elif isinstance(background, tuple):
                        background = Image.new('RGB', img.size, background)
                    
                    if img.mode == 'RGBA':
                        background.paste(img, mask=img.split()[-1])
                    else:
                        background.paste(img)
                    img = background
                
                elif output_format.upper() == "WEBP" and img.mode not in ('RGB', 'RGBA'):
                    img = img.convert('RGBA')
            
            # Prepare save options
            save_options = {}
            
            if output_format:
                save_options["format"] = output_format.upper()
            
            if settings.get("quality") is not None:
                save_options["quality"] = settings["quality"]
            
            if settings.get("optimize"):
                save_options["optimize"] = True
            
            if settings.get("progressive"):
                save_options["progressive"] = True
            
            if settings.get("dpi"):
                save_options["dpi"] = settings["dpi"]
            
            # Strip metadata if requested
            if settings.get("strip_metadata"):
                save_options["exif"] = b""
            
            # Save image
            img.save(output_path, **save_options)
    
    def _convert_with_pyvips(self, input_path: str, output_path: str, 
                           settings: Dict[str, Any]) -> None:
        """Convert image using pyvips for better performance with large images."""
        try:
            # Load image with pyvips
            img = pyvips.Image.new_from_file(input_path)
            
            # Apply operations
            if settings.get("rotate", 0) != 0:
                img = img.rotate(settings["rotate"])
            
            if settings.get("resize"):
                resize_settings = settings["resize"]
                if isinstance(resize_settings, dict):
                    max_width = resize_settings.get("max_width")
                    max_height = resize_settings.get("max_height")
                    
                    if max_width or max_height:
                        # Calculate scale factor
                        scale_w = max_width / img.width if max_width else 1
                        scale_h = max_height / img.height if max_height else 1
                        scale = min(scale_w, scale_h)
                        
                        if scale < 1:
                            img = img.resize(scale)
            
            # Prepare save options
            save_options = {}
            
            if settings.get("quality") is not None:
                save_options["Q"] = settings["quality"]
            
            if settings.get("optimize"):
                save_options["strip"] = True
            
            # Save image
            img.write_to_file(output_path, **save_options)
            
        except Exception:
            # Fallback to Pillow if pyvips fails
            self._convert_with_pillow(input_path, output_path, settings)
    
    def _should_use_pyvips(self, input_path: str, output_path: str, 
                          settings: Dict[str, Any]) -> bool:
        """Determine if pyvips should be used for conversion."""
        # Use pyvips for large images or specific formats
        try:
            file_size = get_file_info(input_path)["size"]
            return file_size > 10 * 1024 * 1024  # 10MB threshold
        except:
            return False
    
    def _get_exif_data(self, img: Image.Image) -> Optional[Dict[str, Any]]:
        """Extract EXIF data from image."""
        try:
            if hasattr(img, '_getexif') and img._getexif() is not None:
                exif_data = {}
                for tag_id, value in img._getexif().items():
                    tag = ExifTags.TAGS.get(tag_id, tag_id)
                    exif_data[tag] = value
                return exif_data
        except:
            pass
        return None
