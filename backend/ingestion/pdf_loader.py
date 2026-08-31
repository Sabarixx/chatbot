import pdfplumber
import os

def load_all_textbooks(folder):
    all_chunks = []
    if not os.path.exists(folder):
        print(f"Folder not found: {folder}")
        return all_chunks
    for f in os.listdir(folder):
        if f.endswith(".pdf"):
            filepath = os.path.join(folder, f)
            filename = os.path.basename(filepath)
            try:
                with pdfplumber.open(filepath) as pdf:
                    for i, page in enumerate(pdf.pages):
                        text = page.extract_text()
                        if text and text.strip():
                            all_chunks.append({
                                "text": text.strip(),
                                "metadata": {
                                    "source": filename,
                                    "page": i + 1
                                }
                            })
                print(f"  Loaded {filename}: {len(all_chunks)} chunks so far")
            except Exception as e:
                import traceback
                print(f"  ERROR in {filename}:")
                traceback.print_exc()
    return all_chunks


def load_pdf_as_chunks(filepath, subject=None, book_name=None):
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
