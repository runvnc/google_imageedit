import os
from typing import List, Union, Optional

from lib.providers.services import service
from lib.providers.commands import command
from .core import generate_or_edit_image
from .utils import random_img_fname, ensure_static_dir, ensure_image_sequence


@service()
async def generate_image_service(
    prompt: str,
    context=None,
    width: int = 1024,
    height: int = 1024,
    api_key: Optional[str] = None
):
    """Service for generating images from text prompts.
    
    Args:
        prompt: Text description of the image to generate
        context: MindRoot context object
        width: Desired image width (note: Gemini may ignore this)
        height: Desired image height (note: Gemini may ignore this)
        api_key: Gemini API key
        
    Returns:
        dict: Result with file paths and any text responses
    """
    try:
        output_dir = ensure_static_dir()
        base_name = f"gen_{random_img_fname().replace('.png', '')}"
        
        result = await generate_or_edit_image(
            prompt=prompt,
            images=None,
            base_file_name=base_name,
            output_dir=output_dir,
            api_key=api_key
        )
        
        return result
    except Exception as e:
        print(f"Error in generate_image_service: {e}")
        return {"error": str(e), "files": [], "texts": []}


@service()
async def edit_image_service(
    prompt: str,
    images: Union[str, List[str]],
    context=None,
    api_key: Optional[str] = None
):
    """Service for editing existing images.
    
    Args:
        prompt: Text description of the edit to apply
        images: Path or list of paths to input images
        context: MindRoot context object
        api_key: Gemini API key
        
    Returns:
        dict: Result with file paths and any text responses
    """
    try:
        output_dir = ensure_static_dir()
        base_name = f"edit_{random_img_fname().replace('.png', '')}"
        
        # Ensure we have a list of image paths
        image_list = ensure_image_sequence(images)
        
        # Verify all images exist
        missing_images = []
        for img_path in image_list:
            if not os.path.exists(img_path):
                missing_images.append(img_path)
        
        if missing_images:
            return {
                "error": f"Image files not found: {', '.join(missing_images)}",
                "files": [],
                "texts": []
            }
        
        result = await generate_or_edit_image(
            prompt=prompt,
            images=image_list,
            base_file_name=base_name,
            output_dir=output_dir,
            api_key=api_key
        )
        
        return result
    except Exception as e:
        print(f"Error in edit_image_service: {e}")
        return {"error": str(e), "files": [], "texts": []}


@command()
async def image(
    prompt: str,
    context=None,
    width: int = 1024,
    height: int = 1024
):
    """Generate an image from a text prompt.
    
    Args:
        prompt: Text description of the image to generate
        context: MindRoot context object
        width: Desired image width (note: Gemini may ignore this)
        height: Desired image height (note: Gemini may ignore this)
    
    Returns:
        str: Description of the generated result
    
    Example:
    [
      { "image": {"prompt": "A cute tabby cat in the forest"} },
      { "image": {"prompt": "A happy golden retriever in the park", "width": 1024, "height": 1024} }
    ]
    
    Example:
    [
      { "image": {"prompt": "A christmas gift wrapped in a red bow."} }
    ]
    """
    if not prompt or not prompt.strip():
        return "Error: Prompt cannot be empty"
    
    print(f"Generating image for prompt: {prompt}")
    
    result = await generate_image_service(
        prompt=prompt,
        context=context,
        width=width,
        height=height
    )
    
    if "error" in result:
        return f"Error generating image: {result['error']}"
    
    if result.get("files"):
        # Insert the first generated image into the chat
        image_url = result["files"][0]
        await context.insert_image(image_url)
        
        # Also return markdown for compatibility
        obj = {"markdown": f"![Generated Image]({image_url})"}
        await context.run_command('json_encoded_md', obj)
        
        return f"Image generated and displayed: {image_url}"
    else:
        return "No image was generated. The model may have returned text only."


@command()
async def edit_image(
    prompt: str,
    images: Union[str, List[str]],
    context=None
):
    """Edit one or more existing images using a text prompt.
    
    Args:
        prompt: Text description of the edit to apply
        images: Path or list of paths to input images
        context: MindRoot context object
    
    Returns:
        str: Description of the edited result
    
    Example:
    [
      { "edit_image": {"prompt": "Add a red hat to the person", "images": ["/path/to/person.png"]} },
      { "edit_image": {"prompt": "Combine these two images", "images": ["img1.png", "img2.png"]} }
    ]
    """
    if not prompt or not prompt.strip():
        return "Error: Prompt cannot be empty"
    
    if not images:
        return "Error: At least one image must be provided"
    
    print(f"Editing images with prompt: {prompt}")
    
    result = await edit_image_service(
        prompt=prompt,
        images=images,
        context=context
    )
    
    if "error" in result:
        return f"Error editing image: {result['error']}"
    
    if result.get("files"):
        # Insert the first edited image into the chat
        image_url = result["files"][0]
        await context.insert_image(image_url)
        
        # Also return markdown for compatibility
        obj = {"markdown": f"![Edited Image]({image_url})"}
        await context.run_command('json_encoded_md', obj)
        
        return f"Image edited and displayed: {image_url}"
    else:
        return "No image was edited. The model may have returned text only."


if __name__ == "__main__":
    import asyncio
    
    async def test():
        print("Testing google_imageedit plugin...")
        
        # Test image generation
        result = await generate_image_service("A beautiful mountain landscape at sunset")
        print("Generation result:", result)
        
        # Test image editing (if we have a test image)
        # result = await edit_image_service("Add a rainbow", "/path/to/test/image.png")
        # print("Edit result:", result)
    
    asyncio.run(test())
