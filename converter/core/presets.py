"""
Conversion presets for common use cases.
"""

from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class ConversionPreset:
    """A conversion preset with predefined settings."""
    name: str
    description: str
    settings: Dict[str, Any]
    file_extension: str


class ConversionPresets:
    """Collection of predefined conversion presets."""
    
    # Image presets
    IMAGE_PRESETS = {
        "web_friendly": ConversionPreset(
            name="Web Friendly",
            description="Optimized for web use - small size, good quality",
            settings={
                "quality": 85,
                "optimize": True,
                "progressive": True,
                "format": "webp"
            },
            file_extension="webp"
        ),
        
        "high_quality": ConversionPreset(
            name="High Quality",
            description="Maximum quality for archival purposes",
            settings={
                "quality": 95,
                "optimize": False,
                "progressive": False,
                "format": "png"
            },
            file_extension="png"
        ),
        
        "social_media": ConversionPreset(
            name="Social Media",
            description="Optimized for social media platforms",
            settings={
                "quality": 80,
                "optimize": True,
                "progressive": True,
                "format": "jpg",
                "max_width": 1920,
                "max_height": 1080
            },
            file_extension="jpg"
        ),
        
        "thumbnail": ConversionPreset(
            name="Thumbnail",
            description="Small thumbnail images",
            settings={
                "quality": 75,
                "optimize": True,
                "progressive": True,
                "format": "jpg",
                "max_width": 300,
                "max_height": 300
            },
            file_extension="jpg"
        ),
        
        "print_ready": ConversionPreset(
            name="Print Ready",
            description="High resolution for printing",
            settings={
                "quality": 100,
                "optimize": False,
                "progressive": False,
                "format": "tiff",
                "dpi": 300
            },
            file_extension="tiff"
        ),
        
        "archive": ConversionPreset(
            name="Archive",
            description="Lossless compression for archiving",
            settings={
                "quality": 100,
                "optimize": True,
                "progressive": False,
                "format": "png"
            },
            file_extension="png"
        )
    }
    
    # Video presets
    VIDEO_PRESETS = {
        "web_optimized": ConversionPreset(
            name="Web Optimized",
            description="Small file size, good quality for web streaming",
            settings={
                "crf": 28,
                "preset": "medium",
                "format": "mp4",
                "codec": "h264",
                "audio_codec": "aac",
                "audio_bitrate": "128k"
            },
            file_extension="mp4"
        ),
        
        "high_quality": ConversionPreset(
            name="High Quality",
            description="Maximum quality for archival purposes",
            settings={
                "crf": 18,
                "preset": "slow",
                "format": "mp4",
                "codec": "h264",
                "audio_codec": "aac",
                "audio_bitrate": "320k"
            },
            file_extension="mp4"
        ),
        
        "mobile_friendly": ConversionPreset(
            name="Mobile Friendly",
            description="Optimized for mobile devices",
            settings={
                "crf": 30,
                "preset": "fast",
                "format": "mp4",
                "codec": "h264",
                "audio_codec": "aac",
                "audio_bitrate": "96k",
                "max_width": 1280,
                "max_height": 720
            },
            file_extension="mp4"
        ),
        
        "social_media": ConversionPreset(
            name="Social Media",
            description="Optimized for social media platforms",
            settings={
                "crf": 26,
                "preset": "medium",
                "format": "mp4",
                "codec": "h264",
                "audio_codec": "aac",
                "audio_bitrate": "128k",
                "max_width": 1920,
                "max_height": 1080
            },
            file_extension="mp4"
        ),
        
        "archive": ConversionPreset(
            name="Archive",
            description="Lossless compression for archiving",
            settings={
                "crf": 0,
                "preset": "veryslow",
                "format": "mkv",
                "codec": "h264",
                "audio_codec": "flac",
                "audio_bitrate": "320k"
            },
            file_extension="mkv"
        ),
        
        "streaming": ConversionPreset(
            name="Streaming",
            description="Optimized for live streaming",
            settings={
                "crf": 32,
                "preset": "ultrafast",
                "format": "mp4",
                "codec": "h264",
                "audio_codec": "aac",
                "audio_bitrate": "128k",
                "max_width": 1280,
                "max_height": 720
            },
            file_extension="mp4"
        )
    }
    
    @classmethod
    def get_image_presets(cls) -> Dict[str, ConversionPreset]:
        """Get all image presets."""
        return cls.IMAGE_PRESETS
    
    @classmethod
    def get_video_presets(cls) -> Dict[str, ConversionPreset]:
        """Get all video presets."""
        return cls.VIDEO_PRESETS
    
    @classmethod
    def get_preset(cls, preset_type: str, preset_name: str) -> ConversionPreset:
        """
        Get a specific preset.
        
        Args:
            preset_type: 'image' or 'video'
            preset_name: Name of the preset
            
        Returns:
            ConversionPreset object
            
        Raises:
            KeyError: If preset not found
        """
        if preset_type == "image":
            presets = cls.IMAGE_PRESETS
        elif preset_type == "video":
            presets = cls.VIDEO_PRESETS
        else:
            raise ValueError(f"Invalid preset type: {preset_type}")
        
        if preset_name not in presets:
            raise KeyError(f"Preset '{preset_name}' not found in {preset_type} presets")
        
        return presets[preset_name]
    
    @classmethod
    def get_preset_names(cls, preset_type: str) -> List[str]:
        """
        Get list of preset names for a given type.
        
        Args:
            preset_type: 'image' or 'video'
            
        Returns:
            List of preset names
        """
        if preset_type == "image":
            return list(cls.IMAGE_PRESETS.keys())
        elif preset_type == "video":
            return list(cls.VIDEO_PRESETS.keys())
        else:
            raise ValueError(f"Invalid preset type: {preset_type}")
    
    @classmethod
    def create_custom_preset(cls, name: str, description: str, settings: Dict[str, Any], 
                           file_extension: str, preset_type: str) -> ConversionPreset:
        """
        Create a custom preset.
        
        Args:
            name: Preset name
            description: Preset description
            settings: Conversion settings
            file_extension: Output file extension
            preset_type: 'image' or 'video'
            
        Returns:
            New ConversionPreset object
        """
        preset = ConversionPreset(
            name=name,
            description=description,
            settings=settings,
            file_extension=file_extension
        )
        
        if preset_type == "image":
            cls.IMAGE_PRESETS[name] = preset
        elif preset_type == "video":
            cls.VIDEO_PRESETS[name] = preset
        else:
            raise ValueError(f"Invalid preset type: {preset_type}")
        
        return preset
