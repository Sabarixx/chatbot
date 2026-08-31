"""
excel_loader.py — PART 2 (School Intelligence)

Handles structured data: Excel files, CSVs, and school-specific PDFs.

The challenge with structured data:
- "How many students scored above 480?" needs NUMBER REASONING, not just text search
- We handle this by converting rows to descriptive sentences, THEN embedding them
- We also keep the raw pandas DataFrame for direct computation (counts, averages)

Strategy:
1. For marks/numeric data → convert each row to a sentence + keep DataFrame
2. For text data (fees, rules, staff) → treat like a PDF
"""

import sys
import json
from pathlib import Path
from typing import List, Dict, Optional

import pandas as pd

sys.path.append(str(Path(__file__).parent.parent))
from config import SCHOOL_DATA_DIR


# ─── Excel / CSV Loaders ─────────────────────────────────────────────────────

def load_student_marks(file_path: str) -> tuple[List[Dict], pd.DataFrame]:
    """
    Loads a student marks Excel/CSV file.

    Returns:
        - chunks: List of text chunks for embedding
        - df: Raw DataFrame for direct computation (counts, averages etc.)

    Expected columns (flexible):
        Name, Roll Number, Class, Section, Subject scores..., Total, Percentage
    """
    file_path = Path(file_path)
    print(f"\n📊 Loading student marks: {file_path.name}")

    # Load based on extension
    if file_path.suffix.lower() == ".csv":
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    print(f"  → {len(df)} students, {len(df.columns)} columns")
    print(f"  → Columns: {list(df.columns)}")

    # Convert each student row to a human-readable sentence
    chunks = []
    for _, row in df.iterrows():
        # Build a natural language description of the student's record
        sentence = _student_row_to_text(row, file_path.name)
        chunks.append({
            "text": sentence,
            "metadata": {
                "source": file_path.name,
                "type": "school",
                "data_category": "student_marks",
                "subject": "Marks Data"
            }
        })

    # Also add summary statistics as a chunk
    summary = _compute_marks_summary(df, file_path.name)
    chunks.append({
        "text": summary,
        "metadata": {
            "source": file_path.name,
            "type": "school",
            "data_category": "marks_summary",
            "subject": "Summary Statistics"
        }
    })

    print(f"  → Created {len(chunks)} chunks (including summary)")
    return chunks, df


def _student_row_to_text(row: pd.Series, source: str) -> str:
    """
    Converts a DataFrame row to a descriptive sentence.

    Example:
    Row: {Name: "Arjun", Total: 487, Tamil: 95, English: 88, ...}
    Output: "Student Arjun (Roll No: 12, Class: 10-A) scored Total: 487 marks.
             Subjects: Tamil=95, English=88, Maths=92, Science=96, Social=96."
    """
    parts = []

    # Name and identity
    name = row.get("Name", row.get("Student Name", "Unknown"))
    roll = row.get("Roll No", row.get("Roll Number", row.get("Roll", "")))
    cls = row.get("Class", "")
    section = row.get("Section", "")

    identity = f"Student {name}"
    if roll:
        identity += f" (Roll No: {roll}"
    if cls:
        identity += f", Class: {cls}"
    if section:
        identity += f"-{section}"
    if roll or cls:
        identity += ")"

    parts.append(identity)

    # Total and percentage
    total = row.get("Total", row.get("Total Marks", row.get("Total Score", None)))
    percentage = row.get("Percentage", row.get("Percent", None))
    grade = row.get("Grade", row.get("Result", None))

    if total is not None:
        score_text = f"scored {total} total marks"
        if percentage is not None:
            score_text += f" ({percentage}%)"
        if grade is not None:
            score_text += f" with Grade {grade}"
        parts.append(score_text)

    # Subject-wise scores (any column not in the "identity" list)
    skip_cols = {"Name", "Student Name", "Roll No", "Roll Number", "Roll",
                 "Class", "Section", "Total", "Total Marks", "Total Score",
                 "Percentage", "Percent", "Grade", "Result"}
    subject_scores = []
    for col, val in row.items():
        if col not in skip_cols and pd.notna(val) and isinstance(val, (int, float)):
            subject_scores.append(f"{col}={val}")

    if subject_scores:
        parts.append("Subjects: " + ", ".join(subject_scores))

    return ". ".join(parts) + "."


def _compute_marks_summary(df: pd.DataFrame, source: str) -> str:
    """
    Creates a text summary of key statistics for the whole class.
    This gets embedded so questions like "average marks" can be answered.
    """
    lines = [f"Summary of student marks from {source}:"]
    lines.append(f"Total students: {len(df)}")

    # Total column detection
    total_col = None
    for col in ["Total", "Total Marks", "Total Score"]:
        if col in df.columns:
            total_col = col
            break

    if total_col:
        col_data = pd.to_numeric(df[total_col], errors="coerce").dropna()
        lines.append(f"Average total marks: {col_data.mean():.1f}")
        lines.append(f"Highest total marks: {col_data.max()}")
        lines.append(f"Lowest total marks: {col_data.min()}")

        # Count students above common thresholds
        for threshold in [400, 420, 450, 480, 490]:
            count = (col_data >= threshold).sum()
            lines.append(f"Students scoring {threshold} or above: {count}")

    return " ".join(lines)


def load_csv_data(file_path: str, data_category: str = "general") -> List[Dict]:
    """
    Loads any CSV file and converts rows to text chunks.
    Works for fee structures, staff lists, etc.
    """
    file_path = Path(file_path)
    print(f"\n📋 Loading CSV: {file_path.name}")

    df = pd.read_csv(file_path)
    chunks = []

    for _, row in df.iterrows():
        # Convert row to "key: value, key: value..." format
        text = ", ".join(
            f"{col}: {val}"
            for col, val in row.items()
            if pd.notna(val)
        )
        chunks.append({
            "text": text,
            "metadata": {
                "source": file_path.name,
                "type": "school",
                "data_category": data_category,
                "subject": "School Data"
            }
        })

    print(f"  → Created {len(chunks)} chunks")
    return chunks


def load_school_pdf(pdf_path: str, data_category: str = "general") -> List[Dict]:
    """
    Loads school-specific PDFs (rulebooks, prospectus, annual reports).
    Uses pdf_loader (pdfplumber) internally but tags chunks with school metadata.
    """
    from ingestion.pdf_loader import load_pdf_as_chunks
    chunks = load_pdf_as_chunks(pdf_path, subject="School", book_name=Path(pdf_path).stem)

    # Override the type tag to "school" so the router knows which DB to search
    for chunk in chunks:
        chunk["metadata"]["type"] = "school"
        chunk["metadata"]["data_category"] = data_category

    return chunks


def load_all_school_data(school_data_dir: str) -> tuple[List[Dict], Dict[str, pd.DataFrame]]:
    """
    Loads ALL files from the school_data directory.
    Automatically detects file type and applies appropriate loader.

    Returns:
        - all_chunks: All text chunks for embedding
        - dataframes: Dict of filename -> DataFrame (for numeric queries)
    """
    school_data_dir = Path(school_data_dir)
    all_chunks = []
    dataframes = {}

    files = list(school_data_dir.iterdir())
    if not files:
        print(f"⚠️  No files found in {school_data_dir}")
        return [], {}

    print(f"\n🏫 Found {len(files)} file(s) in school data directory")

    for f in files:
        try:
            if f.suffix.lower() in [".xlsx", ".xls"]:
                chunks, df = load_student_marks(str(f))
                all_chunks.extend(chunks)
                dataframes[f.name] = df

            elif f.suffix.lower() == ".csv":
                # Detect category from filename
                cat = "marks" if "mark" in f.name.lower() else "general"
                if "fee" in f.name.lower():
                    cat = "fees"
                elif "staff" in f.name.lower():
                    cat = "staff"
                chunks = load_csv_data(str(f), data_category=cat)
                all_chunks.extend(chunks)

            elif f.suffix.lower() == ".pdf":
                cat = "general"
                if "fee" in f.name.lower():
                    cat = "fees"
                elif "sport" in f.name.lower():
                    cat = "sports"
                chunks = load_school_pdf(str(f), data_category=cat)
                all_chunks.extend(chunks)

        except Exception as e:
            print(f"  ❌ Error loading {f.name}: {e}")

    print(f"\n✅ Total school data chunks: {len(all_chunks)}")
    return all_chunks, dataframes
