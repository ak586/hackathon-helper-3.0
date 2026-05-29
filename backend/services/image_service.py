import io
from PIL import Image
import pytesseract
from typing import Tuple

def process_image(file_content: bytes, filename: str) -> Tuple[bool, str, str]:
    try:
        image = Image.open(io.BytesIO(file_content))
        text = pytesseract.image_to_string(image)
        
        if not text.strip():
            return False, "No text found in image", ""
            
        return True, "Success", text
    except Exception as e:
        return False, f"Failed to process image: {str(e)}", ""
