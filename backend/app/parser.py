import io
import re
from typing import List, Tuple
from pypdf import PdfReader
from docx import Document


def clean_extracted_text(text: str) -> str:
    """Normalize whitespace while preserving paragraph breaks."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Fix hyphenated line breaks common in PDFs
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    # Collapse excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_paragraphs(text: str) -> List[str]:
    """Split text into meaningful paragraphs."""
    raw = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    paragraphs: List[str] = []
    for p in raw:
        # Join single newlines within a paragraph into spaces
        joined = re.sub(r"\s*\n\s*", " ", p)
        joined = re.sub(r"\s{2,}", " ", joined).strip()
        if joined:
            paragraphs.append(joined)
    return paragraphs


def parse_pdf(file_bytes: bytes) -> Tuple[str, List[str], int]:
    """Extract text, paragraphs, and page count from a PDF file."""
    reader = PdfReader(io.BytesIO(file_bytes))
    pages_text: List[str] = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        if extracted.strip():
            pages_text.append(extracted)
    full_text = clean_extracted_text("\n\n".join(pages_text))
    paragraphs = split_paragraphs(full_text)
    return full_text, paragraphs, len(reader.pages)


def parse_docx(file_bytes: bytes) -> Tuple[str, List[str], int]:
    """Extract text and paragraphs from a DOCX file."""
    doc = Document(io.BytesIO(file_bytes))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
    full_text = "\n\n".join(paragraphs)
    # Estimate page count (~350 words per page)
    word_count = len(full_text.split())
    est_pages = max(1, round(word_count / 350))
    return full_text, paragraphs, est_pages


def parse_document(filename: str, file_bytes: bytes) -> Tuple[str, List[str], int]:
    """Dispatch document parsing based on file extension."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return parse_pdf(file_bytes)
    elif lower.endswith(".docx"):
        return parse_docx(file_bytes)
    elif lower.endswith(".txt"):
        text = clean_extracted_text(file_bytes.decode("utf-8", errors="ignore"))
        paragraphs = split_paragraphs(text)
        est_pages = max(1, round(len(text.split()) / 350))
        return text, paragraphs, est_pages
    else:
        raise ValueError("Unsupported file format. Please upload a .pdf, .docx, or .txt file.")
