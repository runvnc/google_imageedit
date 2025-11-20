from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="google_imageedit",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    package_data={
        "google_imageedit": [
            "*.py",
        ],
    },
    install_requires=[
        "google-genai",
        "Pillow",
        "nanoid",
    ],
    python_requires=">=3.8",
    author="MindRoot",
    description="Image generation and editing using Google's Gemini 2.5 Flash Image model",
    long_description=long_description,
    long_description_content_type="text/markdown",
)