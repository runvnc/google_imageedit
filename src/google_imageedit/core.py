import os
import mimetypes
from typing import List, Optional, Union
from io import BytesIO

from google import genai
from google.genai import types
from PIL import Image

from .utils import random_img_fname, get_mime_type, ensure_static_dir, get_relative_url


def save_binary_file(file_name: str, data: bytes) -> str:
    """Persist binary data to disk.
    
    Args:
        file_name: Path where to save the file
        data: Binary data to save
        
    Returns:
        str: Path to saved file
    """
    with open(file_name, "wb") as file_handle:
        file_handle.write(data)
    return file_name


def _ensure_sequence(images: Optional[Union[str, List[str]]]) -> List[str]:
    """Convert single path or list to list of paths.
    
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


def _image_to_part(image_path: str) -> types.Part:
    """Convert image file to Part for API.
    
    Args:
        image_path: Path to image file
        
    Returns:
        types.Part: Image part for API call
        
    Raises:
        FileNotFoundError: If image file doesn't exist
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")

    with open(image_path, "rb") as image_file:
        raw_data = image_file.read()

    mime_type = get_mime_type(image_path)

    return types.Part.from_bytes(
        mime_type=mime_type,
        data=raw_data,
    )


def _build_parts(prompt: str, images: Optional[Union[str, List[str]]]) -> List[types.Part]:
    """Build content parts for API call.
    
    Args:
        prompt: Text prompt for generation/editing
        images: Optional image paths
        
    Returns:
        List[types.Part]: List of parts for API call
        
    Raises:
        ValueError: If prompt is empty
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt must be a non-empty string.")

    parts: List[types.Part] = []
    for image_path in _ensure_sequence(images):
        parts.append(_image_to_part(image_path))

    parts.append(types.Part.from_text(text=prompt))
    return parts


async def generate_or_edit_image(
    prompt: str,
    images: Optional[Union[str, List[str]]] = None,
    *,
    base_file_name: str = "imageedit_output",
    output_dir: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict:
    """Generate or edit images using the Gemini Image model.

    Args:
        prompt: The instruction for the model
        images: Optional sequence of image paths to condition the edit
        base_file_name: Prefix for any generated image files
        output_dir: Directory where generated images will be written
        api_key: Gemini API key (uses environment variable if not provided)

    Returns:
        dict: Contains saved file paths and any text responses
    """
    if output_dir is None:
        output_dir = ensure_static_dir()

    if api_key is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)

    contents = [
        types.Content(
            role="user",
            parts=_build_parts(prompt, images),
        )
    ]

    generate_content_config = types.GenerateContentConfig(
        #temperature=1.0,
        response_modalities=["IMAGE", "TEXT"]
        #system_instruction=[
        #    types.Part.from_text(text="You are an advanced image generation and editing AI model." )
        #]
    )

    os.makedirs(output_dir, exist_ok=True)

    saved_files: List[str] = []
    collected_text: List[str] = []
    file_index = 0

    # Run the streaming API call in a thread to avoid blocking
    import asyncio
    
    def _run_generate():
        return list(client.models.generate_content_stream(
            model="gemini-3-pro-image-preview",
            contents=contents,
            config=generate_content_config,
        ))
    
    chunks = await asyncio.to_thread(_run_generate)

    for chunk in chunks:
        if not chunk.candidates:
            continue

        first_candidate = chunk.candidates[0]
        if not first_candidate.content or not first_candidate.content.parts:
            if chunk.text:
                collected_text.append(chunk.text)
            continue

        for part in first_candidate.content.parts:
            inline_data = getattr(part, "inline_data", None)
            if inline_data and inline_data.data:
                extension = mimetypes.guess_extension(inline_data.mime_type) or ".png"
                file_name = f"{base_file_name}_{file_index}{extension}"
                file_index += 1
                file_path = os.path.join(output_dir, file_name)
                save_binary_file(file_path, inline_data.data)
                saved_files.append(file_path)
            elif getattr(part, "text", None):
                collected_text.append(part.text)

    # Convert to relative URLs for web access
    web_files = []
    for file_path in saved_files:
        web_files.append(get_relative_url(file_path))

    return {"files": web_files, "texts": collected_text, "absolute_files": saved_files}
