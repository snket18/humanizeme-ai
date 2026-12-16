from typing import Optional
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from app.analyzer import compute_similarity, compute_stylometrics
from app.exporter import export_to_docx
from app.humanizer import check_ollama_status, humanize_text
from app.parser import parse_document

app = FastAPI(title="HumanizeMe API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    text: str


class HumanizeRequest(BaseModel):
    text: str
    provider: str = "gemini"     # gemini | openai | ollama | nlp-fallback
    api_key: Optional[str] = None
    model: Optional[str] = None
    intensity: str = "balanced"  # light | balanced | deep
    tone: str = "academic"       # academic | journal | thesis
    preserve_citations: bool = True


class ExportRequest(BaseModel):
    text: str
    title: str = "Humanized Research Paper"


@app.get("/")
async def root():
    return {
        "name": "HumanizeMe API",
        "status": "running",
        "docs": "/docs",
        "health": "/api/health",
    }


@app.get("/api/health")
async def health():
    ollama = await check_ollama_status()
    return {
        "status": "ok",
        "ollama": ollama,
    }


@app.post("/api/upload")
async def upload_paper(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        full_text, paragraphs, page_count = parse_document(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to parse document: {exc}")

    metrics = compute_stylometrics(full_text)
    return {
        "filename": file.filename,
        "page_count": page_count,
        "paragraph_count": len(paragraphs),
        "text": full_text,
        "metrics": metrics,
    }


@app.post("/api/analyze")
async def analyze_text(req: AnalyzeRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    return {"metrics": compute_stylometrics(req.text)}


@app.post("/api/humanize")
async def humanize_paper(req: HumanizeRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    before_metrics = compute_stylometrics(req.text)
    try:
        humanized, engine = await humanize_text(
            text=req.text,
            provider=req.provider,
            api_key=req.api_key,
            model=req.model,
            intensity=req.intensity,
            tone=req.tone,
            preserve_citations=req.preserve_citations,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Humanization error: {exc}")
    after_metrics = compute_stylometrics(humanized)
    similarity = compute_similarity(req.text, humanized)

    return {
        "humanized_text": humanized,
        "engine": engine,
        "before_metrics": before_metrics,
        "after_metrics": after_metrics,
        "similarity_score": similarity,
    }


@app.post("/api/export/docx")
async def export_docx(req: ExportRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    docx_bytes = export_to_docx(req.text, title=req.title)
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": 'attachment; filename="humanized_paper.docx"'},
    )
