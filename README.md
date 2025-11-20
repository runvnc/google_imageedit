# Google ImageEdit Plugin

A MindRoot plugin for image generation and editing using Google's Gemini 2.5 Flash Image model.

## Features

- **Text-to-Image Generation**: Generate images from text descriptions
- **Image Editing**: Edit existing images with text prompts
- **Multiple Image Support**: Combine or edit multiple images at once
- **Chat Integration**: Automatically displays generated/edited images in chat

## Installation

1. Install the plugin in development mode:
   ```bash
   cd /xfiles/update_plugins/google_imageedit
   pip install -e .
   ```

2. Set up your Gemini API key:
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```

3. Enable the plugin commands for your agent in the MindRoot admin interface.

## Usage

### Generate Images

Use the `image` command to generate images from text prompts:

```json
{
  "image": {
    "prompt": "A cute tabby cat sitting in a sunny garden"
  }
}
```

With optional dimensions:

```json
{
  "image": {
    "prompt": "A majestic mountain landscape at sunset",
    "width": 1024,
    "height": 768
  }
}
```

### Edit Images

Use the `edit_image` command to edit existing images:

```json
{
  "edit_image": {
    "prompt": "Add a red Santa hat to the person",
    "images": ["/path/to/image.png"]
  }
}
```

Edit multiple images:

```json
{
  "edit_image": {
    "prompt": "Combine these two images seamlessly",
    "images": ["image1.png", "image2.png"]
  }
}
```

## File Handling

- Generated images are saved to `/static/imgs/` directory
- Images are automatically inserted into the chat interface
- Unique filenames are generated for each image
- Both absolute paths and relative URLs are returned

## API Requirements

- Requires a Google Gemini API key
- Uses the `gemini-2.5-flash-image` model
- Supports both image generation and editing

## Error Handling

- Validates API key presence
- Checks for missing image files
- Provides meaningful error messages
- Graceful fallback for API failures

## Dependencies

- `google-genai`: Google's GenAI client library
- `Pillow`: Image processing
- `nanoid`: Unique filename generation
- `mimetypes`: MIME type detection

## Development

The plugin follows MindRoot's plugin architecture:

- `mod.py`: Command and service definitions
- `core.py`: Core image generation/editing logic
- `utils.py`: Helper functions
- `plugin_info.json`: Plugin metadata
- `pyproject.toml`: Package configuration

## Testing

Run the test suite:

```bash
python -m src.google_imageedit.mod
```

## License

This plugin is part of the MindRoot ecosystem.