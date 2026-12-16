# HumanizeMe — Academic Research Paper Humanizer

HumanizeMe is a full-stack web application built with **Next.js (App Router) + Tailwind CSS** and a **Python FastAPI** backend. Upload `.pdf` or `.docx` research papers (or paste text directly) to rewrite robotic or AI-styled passages into natural academic prose while preserving citations, equations, and scholarly meaning.

## Features
- **PDF & DOCX Upload**: Extracts structured paragraphs from `.pdf`, `.docx`, and `.txt` research papers.
- **Local LLM (Ollama) + Python NLP**: Connects directly to your local [Ollama](https://ollama.com) instance (no API key required) with an automatic Python NLP fallback when Ollama is offline.
- **Stylometric & Originality Metrics**: Measures estimated AI-likeness score, sentence burstiness, lexical diversity, AI-cliché count, and n-gram overlap (similarity %) before and after rewriting, with a `< 10%` target indicator.
- **Citation Preservation**: Automatically protects inline citations such as `[1]`, `(Smith et al., 2023)`, `Fig. 2`, and `Eq. (1)`.
- **Export**: Download the humanized paper as a formatted `.docx` or `.txt` file, or copy it to the clipboard.

## Getting Started

### 1. Start the Python FastAPI Backend
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

### 2. (Optional) Start Ollama for Local LLM Rewriting
If you have Ollama installed, pull a model (e.g. `llama3.2` or `mistral`) and ensure Ollama is running on `http://localhost:11434`:
```bash
ollama pull llama3.2
ollama serve
```
HumanizeMe will automatically detect your installed Ollama models. If Ollama is not running, it falls back to the built-in Python NLP humanizer.

### 3. Start the Next.js Frontend
```bash
cd frontend
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.
