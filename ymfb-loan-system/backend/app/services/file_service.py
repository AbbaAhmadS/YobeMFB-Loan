"""
File upload and management service
"""
import os
import uuid
import aiofiles
from pathlib import Path
from fastapi import UploadFile, HTTPException
from PIL import Image
import shutil

from app.core.config import settings


ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_DOCUMENT_EXTENSIONS = {".pdf"}
ALLOWED_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | ALLOWED_DOCUMENT_EXTENSIONS


def get_file_extension(filename: str) -> str:
    """Get file extension"""
    return Path(filename).suffix.lower()


def is_allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    ext = get_file_extension(filename)
    return ext in ALLOWED_EXTENSIONS


async def validate_file(file: UploadFile, max_size: int = None, allowed_extensions: set = None) -> None:
    """Validate uploaded file"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    ext = get_file_extension(file.filename)
    if allowed_extensions and ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Check file size
    file_size = 0
    content = await file.read()
    file_size = len(content)
    await file.seek(0)  # Reset file pointer
    
    max_size = max_size or settings.MAX_UPLOAD_SIZE
    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed size of {max_size / 1024 / 1024:.1f}MB"
        )


async def save_uploaded_file(file: UploadFile, subdirectory: str = "") -> str:
    """Save uploaded file and return relative path"""
    # Validate file
    await validate_file(file)
    
    # Generate unique filename
    ext = get_file_extension(file.filename)
    unique_filename = f"{uuid.uuid4()}{ext}"
    
    # Create directory structure
    upload_dir = Path(settings.UPLOAD_DIR) / subdirectory
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / unique_filename
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    # Return relative path
    return f"{subdirectory}/{unique_filename}" if subdirectory else unique_filename


async def process_image(file: UploadFile, max_size: tuple = (800, 800)) -> UploadFile:
    """Process and resize image if needed"""
    ext = get_file_extension(file.filename)
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return file
    
    # Read image
    content = await file.read()
    await file.seek(0)
    
    # Process with PIL
    image = Image.open(file.file)
    
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Resize if needed
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    
    # Save to temporary file
    import tempfile
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
    image.save(temp_file.name, 'JPEG', quality=85)
    
    # Create new UploadFile
    temp_file.seek(0)
    return UploadFile(
        filename=file.filename,
        file=temp_file,
        content_type=file.content_type
    )


def delete_file(file_path: str) -> None:
    """Delete file from storage"""
    full_path = Path(settings.UPLOAD_DIR) / file_path
    if full_path.exists():
        full_path.unlink()


def get_file_url(file_path: str) -> str:
    """Get URL for file"""
    if not file_path:
        return None
    return f"/uploads/{file_path}"

