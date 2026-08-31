with open("ingestion/pdf_loader.py", "a", encoding="utf-8") as f:
    f.write("""

def load_pdf_as_chunks(filepath):
    import pdfplumber, os
    chunks = []
    filename = os.path.basename(filepath)
    try:
        with pdfplumber.open(filepath) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text and text.strip():
                    chunks.append({
                        "text": text.strip(),
                        "metadata": {"source": filename, "page": i + 1}
                    })
    except Exception as e:
        import traceback
        traceback.print_exc()
    return chunks
""")
print("Done! load_pdf_as_chunks added.")
