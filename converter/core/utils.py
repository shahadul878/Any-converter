"""
Utility functions for file handling and validation.
"""

import os
import mimetypes
from pathlib import Path
from typing import Dict, Any, Optional, List
import hashlib


def get_file_info(file_path: str) -> Dict[str, Any]:
    """
    Get comprehensive file information.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary with file information
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    stat = path.stat()
    mime_type, _ = mimetypes.guess_type(str(path))
    
    return {
        "name": path.name,
        "stem": path.stem,
        "suffix": path.suffix.lower(),
        "size": stat.st_size,
        "size_mb": round(stat.st_size / (1024 * 1024), 2),
        "mime_type": mime_type,
        "is_image": is_image_file(str(path)),
        "is_video": is_video_file(str(path)),
        "created": stat.st_ctime,
        "modified": stat.st_mtime,
    }


def validate_file(file_path: str, allowed_extensions: Optional[List[str]] = None) -> bool:
    """
    Validate if file exists and has allowed extension.
    
    Args:
        file_path: Path to the file
        allowed_extensions: List of allowed file extensions
        
    Returns:
        True if file is valid
    """
    if not os.path.exists(file_path):
        return False
    
    if allowed_extensions:
        ext = Path(file_path).suffix.lower()
        return ext in allowed_extensions
    
    return True


def is_image_file(file_path: str) -> bool:
    """Check if file is an image."""
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', 
                       '.webp', '.svg', '.ico', '.heic', '.heif', '.avif'}
    return Path(file_path).suffix.lower() in image_extensions


def is_video_file(file_path: str) -> bool:
    """Check if file is a video."""
    video_extensions = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', 
                       '.m4v', '.3gp', '.ogv', '.ts', '.mts', '.m2ts'}
    return Path(file_path).suffix.lower() in video_extensions


def get_file_hash(file_path: str, algorithm: str = 'md5') -> str:
    """
    Calculate file hash.
    
    Args:
        file_path: Path to the file
        algorithm: Hash algorithm ('md5', 'sha1', 'sha256')
        
    Returns:
        Hexadecimal hash string
    """
    hash_func = getattr(hashlib, algorithm)()
    
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_func.update(chunk)
    
    return hash_func.hexdigest()


def ensure_directory(directory: str) -> None:
    """Ensure directory exists, create if it doesn't."""
    Path(directory).mkdir(parents=True, exist_ok=True)


def get_safe_filename(filename: str) -> str:
    """
    Get a safe filename by removing/replacing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Safe filename
    """
    import re
    # Remove or replace invalid characters
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove multiple underscores
    safe_name = re.sub(r'_+', '_', safe_name)
    # Remove leading/trailing underscores and dots
    safe_name = safe_name.strip('_.')
    
    return safe_name if safe_name else 'converted_file'


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def get_available_formats() -> Dict[str, List[str]]:
    """
    Get available conversion formats.
    
    Returns:
        Dictionary with image and video formats
    """
    return {
        "image": [
            "jpg", "jpeg", "png", "gif", "bmp", "tiff", "tif", 
            "webp", "ico", "heic", "avif"
        ],
        "video": [
            "mp4", "avi", "mov", "wmv", "flv", "webm", "mkv", 
            "m4v", "3gp", "ogv"
        ]
    }
