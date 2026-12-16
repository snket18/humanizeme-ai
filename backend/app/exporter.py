import io
from docx import Document
from docx.shared import Pt


def export_to_docx(text: str, title: str = "Humanized Research Paper") -> bytes:
    """Create a cleanly formatted DOCX file from humanized text."""
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    if title:
        doc.add_heading(title, level=1)

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    for para in paragraphs:
        p = doc.add_paragraph(para)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.5

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.read()
