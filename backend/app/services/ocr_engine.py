from PIL import Image
import pytesseract
from pathlib import Path

def extract_text_from_image(path: Path) -> str:
    img = Image.open(path)
    # convert to RGB for tesseract compatibility
    if img.mode != "RGB":
        img = img.convert("RGB")
    # basic preprocessing could be added here
    text = pytesseract.image_to_string(img)
    return text
