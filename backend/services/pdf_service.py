import io
import pdfplumber
from typing import Tuple, List

def process_pdf(file_content: bytes, filename: str) -> Tuple[bool, str, str]:
    try:
        text = ""
        with pdfplumber.open(io.BytesIO(file_content)) as pdf:
            if not pdf.pages:
                return False, "PDF is empty", ""
                
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
                    
        if not text.strip():
            return False, "No extractable text found in PDF", ""
            
        return True, "Success", text
        
    except Exception as e:
        return False, f"Failed to parse PDF: {str(e)}", ""
