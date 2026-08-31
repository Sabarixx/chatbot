"""
upload.py — File upload endpoints

POST /api/upload/pdf    → Upload a PDF (academic textbook or school document)
POST /api/upload/excel  → Upload an Excel or CSV file

After upload, the file is automatically processed and embedded into ChromaDB.
No need to restart the server!
"""

import sys
import shutil
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional

from config import TEXTBOOKS_DIR, SCHOOL_DATA_DIR
from ingestion.pdf_loader import load_pdf_as_chunks
from ingestion.excel_loader import load_student_marks, load_csv_data, load_school_pdf
from ingestion.embedder import embed_academic_chunks, embed_school_chunks

router = APIRouter()


@router.post("/upload/pdf")
async def upload_pdf(
    file: UploadFile = File(...),
    data_type: str = Form("academic"),  # "academic" or "school"
    subject: Optional[str] = Form(None),
    book_name: Optional[str] = Form(None)
):
    """
    Upload a PDF file. Automatically embeds it into the right ChromaDB collection.

    data_type:
      "academic" → goes into textbooks collection (for student Q&A)
      "school"   → goes into school collection (for admin/info queries)
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted here.")

    # Save the uploaded file
    if data_type == "academic":
        save_dir = TEXTBOOKS_DIR
    else:
        save_dir = SCHOOL_DATA_DIR

    save_path = save_dir / file.filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Process and embed
    try:
        if data_type == "academic":
            chunks = load_pdf_as_chunks(str(save_path), subject=subject, book_name=book_name)
            embed_academic_chunks(chunks)
        else:
            chunks = load_school_pdf(str(save_path))
            embed_school_chunks(chunks)

        return {
            "success": True,
            "filename": file.filename,
            "chunks_created": len(chunks),
            "collection": "academic" if data_type == "academic" else "school",
            "message": f"Successfully processed and embedded {len(chunks)} chunks from {file.filename}"
        }

    except Exception as e:
        # Clean up the saved file if processing fails
        save_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@router.post("/upload/excel")
async def upload_excel(
    file: UploadFile = File(...),
    data_category: str = Form("marks")  # "marks", "fees", "staff", "general"
):
    """
    Upload an Excel (.xlsx) or CSV file.
    Automatically embeds into the school intelligence collection.
    """
    allowed_extensions = [".xlsx", ".xls", ".csv"]
    file_ext = Path(file.filename).suffix.lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Only Excel/CSV files are accepted. Got: {file_ext}"
        )

    save_path = SCHOOL_DATA_DIR / file.filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        if data_category == "marks" and file_ext in [".xlsx", ".xls"]:
            chunks, df = load_student_marks(str(save_path))
        else:
            chunks = load_csv_data(str(save_path), data_category=data_category)

        embed_school_chunks(chunks)

        return {
            "success": True,
            "filename": file.filename,
            "chunks_created": len(chunks),
            "collection": "school",
            "message": f"Successfully processed {file.filename} ({len(chunks)} chunks embedded)"
        }

    except Exception as e:
        save_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
