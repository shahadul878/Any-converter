"""
Video conversion engine using FFmpeg.
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
import ffmpeg
from .utils import get_file_info, ensure_directory, get_safe_filename
from .presets import ConversionPreset


class VideoConverter:
    """Video conversion engine with support for multiple formats and operations."""
    
    # Supported input formats
    SUPPORTED_INPUT_FORMATS = {
        '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', 
        '.m4v', '.3gp', '.ogv', '.ts', '.mts', '.m2ts', '.mxf'
    }
    
    # Supported output formats
    SUPPORTED_OUTPUT_FORMATS = {
        '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', 
        '.m4v', '.3gp', '.ogv'
    }
    
    def __init__(self):
        """Initialize the video converter."""
        self.temp_dir = tempfile.gettempdir()
        self._check_ffmpeg()
    
    def _check_ffmpeg(self) -> None:
        """Check if FFmpeg is available."""
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError(
                "FFmpeg not found. Please install FFmpeg and ensure it's in your PATH."
            )
    
    def convert(self, input_path: str, output_path: str, 
                settings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Convert a video with given settings.
        
        Args:
            input_path: Path to input video
            output_path: Path for output video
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
            "crf": 23,
            "preset": "medium",
            "codec": "h264",
            "audio_codec": "aac",
            "audio_bitrate": "128k",
            "video_bitrate": None,
            "format": None,
            "resize": None,
            "crop": None,
            "rotate": 0,
            "fps": None,
            "duration": None,
            "start_time": None,
            "end_time": None,
            "filters": [],
            "metadata": {},
            "two_pass": False
        }
        
        if settings:
            default_settings.update(settings)
        
        settings = default_settings
        
        # Ensure output directory exists
        ensure_directory(os.path.dirname(output_path))
        
        try:
            # Get input video info
            input_info = self.get_video_info(input_path)
            
            # Build FFmpeg command
            cmd = self._build_ffmpeg_command(input_path, output_path, settings)
            
            # Execute conversion
            result = self._execute_ffmpeg(cmd, settings.get("two_pass", False))
            
            if result["success"]:
                # Get output file info
                output_info = get_file_info(output_path)
                
                return {
                    "success": True,
                    "input_path": input_path,
                    "output_path": output_path,
                    "input_size": input_info["file_size"],
                    "output_size": output_info["size"],
                    "compression_ratio": round(
                        (1 - output_info["size"] / input_info["file_size"]) * 100, 2
                    ),
                    "input_duration": input_info.get("duration", 0),
                    "output_duration": self.get_video_info(output_path).get("duration", 0),
                    "settings_used": settings
                }
            else:
                return {
                    "success": False,
                    "error": result["error"],
                    "input_path": input_path,
                    "output_path": output_path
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
        Convert video using a preset.
        
        Args:
            input_path: Path to input video
            output_path: Path for output video
            preset: ConversionPreset object
            
        Returns:
            Dictionary with conversion results
        """
        # Update output path with preset extension if needed
        if not output_path.endswith(preset.file_extension):
            output_path = str(Path(output_path).with_suffix(f".{preset.file_extension}"))
        
        return self.convert(input_path, output_path, preset.settings)
    
    def batch_convert(self, input_files: List[str], output_dir: str, 
                     settings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Convert multiple videos in batch.
        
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
    
    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """
        Get detailed video information using FFprobe.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video information
        """
        try:
            # Use ffmpeg-python to get video info
            probe = ffmpeg.probe(video_path)
            
            video_stream = None
            audio_stream = None
            
            for stream in probe['streams']:
                if stream['codec_type'] == 'video' and video_stream is None:
                    video_stream = stream
                elif stream['codec_type'] == 'audio' and audio_stream is None:
                    audio_stream = stream
            
            info = {
                "file_info": get_file_info(video_path),
                "duration": float(probe['format']['duration']),
                "size": int(probe['format']['size']),
                "bitrate": int(probe['format']['bit_rate']),
                "format_name": probe['format']['format_name'],
                "format_long_name": probe['format'].get('format_long_name', ''),
            }
            
            if video_stream:
                info.update({
                    "width": int(video_stream['width']),
                    "height": int(video_stream['height']),
                    "video_codec": video_stream['codec_name'],
                    "video_bitrate": int(video_stream.get('bit_rate', 0)),
                    "fps": eval(video_stream['r_frame_rate']),
                    "aspect_ratio": video_stream.get('display_aspect_ratio', ''),
                    "pixel_format": video_stream.get('pix_fmt', ''),
                })
                
                # Calculate aspect ratio
                if info["width"] and info["height"]:
                    info["aspect_ratio_numeric"] = round(info["width"] / info["height"], 2)
            
            if audio_stream:
                info.update({
                    "audio_codec": audio_stream['codec_name'],
                    "audio_bitrate": int(audio_stream.get('bit_rate', 0)),
                    "audio_channels": int(audio_stream['channels']),
                    "audio_sample_rate": int(audio_stream['sample_rate']),
                })
            
            return info
            
        except Exception as e:
            return {
                "error": str(e),
                "file_info": get_file_info(video_path)
            }
    
    def create_thumbnail(self, video_path: str, output_path: str, 
                        time_offset: str = "00:00:01", size: Tuple[int, int] = (320, 240)) -> Dict[str, Any]:
        """
        Create a thumbnail from a video.
        
        Args:
            video_path: Path to input video
            output_path: Path for thumbnail
            time_offset: Time offset for thumbnail (HH:MM:SS)
            size: Thumbnail size (width, height)
            
        Returns:
            Dictionary with thumbnail creation results
        """
        try:
            ensure_directory(os.path.dirname(output_path))
            
            # Build FFmpeg command for thumbnail
            cmd = [
                'ffmpeg', '-i', video_path,
                '-ss', time_offset,
                '-vframes', '1',
                '-vf', f'scale={size[0]}:{size[1]}',
                '-y',  # Overwrite output file
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return {
                    "success": True,
                    "input_path": video_path,
                    "output_path": output_path,
                    "thumbnail_size": size,
                    "time_offset": time_offset
                }
            else:
                return {
                    "success": False,
                    "error": result.stderr,
                    "input_path": video_path,
                    "output_path": output_path
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "input_path": video_path,
                "output_path": output_path
            }
    
    def extract_audio(self, video_path: str, output_path: str, 
                     audio_format: str = "mp3", bitrate: str = "192k") -> Dict[str, Any]:
        """
        Extract audio from video.
        
        Args:
            video_path: Path to input video
            output_path: Path for audio output
            audio_format: Audio format (mp3, wav, aac, etc.)
            bitrate: Audio bitrate
            
        Returns:
            Dictionary with extraction results
        """
        try:
            ensure_directory(os.path.dirname(output_path))
            
            # Build FFmpeg command for audio extraction
            cmd = [
                'ffmpeg', '-i', video_path,
                '-vn',  # No video
                '-acodec', 'libmp3lame' if audio_format == 'mp3' else 'aac',
                '-ab', bitrate,
                '-y',  # Overwrite output file
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return {
                    "success": True,
                    "input_path": video_path,
                    "output_path": output_path,
                    "audio_format": audio_format,
                    "bitrate": bitrate
                }
            else:
                return {
                    "success": False,
                    "error": result.stderr,
                    "input_path": video_path,
                    "output_path": output_path
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "input_path": video_path,
                "output_path": output_path
            }
    
    def _build_ffmpeg_command(self, input_path: str, output_path: str, 
                            settings: Dict[str, Any]) -> List[str]:
        """Build FFmpeg command from settings."""
        cmd = ['ffmpeg', '-i', input_path]
        
        # Video codec
        if settings.get("codec"):
            cmd.extend(['-c:v', settings["codec"]])
        
        # Audio codec
        if settings.get("audio_codec"):
            cmd.extend(['-c:a', settings["audio_codec"]])
        
        # CRF (Constant Rate Factor)
        if settings.get("crf") is not None:
            cmd.extend(['-crf', str(settings["crf"])])
        
        # Preset
        if settings.get("preset"):
            cmd.extend(['-preset', settings["preset"]])
        
        # Video bitrate
        if settings.get("video_bitrate"):
            cmd.extend(['-b:v', settings["video_bitrate"]])
        
        # Audio bitrate
        if settings.get("audio_bitrate"):
            cmd.extend(['-b:a', settings["audio_bitrate"]])
        
        # FPS
        if settings.get("fps"):
            cmd.extend(['-r', str(settings["fps"])])
        
        # Duration
        if settings.get("duration"):
            cmd.extend(['-t', str(settings["duration"])])
        
        # Start time
        if settings.get("start_time"):
            cmd.extend(['-ss', str(settings["start_time"])])
        
        # End time
        if settings.get("end_time"):
            cmd.extend(['-to', str(settings["end_time"])])
        
        # Build video filters
        video_filters = []
        
        # Resize
        if settings.get("resize"):
            resize_settings = settings["resize"]
            if isinstance(resize_settings, dict):
                max_width = resize_settings.get("max_width")
                max_height = resize_settings.get("max_height")
                width = resize_settings.get("width")
                height = resize_settings.get("height")
                
                if width and height:
                    video_filters.append(f"scale={width}:{height}")
                elif max_width or max_height:
                    video_filters.append(f"scale='min({max_width or 'iw'},iw)':'min({max_height or 'ih'},ih)'")
        
        # Crop
        if settings.get("crop"):
            crop_settings = settings["crop"]
            if isinstance(crop_settings, dict):
                x = crop_settings.get("x", 0)
                y = crop_settings.get("y", 0)
                width = crop_settings.get("width")
                height = crop_settings.get("height")
                
                if width and height:
                    video_filters.append(f"crop={width}:{height}:{x}:{y}")
        
        # Rotate
        if settings.get("rotate", 0) != 0:
            rotate = settings["rotate"]
            if rotate == 90:
                video_filters.append("transpose=1")
            elif rotate == 180:
                video_filters.append("transpose=2,transpose=2")
            elif rotate == 270:
                video_filters.append("transpose=2")
        
        # Add custom filters
        if settings.get("filters"):
            video_filters.extend(settings["filters"])
        
        # Apply video filters
        if video_filters:
            cmd.extend(['-vf', ','.join(video_filters)])
        
        # Metadata
        if settings.get("metadata"):
            for key, value in settings["metadata"].items():
                cmd.extend(['-metadata', f"{key}={value}"])
        
        # Output file
        cmd.extend(['-y', output_path])
        
        return cmd
    
    def _execute_ffmpeg(self, cmd: List[str], two_pass: bool = False) -> Dict[str, Any]:
        """Execute FFmpeg command."""
        try:
            if two_pass:
                # Two-pass encoding
                # First pass
                first_pass_cmd = cmd.copy()
                first_pass_cmd.insert(-2, '-pass')
                first_pass_cmd.insert(-2, '1')
                first_pass_cmd.append('/dev/null' if os.name != 'nt' else 'NUL')
                
                result1 = subprocess.run(first_pass_cmd, capture_output=True, text=True)
                
                if result1.returncode != 0:
                    return {
                        "success": False,
                        "error": f"First pass failed: {result1.stderr}"
                    }
                
                # Second pass
                second_pass_cmd = cmd.copy()
                second_pass_cmd.insert(-2, '-pass')
                second_pass_cmd.insert(-2, '2')
                
                result2 = subprocess.run(second_pass_cmd, capture_output=True, text=True)
                
                if result2.returncode == 0:
                    return {"success": True}
                else:
                    return {
                        "success": False,
                        "error": f"Second pass failed: {result2.stderr}"
                    }
            else:
                # Single pass
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    return {"success": True}
                else:
                    return {
                        "success": False,
                        "error": result.stderr
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
