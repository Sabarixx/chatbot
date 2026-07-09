import os
import pdfplumber
from typing import List, Dict

def load_pdf_as_chunks(filepath: str) -> List[Dict]:
    """
    Reads a PDF file page by page and returns text chunks with metadata.
    """
    chunks = []
    filename = os.path.basename(filepath)
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return chunks

    try:
        with pdfplumber.open(filepath) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text and text.strip():
                    chunks.append({
                        "text": text.strip(),
                        "metadata": {
                            "source": filename,
                            "page": i + 1
                        }
                    })
    except Exception as e:
        print(f"Error reading PDF {filename}: {e}")
        
    return chunks
