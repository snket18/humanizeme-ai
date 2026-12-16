const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface StylometricMetrics {
  word_count: number;
  sentence_count: number;
  avg_sentence_length: number;
  burstiness: number;
  lexical_diversity: number;
  cliche_count: number;
  detected_cliches: string[];
  ai_score: number;
}

export interface HealthResponse {
  status: string;
  ollama: {
    available: boolean;
    base_url: string;
    models: string[];
  };
}

export interface UploadResponse {
  filename: string;
  page_count: number;
  paragraph_count: number;
  text: string;
  metrics: StylometricMetrics;
}

export interface HumanizeResponse {
  humanized_text: string;
  engine: string;
  before_metrics: StylometricMetrics;
  after_metrics: StylometricMetrics;
  similarity_score: number;
}

export async function checkHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/api/health`, { cache: "no-store" });
  if (!res.ok) throw new Error("Backend API is unreachable");
  return res.json();
}

export async function uploadPaper(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/api/upload`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export type ProviderType =
  | "auto"
  | "gemini"
  | "groq"
  | "openrouter"
  | "openai"
  | "ollama"
  | "nlp-fallback";

export async function humanizePaper(payload: {
  text: string;
  provider: ProviderType;
  api_key?: string;
  model?: string;
  intensity: "light" | "balanced" | "deep";
  tone: "academic" | "journal" | "thesis";
  preserve_citations: boolean;
}): Promise<HumanizeResponse> {
  const res = await fetch(`${API_BASE}/api/humanize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Humanization failed" }));
    throw new Error(err.detail || "Humanization failed");
  }
  return res.json();
}

export async function exportDocx(text: string, title: string): Promise<Blob> {
  const res = await fetch(`${API_BASE}/api/export/docx`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, title }),
  });
  if (!res.ok) throw new Error("Failed to export DOCX");
  return res.blob();
}
