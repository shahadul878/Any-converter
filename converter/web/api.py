"""
FastAPI routes for the web application.
"""

import os
import tempfile
import zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import aiofiles

from ..core import ImageConverter, VideoConverter, ConversionPresets
from ..core.utils import is_image_file, is_video_file, get_safe_filename, ensure_directory


router = APIRouter()

# Initialize converters
image_converter = ImageConverter()
video_converter = VideoConverter()
presets = ConversionPresets()

# Temporary directory for uploads
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
ensure_directory(UPLOAD_DIR)
ensure_directory(OUTPUT_DIR)


class ConversionSettings(BaseModel):
    """Conversion settings model."""
    quality: Optional[int] = 85
    optimize: Optional[bool] = True
    progressive: Optional[bool] = False
    format: Optional[str] = None
    crf: Optional[int] = 23
    preset: Optional[str] = "medium"
    codec: Optional[str] = "h264"
    audio_codec: Optional[str] = "aac"
    audio_bitrate: Optional[str] = "128k"
    resize: Optional[Dict[str, int]] = None
    metadata: Optional[Dict[str, str]] = None


class ConversionResponse(BaseModel):
    """Conversion response model."""
    success: bool
    message: str
    download_url: Optional[str] = None
    error: Optional[str] = None


@router.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Convert Any API", "version": "1.0.0"}


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@router.get("/presets")
async def get_presets():
    """Get available conversion presets."""
    return {
        "image_presets": presets.get_image_presets(),
        "video_presets": presets.get_video_presets()
    }


@router.post("/convert/image")
async def convert_image(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    settings: str = Form("{}")
):
    """Convert an image file."""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not is_image_file(file.filename):
            raise HTTPException(status_code=400, detail="Unsupported image format")
        
        # Save uploaded file
        upload_path = os.path.join(UPLOAD_DIR, file.filename)
        async with aiofiles.open(upload_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Parse settings
        import json
        try:
            conversion_settings = json.loads(settings)
        except:
            conversion_settings = {}
        
        # Generate output filename
        input_path = Path(file.filename)
        output_filename = get_safe_filename(input_path.stem)
        output_ext = conversion_settings.get("format", input_path.suffix[1:])
        output_path = os.path.join(OUTPUT_DIR, f"{output_filename}.{output_ext}")
        
        # Convert image
        result = image_converter.convert(upload_path, output_path, conversion_settings)
        
        if result["success"]:
            # Clean up uploaded file
            background_tasks.add_task(cleanup_file, upload_path)
            
            return ConversionResponse(
                success=True,
                message="Image converted successfully",
                download_url=f"/api/v1/download/{os.path.basename(output_path)}"
            )
        else:
            # Clean up files
            background_tasks.add_task(cleanup_file, upload_path)
            if os.path.exists(output_path):
                background_tasks.add_task(cleanup_file, output_path)
            
            return ConversionResponse(
                success=False,
                message="Image conversion failed",
                error=result.get("error", "Unknown error")
            )
    
    except Exception as e:
        return ConversionResponse(
            success=False,
            message="Conversion failed",
            error=str(e)
        )


@router.post("/convert/video")
async def convert_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    settings: str = Form("{}")
):
    """Convert a video file."""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not is_video_file(file.filename):
            raise HTTPException(status_code=400, detail="Unsupported video format")
        
        # Save uploaded file
        upload_path = os.path.join(UPLOAD_DIR, file.filename)
        async with aiofiles.open(upload_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Parse settings
        import json
        try:
            conversion_settings = json.loads(settings)
        except:
            conversion_settings = {}
        
        # Generate output filename
        input_path = Path(file.filename)
        output_filename = get_safe_filename(input_path.stem)
        output_ext = conversion_settings.get("format", input_path.suffix[1:])
        output_path = os.path.join(OUTPUT_DIR, f"{output_filename}.{output_ext}")
        
        # Convert video
        result = video_converter.convert(upload_path, output_path, conversion_settings)
        
        if result["success"]:
            # Clean up uploaded file
            background_tasks.add_task(cleanup_file, upload_path)
            
            return ConversionResponse(
                success=True,
                message="Video converted successfully",
                download_url=f"/api/v1/download/{os.path.basename(output_path)}"
            )
        else:
            # Clean up files
            background_tasks.add_task(cleanup_file, upload_path)
            if os.path.exists(output_path):
                background_tasks.add_task(cleanup_file, output_path)
            
            return ConversionResponse(
                success=False,
                message="Video conversion failed",
                error=result.get("error", "Unknown error")
            )
    
    except Exception as e:
        return ConversionResponse(
            success=False,
            message="Conversion failed",
            error=str(e)
        )


@router.post("/convert/batch")
async def convert_batch(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    settings: str = Form("{}"),
    output_format: str = Form("zip")
):
    """Convert multiple files in batch."""
    try:
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Parse settings
        import json
        try:
            conversion_settings = json.loads(settings)
        except:
            conversion_settings = {}
        
        uploaded_files = []
        converted_files = []
        
        # Save uploaded files
        for file in files:
            if not file.filename:
                continue
            
            upload_path = os.path.join(UPLOAD_DIR, file.filename)
            async with aiofiles.open(upload_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            uploaded_files.append({
                "filename": file.filename,
                "path": upload_path,
                "is_image": is_image_file(file.filename),
                "is_video": is_video_file(file.filename)
            })
        
        # Convert files
        for file_info in uploaded_files:
            try:
                # Generate output filename
                input_path = Path(file_info["filename"])
                output_filename = get_safe_filename(input_path.stem)
                
                if file_info["is_image"]:
                    output_ext = conversion_settings.get("format", "webp")
                    converter = image_converter
                elif file_info["is_video"]:
                    output_ext = conversion_settings.get("format", "mp4")
                    converter = video_converter
                else:
                    continue
                
                output_path = os.path.join(OUTPUT_DIR, f"{output_filename}.{output_ext}")
                
                # Convert file
                result = converter.convert(file_info["path"], output_path, conversion_settings)
                
                if result["success"]:
                    converted_files.append(output_path)
                
            except Exception as e:
                print(f"Error converting {file_info['filename']}: {str(e)}")
        
        # Create zip file if requested
        if output_format == "zip" and converted_files:
            zip_path = os.path.join(OUTPUT_DIR, "converted_files.zip")
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in converted_files:
                    zipf.write(file_path, os.path.basename(file_path))
            
            # Clean up individual files
            for file_path in converted_files:
                background_tasks.add_task(cleanup_file, file_path)
            
            # Clean up uploaded files
            for file_info in uploaded_files:
                background_tasks.add_task(cleanup_file, file_info["path"])
            
            return ConversionResponse(
                success=True,
                message=f"Batch conversion completed: {len(converted_files)} files converted",
                download_url=f"/api/v1/download/{os.path.basename(zip_path)}"
            )
        
        elif converted_files:
            # Return first converted file
            first_file = converted_files[0]
            
            # Clean up other files
            for file_path in converted_files[1:]:
                background_tasks.add_task(cleanup_file, file_path)
            
            # Clean up uploaded files
            for file_info in uploaded_files:
                background_tasks.add_task(cleanup_file, file_info["path"])
            
            return ConversionResponse(
                success=True,
                message=f"Batch conversion completed: {len(converted_files)} files converted",
                download_url=f"/api/v1/download/{os.path.basename(first_file)}"
            )
        
        else:
            # Clean up uploaded files
            for file_info in uploaded_files:
                background_tasks.add_task(cleanup_file, file_info["path"])
            
            return ConversionResponse(
                success=False,
                message="No files were successfully converted",
                error="All conversions failed"
            )
    
    except Exception as e:
        return ConversionResponse(
            success=False,
            message="Batch conversion failed",
            error=str(e)
        )


@router.get("/download/{filename}")
async def download_file(filename: str):
    """Download a converted file."""
    file_path = os.path.join(OUTPUT_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        file_path,
        filename=filename,
        media_type='application/octet-stream'
    )


@router.get("/info/{file_type}")
async def get_file_info(file_type: str, filename: str):
    """Get information about a file."""
    try:
        if file_type not in ["image", "video"]:
            raise HTTPException(status_code=400, detail="Invalid file type")
        
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        if file_type == "image":
            info = image_converter.get_image_info(file_path)
        else:
            info = video_converter.get_video_info(file_path)
        
        return {"success": True, "info": info}
    
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.post("/thumbnail")
async def create_thumbnail(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    time_offset: str = Form("00:00:01"),
    width: int = Form(320),
    height: int = Form(240)
):
    """Create a thumbnail from a video."""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not is_video_file(file.filename):
            raise HTTPException(status_code=400, detail="File must be a video")
        
        # Save uploaded file
        upload_path = os.path.join(UPLOAD_DIR, file.filename)
        async with aiofiles.open(upload_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Generate thumbnail filename
        input_path = Path(file.filename)
        thumbnail_filename = f"{get_safe_filename(input_path.stem)}_thumbnail.jpg"
        thumbnail_path = os.path.join(OUTPUT_DIR, thumbnail_filename)
        
        # Create thumbnail
        result = video_converter.create_thumbnail(
            upload_path, thumbnail_path, time_offset, (width, height)
        )
        
        if result["success"]:
            # Clean up uploaded file
            background_tasks.add_task(cleanup_file, upload_path)
            
            return ConversionResponse(
                success=True,
                message="Thumbnail created successfully",
                download_url=f"/api/v1/download/{thumbnail_filename}"
            )
        else:
            # Clean up files
            background_tasks.add_task(cleanup_file, upload_path)
            if os.path.exists(thumbnail_path):
                background_tasks.add_task(cleanup_file, thumbnail_path)
            
            return ConversionResponse(
                success=False,
                message="Thumbnail creation failed",
                error=result.get("error", "Unknown error")
            )
    
    except Exception as e:
        return ConversionResponse(
            success=False,
            message="Thumbnail creation failed",
            error=str(e)
        )


@router.post("/extract-audio")
async def extract_audio(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    audio_format: str = Form("mp3"),
    bitrate: str = Form("192k")
):
    """Extract audio from a video."""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not is_video_file(file.filename):
            raise HTTPException(status_code=400, detail="File must be a video")
        
        # Save uploaded file
        upload_path = os.path.join(UPLOAD_DIR, file.filename)
        async with aiofiles.open(upload_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Generate audio filename
        input_path = Path(file.filename)
        audio_filename = f"{get_safe_filename(input_path.stem)}.{audio_format}"
        audio_path = os.path.join(OUTPUT_DIR, audio_filename)
        
        # Extract audio
        result = video_converter.extract_audio(
            upload_path, audio_path, audio_format, bitrate
        )
        
        if result["success"]:
            # Clean up uploaded file
            background_tasks.add_task(cleanup_file, upload_path)
            
            return ConversionResponse(
                success=True,
                message="Audio extracted successfully",
                download_url=f"/api/v1/download/{audio_filename}"
            )
        else:
            # Clean up files
            background_tasks.add_task(cleanup_file, upload_path)
            if os.path.exists(audio_path):
                background_tasks.add_task(cleanup_file, audio_path)
            
            return ConversionResponse(
                success=False,
                message="Audio extraction failed",
                error=result.get("error", "Unknown error")
            )
    
    except Exception as e:
        return ConversionResponse(
            success=False,
            message="Audio extraction failed",
            error=str(e)
        )


async def cleanup_file(file_path: str):
    """Clean up a temporary file."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except:
        pass  # Ignore cleanup errors
