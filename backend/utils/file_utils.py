from pathlib import Path
from typing import List
import os


def get_file_size(file_path: str) -> int:
    """Get file size in bytes"""
    return os.path.getsize(file_path)


def format_file_size(size_bytes: int) -> str:
    """Format file size for display"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def ensure_directory(dir_path: str) -> Path:
    """Ensure directory exists, create if not"""
    path = Path(dir_path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_file_extension(filename: str) -> str:
    """Get lowercase file extension"""
    return Path(filename).suffix.lower()


def is_safe_filename(filename: str) -> bool:
    """Check if filename is safe (no path traversal)"""
    return (
        "/" not in filename
        and "\\" not in filename
        and not filename.startswith(".")
        and filename != ".."
    )


def clean_filename(filename: str) -> str:
    """Clean filename for safe storage"""
    # Remove path characters
    cleaned = filename.replace("/", "_").replace("\\", "_")
    # Remove leading dots
    cleaned = cleaned.lstrip(".")
    return cleaned or "unnamed_file"


def get_temp_path(prefix: str = "temp_") -> str:
    """Get a temporary file path"""
    import tempfile
    temp_dir = tempfile.gettempdir()
    return os.path.join(temp_dir, f"{prefix}{os.urandom(8).hex()}")
