import os
import mimetypes
from nanoid import generate
from typing import Union, List


def random_img_fname() -> str:
    """Generate a random filename for saving images.
    
    Returns:
        str: Random filename with .png extension
    """
    return generate() + ".png"


def ensure_image_sequence(images: Union[str, List[str], None]) -> List[str]:
    """Convert single image path or list to a list of paths.
    
    Args:
        images: Single path, list of paths, or None
        
    Returns:
        List[str]: List of image paths
    """
    if images is None:
        return []
    if isinstance(images, str):
        return [images]
    return list(images)


def get_mime_type(file_path: str) -> str:
    """Get MIME type for a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        str: MIME type or default
    """
    mime_type, _ = mimetypes.guess_type(file_path)
    return mime_type or "application/octet-stream"


def ensure_static_dir() -> str:
    """Ensure static images directory exists.
    
    Returns:
        str: Path to static images directory
    """
    cwd = os.getcwd()
    static_dir = os.path.join(cwd, "static", "imgs")
    os.makedirs(static_dir, exist_ok=True)
    return static_dir


def get_relative_url(file_path: str) -> str:
    """Convert absolute file path to relative URL.
    
    Args:
        file_path: Absolute file path
        
    Returns:
        str: Relative URL starting with /static/
    """
    if "/static/" in file_path:
        return file_path[file_path.rindex("/static/"):]
    return file_path