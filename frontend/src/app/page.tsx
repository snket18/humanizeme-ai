"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  checkHealth,
  exportDocx,
  humanizePaper,
  uploadPaper,
  type HealthResponse,
  type ProviderType,
  type StylometricMetrics,
} from "@/lib/api";
import MetricsCard from "@/components/MetricsCard";

const SAMPLE_PAPER = `In today's rapidly evolving academic landscape, artificial intelligence plays a vital role in facilitating automated data analysis across multifaceted domains (Smith et al., 2023). Furthermore, it is worth noting that large language models utilize intricate neural architectures to delve into complex textual patterns [1].

Moreover, recent empirical findings underscore the paramount importance of meticulous evaluation methodologies when leveraging deep learning frameworks in clinical research [2, 3]. Consequently, this comprehensive overview aims to shed light on seamless optimization techniques that foster robust generalization, as illustrated in Fig. 1.`;

export default function Home() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [backendError, setBackendError] = useState<string | null>(null);

  const [filename, setFilename] = useState<string>("");
  const [originalText, setOriginalText] = useState<string>("");
  const [humanizedText, setHumanizedText] = useState<string>("");

  const [provider, setProvider] = useState<ProviderType>("auto");
  const [apiKey, setApiKey] = useState<string>("");
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [intensity, setIntensity] = useState<"light" | "balanced" | "deep">("balanced");
  const [tone, setTone] = useState<"academic" | "journal" | "thesis">("academic");
  const [preserveCitations, setPreserveCitations] = useState<boolean>(true);

  const [beforeMetrics, setBeforeMetrics] = useState<StylometricMetrics | null>(null);
  const [afterMetrics, setAfterMetrics] = useState<StylometricMetrics | null>(null);
  const [similarityScore, setSimilarityScore] = useState<number | null>(null);
  const [engineUsed, setEngineUsed] = useState<string | null>(null);

  const [isUploading, setIsUploading] = useState(false);
  const [isHumanizing, setIsHumanizing] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const refreshHealth = async () => {
    try {
      const data = await checkHealth();
      setHealth(data);
      setBackendError(null);
      if (data.ollama.available && data.ollama.models.length > 0 && !selectedModel) {
        setSelectedModel(data.ollama.models[0]);
      }
    } catch {
      setBackendError("Backend offline (http://localhost:8000)");
    }
  };

  useEffect(() => {
    refreshHealth();
    const savedKey = window.localStorage.getItem("humanizeme_api_key");
    if (savedKey) setApiKey(savedKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleApiKeyChange = (val: string) => {
    setApiKey(val);
    window.localStorage.setItem("humanizeme_api_key", val);
  };

  const handleFileChange = async (file: File | undefined) => {
    if (!file) return;
    setErrorMsg(null);
    setIsUploading(true);
    try {
      const res = await uploadPaper(file);
      setFilename(res.filename);
      setOriginalText(res.text);
      setBeforeMetrics(res.metrics);
      setHumanizedText("");
      setAfterMetrics(null);
      setSimilarityScore(null);
      setEngineUsed(null);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to parse file");
    } finally {
      setIsUploading(false);
    }
  };

  const handleHumanize = async () => {
    if (!originalText.trim()) {
      setErrorMsg("Upload a research paper or paste text first.");
      return;
    }
    setErrorMsg(null);
    setIsHumanizing(true);
    try {
      const res = await humanizePaper({
        text: originalText,
        provider,
        api_key: apiKey.trim() || undefined,
        model: selectedModel || undefined,
        intensity,
        tone,
        preserve_citations: preserveCitations,
      });
      setHumanizedText(res.humanized_text);
      setBeforeMetrics(res.before_metrics);
      setAfterMetrics(res.after_metrics);
      setSimilarityScore(res.similarity_score);
      setEngineUsed(res.engine);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Humanization failed");
    } finally {
      setIsHumanizing(false);
    }
  };

  const handleCopy = async () => {
    if (!humanizedText) return;
    await navigator.clipboard.writeText(humanizedText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadDocx = async () => {
    if (!humanizedText) return;
    try {
      const blob = await exportDocx(
        humanizedText,
        filename ? `Humanized - ${filename}` : "Humanized Research Paper"
      );
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "humanized_paper.docx";
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      setErrorMsg("Failed to export DOCX file.");
    }
  };

  const handleDownloadTxt = () => {
    if (!humanizedText) return;
    const blob = new Blob([humanizedText], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "humanized_paper.txt";
    a.click();
    URL.revokeObjectURL(url);
  };

  const wordCount = (txt: string) =>
    txt.trim() ? txt.trim().split(/\s+/).length : 0;

  return (
    <div className="min-h-screen bg-[#0c0c0d] text-neutral-100">
      {/* Minimal Dark Header */}
      <header className="border-b border-neutral-800/90 bg-[#0c0c0d]/90 backdrop-blur sticky top-0 z-20">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <span className="h-6 w-6 rounded-md bg-neutral-100 text-neutral-950 text-xs font-semibold flex items-center justify-center">
              H
            </span>
            <span className="text-sm font-semibold tracking-tight text-neutral-100">
              HumanizeMe
            </span>
            <span className="hidden sm:inline text-xs text-neutral-500">
              / Academic Paper Humanizer
            </span>
          </div>

          <div className="flex items-center gap-2.5">
            {backendError ? (
              <span className="inline-flex items-center gap-1.5 text-xs text-rose-400">
                <span className="h-1.5 w-1.5 rounded-full bg-rose-500" />
                Offline
              </span>
            ) : health?.ollama.available ? (
              <span className="inline-flex items-center gap-1.5 text-xs text-neutral-300">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                Ollama ({health.ollama.models.length})
              </span>
            ) : (
              <span className="inline-flex items-center gap-1.5 text-xs text-neutral-400">
                <span className="h-1.5 w-1.5 rounded-full bg-neutral-500" />
                Python NLP
              </span>
            )}
            <button
              onClick={refreshHealth}
              className="rounded-md border border-neutral-800 bg-neutral-900 px-2.5 py-1 text-xs text-neutral-300 hover:bg-neutral-800 transition"
            >
              Refresh
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 sm:px-6 py-8 space-y-6">
        {/* Upload & Controls */}
        <section className="rounded-xl border border-neutral-800 bg-neutral-900/70 p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center gap-3">
            <div
              onClick={() => fileInputRef.current?.click()}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                handleFileChange(e.dataTransfer.files?.[0]);
              }}
              className="flex-1 cursor-pointer rounded-lg border border-dashed border-neutral-700 hover:border-neutral-500 bg-neutral-950/60 px-4 py-3.5 transition flex items-center justify-between gap-4"
            >
              <div>
                <p className="text-sm font-medium text-neutral-200">
                  {isUploading
                    ? "Extracting text..."
                    : filename
                    ? filename
                    : "Upload research paper (.pdf, .docx, .txt)"}
                </p>
                <p className="text-xs text-neutral-500 mt-0.5">
                  Drag and drop or click to browse • Processed locally
                </p>
              </div>
              <span className="shrink-0 rounded-md border border-neutral-700 bg-neutral-900 px-3 py-1.5 text-xs font-medium text-neutral-200">
                Browse
              </span>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx,.txt"
                className="hidden"
                onChange={(e) => handleFileChange(e.target.files?.[0])}
              />
            </div>

            <button
              type="button"
              onClick={() => {
                setFilename("sample_paper.txt");
                setOriginalText(SAMPLE_PAPER);
                setHumanizedText("");
                setBeforeMetrics(null);
                setAfterMetrics(null);
                setSimilarityScore(null);
              }}
              className="shrink-0 rounded-lg border border-neutral-800 bg-neutral-900 hover:bg-neutral-800 px-4 py-3.5 text-xs font-medium text-neutral-200 transition"
            >
              Load Sample
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-3 border-t border-neutral-800">
            <div>
              <label className="block text-[11px] font-medium text-neutral-400 mb-1">
                Provider
              </label>
              <select
                value={provider}
                onChange={(e) => setProvider(e.target.value as ProviderType)}
                className="w-full rounded-lg border border-neutral-800 bg-neutral-950 px-2.5 py-2 text-xs text-neutral-200 focus:border-neutral-600 focus:outline-none"
              >
                <option value="auto">Auto Failover (Gemini → Groq → OpenRouter)</option>
                <option value="gemini">Gemini (gemini-2.5-flash)</option>
                <option value="groq">Groq (qwen/qwen3-32b)</option>
                <option value="openrouter">OpenRouter (qwen3-next-80b:free)</option>
                <option value="openai">OpenAI (gpt-4o-mini)</option>
                <option value="ollama">
                  Ollama Local ({health?.ollama.models.length || 0} models)
                </option>
                <option value="nlp-fallback">Python NLP (Offline)</option>
              </select>
            </div>

            {(provider === "auto" ||
              provider === "gemini" ||
              provider === "groq" ||
              provider === "openrouter" ||
              provider === "openai") ? (
              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="block text-[11px] font-medium text-neutral-400">
                    {provider === "auto"
                      ? "API Key (or set backend/.env)"
                      : `${provider.toUpperCase()} API Key`}
                  </label>
                  {(provider === "gemini" || provider === "auto") && (
                    <a
                      href="https://aistudio.google.com/apikey"
                      target="_blank"
                      rel="noreferrer"
                      className="text-[10px] text-neutral-400 underline hover:text-neutral-200"
                    >
                      Get free key
                    </a>
                  )}
                </div>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => handleApiKeyChange(e.target.value)}
                  placeholder={
                    provider === "groq"
                      ? "gsk_..."
                      : provider === "openrouter"
                      ? "sk-or-..."
                      : provider === "openai"
                      ? "sk-..."
                      : "AIza... / gsk_... / sk-or-..."
                  }
                  className="w-full rounded-lg border border-neutral-800 bg-neutral-950 px-2.5 py-2 text-xs text-neutral-200 placeholder:text-neutral-600 focus:border-neutral-600 focus:outline-none"
                />
              </div>
            ) : (
              <div>
                <label className="block text-[11px] font-medium text-neutral-400 mb-1">
                  Intensity
                </label>
                <div className="grid grid-cols-3 rounded-lg border border-neutral-800 bg-neutral-950 p-0.5">
                  {(["light", "balanced", "deep"] as const).map((lvl) => (
                    <button
                      key={lvl}
                      type="button"
                      onClick={() => setIntensity(lvl)}
                      className={`rounded-md py-1.5 text-xs capitalize transition ${
                        intensity === lvl
                          ? "bg-neutral-800 text-neutral-100 font-medium"
                          : "text-neutral-500 hover:text-neutral-300"
                      }`}
                    >
                      {lvl}
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div>
              <label className="block text-[11px] font-medium text-neutral-400 mb-1">
                {provider !== "ollama" && provider !== "nlp-fallback" ? "Intensity" : "Tone"}
              </label>
              {provider !== "ollama" && provider !== "nlp-fallback" ? (
                <div className="grid grid-cols-3 rounded-lg border border-neutral-800 bg-neutral-950 p-0.5">
                  {(["light", "balanced", "deep"] as const).map((lvl) => (
                    <button
                      key={lvl}
                      type="button"
                      onClick={() => setIntensity(lvl)}
                      className={`rounded-md py-1.5 text-xs capitalize transition ${
                        intensity === lvl
                          ? "bg-neutral-800 text-neutral-100 font-medium"
                          : "text-neutral-500 hover:text-neutral-300"
                      }`}
                    >
                      {lvl}
                    </button>
                  ))}
                </div>
              ) : (
                <div className="grid grid-cols-3 rounded-lg border border-neutral-800 bg-neutral-950 p-0.5">
                  {(["academic", "journal", "thesis"] as const).map((t) => (
                    <button
                      key={t}
                      type="button"
                      onClick={() => setTone(t)}
                      className={`rounded-md py-1.5 text-xs capitalize transition ${
                        tone === t
                          ? "bg-neutral-800 text-neutral-100 font-medium"
                          : "text-neutral-500 hover:text-neutral-300"
                      }`}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              )}
            </div>

            <div className="flex items-end justify-between gap-2">
              <label className="flex items-center gap-2 text-xs text-neutral-400 cursor-pointer pb-2">
                <input
                  type="checkbox"
                  checked={preserveCitations}
                  onChange={(e) => setPreserveCitations(e.target.checked)}
                  className="h-3.5 w-3.5 rounded border-neutral-700 bg-neutral-950 accent-neutral-200"
                />
                Preserve Citations
              </label>

              <button
                onClick={handleHumanize}
                disabled={isHumanizing || !originalText.trim()}
                className="rounded-lg bg-neutral-100 hover:bg-white disabled:opacity-35 disabled:cursor-not-allowed px-4 py-2 text-xs font-medium text-neutral-950 transition"
              >
                {isHumanizing ? "Humanizing..." : "Humanize"}
              </button>
            </div>
          </div>

          {errorMsg && (
            <div className="rounded-lg border border-rose-900 bg-rose-950/50 px-3.5 py-2 text-xs text-rose-300">
              {errorMsg}
            </div>
          )}
        </section>

        {/* Metrics */}
        <MetricsCard
          before={beforeMetrics}
          after={afterMetrics}
          similarityScore={similarityScore}
          engine={engineUsed}
        />

        {/* Side-by-Side Editor */}
        <section className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="rounded-xl border border-neutral-800 bg-neutral-900/70 flex flex-col overflow-hidden">
            <div className="flex items-center justify-between px-4 py-2.5 border-b border-neutral-800">
              <span className="text-xs font-medium text-neutral-400">
                Original
              </span>
              <span className="text-[11px] text-neutral-500">
                {wordCount(originalText)} words
              </span>
            </div>
            <textarea
              value={originalText}
              onChange={(e) => setOriginalText(e.target.value)}
              placeholder="Upload a paper or paste your text here..."
              className="w-full min-h-[420px] flex-1 resize-none bg-transparent p-4 text-sm leading-7 text-neutral-200 placeholder:text-neutral-600 focus:outline-none"
            />
          </div>

          <div className="rounded-xl border border-neutral-800 bg-neutral-900/70 flex flex-col overflow-hidden">
            <div className="flex items-center justify-between px-4 py-2.5 border-b border-neutral-800">
              <span className="text-xs font-medium text-neutral-400">
                Humanized
              </span>
              <div className="flex items-center gap-1.5">
                <button
                  onClick={handleCopy}
                  disabled={!humanizedText}
                  className="rounded-md border border-neutral-800 bg-neutral-950 px-2.5 py-1 text-[11px] text-neutral-300 hover:bg-neutral-800 disabled:opacity-35 transition"
                >
                  {copied ? "Copied" : "Copy"}
                </button>
                <button
                  onClick={handleDownloadTxt}
                  disabled={!humanizedText}
                  className="rounded-md border border-neutral-800 bg-neutral-950 px-2.5 py-1 text-[11px] text-neutral-300 hover:bg-neutral-800 disabled:opacity-35 transition"
                >
                  .TXT
                </button>
                <button
                  onClick={handleDownloadDocx}
                  disabled={!humanizedText}
                  className="rounded-md bg-neutral-100 hover:bg-white px-2.5 py-1 text-[11px] font-medium text-neutral-950 disabled:opacity-35 transition"
                >
                  Export .DOCX
                </button>
              </div>
            </div>
            <textarea
              value={humanizedText}
              onChange={(e) => setHumanizedText(e.target.value)}
              placeholder="Humanized output will appear here..."
              className="w-full min-h-[420px] flex-1 resize-none bg-transparent p-4 text-sm leading-7 text-neutral-100 placeholder:text-neutral-600 focus:outline-none"
            />
          </div>
        </section>
      </main>
    </div>
  );
}
