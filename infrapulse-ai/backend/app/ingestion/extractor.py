"""Document text extraction for PDF, DOCX, and XLSX files."""
import io
import re
from pathlib import Path
from typing import Tuple, Optional


def extract_pdf(file_path: str) -> Tuple[str, int]:
    """Extract text from PDF, returning (text_with_page_markers, page_count)."""
    import fitz  # PyMuPDF

    doc = fitz.open(file_path)
    pages = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")
        if text.strip():
            pages.append(f"[PAGE {page_num + 1}]\n{text.strip()}")
    page_count = len(doc)
    doc.close()
    return "\n\n".join(pages), page_count


def extract_docx(file_path: str) -> Tuple[str, int]:
    """Extract text from DOCX, returning (text_with_paragraph_markers, para_count)."""
    from docx import Document

    doc = Document(file_path)
    paragraphs = []
    for idx, para in enumerate(doc.paragraphs):
        if para.text.strip():
            paragraphs.append(f"[PARA {idx}] {para.text.strip()}")
    # Also extract tables
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                paragraphs.append(f"[TABLE] {row_text}")
    return "\n".join(paragraphs), len(paragraphs)


def extract_xlsx(file_path: str) -> Tuple[str, int]:
    """Extract text from XLSX, returning (text, row_count)."""
    from openpyxl import load_workbook

    wb = load_workbook(file_path, read_only=True, data_only=True)
    rows_text = []
    total_rows = 0
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows_text.append(f"[SHEET: {sheet_name}]")
        for row in ws.iter_rows(values_only=True):
            if any(cell is not None for cell in row):
                row_str = " | ".join(str(c) if c is not None else "" for c in row)
                rows_text.append(row_str)
                total_rows += 1
    wb.close()
    return "\n".join(rows_text), total_rows


def clean_text(text: str) -> str:
    """Remove excessive whitespace and normalize line breaks."""
    # Collapse multiple blank lines to max 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove null bytes and other control chars (except \n \t)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    return text.strip()


def extract_text(file_path: str, file_type: str) -> Tuple[str, int]:
    """Dispatch extraction based on file type, returning (cleaned_text, page/para count)."""
    file_type = file_type.lower()
    if file_type == "pdf":
        text, count = extract_pdf(file_path)
    elif file_type == "docx":
        text, count = extract_docx(file_path)
    elif file_type == "xlsx":
        text, count = extract_xlsx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")
    return clean_text(text), count


def guess_reporting_week(text: str) -> Optional[str]:
    """Attempt to identify ISO reporting week from document text."""
    # Look for patterns like "Week of November 20, 2026" or "Reporting Period: 2026-W47"
    patterns = [
        r"(\d{4})-W(\d{1,2})",  # explicit ISO week
        r"[Ww]eek\s+(\d{1,2})[,\s]+(\d{4})",
        r"[Rr]eporting\s+[Pp]eriod[:\s]+(\w+ \d{1,2}[,\s]+\d{4})",
        r"[Dd]ate[:\s]+(\w+ \d{1,2}[,\s]+\d{4})",
        r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})",
        r"(\d{4})[/-](\d{1,2})[/-](\d{1,2})",
    ]
    import datetime

    for pattern in patterns:
        match = re.search(pattern, text[:3000])  # check the first 3000 chars
        if match:
            try:
                if "W" in pattern:
                    year, week = int(match.group(1)), int(match.group(2))
                    return f"{year}-W{week:02d}"
                # Try to parse a date
                g = match.groups()
                if len(g) == 3:
                    year = int(g[2]) if len(g[2]) == 4 else int(g[0])
                    if year > 2000:
                        dt = datetime.date(year, 1, 1)
                        iso = dt.isocalendar()
                        return f"{iso[0]}-W{iso[1]:02d}"
            except Exception:
                continue
    return None
