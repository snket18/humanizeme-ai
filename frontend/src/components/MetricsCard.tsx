"use client";

import React from "react";
import type { StylometricMetrics } from "@/lib/api";

interface MetricsCardProps {
  before: StylometricMetrics | null;
  after: StylometricMetrics | null;
  similarityScore: number | null;
  engine: string | null;
}

function statusTone(score: number) {
  if (score < 10) return "text-emerald-400 bg-emerald-950/60 border-emerald-800/60";
  if (score < 30) return "text-amber-400 bg-amber-950/60 border-amber-800/60";
  return "text-rose-400 bg-rose-950/60 border-rose-800/60";
}

export default function MetricsCard({
  before,
  after,
  similarityScore,
  engine,
}: MetricsCardProps) {
  if (!before && !after) return null;

  const active = after || before;
  if (!active) return null;

  return (
    <section className="rounded-xl border border-neutral-800 bg-neutral-900/70 p-5">
      <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-neutral-800">
        <div>
          <h2 className="text-xs font-semibold uppercase tracking-wider text-neutral-400">
            Stylometric Report
          </h2>
          <p className="text-xs text-neutral-500 mt-0.5">
            Target: under 10% AI-likeness and minimal 4-gram overlap
          </p>
        </div>
        {engine && (
          <span className="rounded-md border border-neutral-800 bg-neutral-950 px-2.5 py-1 text-xs text-neutral-300 font-mono">
            {engine}
          </span>
        )}
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 pt-4">
        {/* AI Score */}
        <div className="space-y-1.5">
          <div className="flex items-center justify-between">
            <span className="text-xs text-neutral-400">Est. AI-Likeness</span>
            <span
              className={`rounded border px-1.5 py-0.5 text-[10px] font-medium ${statusTone(
                active.ai_score
              )}`}
            >
              {active.ai_score < 10
                ? "Under 10%"
                : active.ai_score < 30
                ? "Moderate"
                : "High"}
            </span>
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-semibold tracking-tight text-neutral-100">
              {active.ai_score}%
            </span>
            {before && after && (
              <span className="text-xs text-neutral-500 line-through">
                {before.ai_score}%
              </span>
            )}
          </div>
          <div className="h-1 w-full rounded-full bg-neutral-800 overflow-hidden">
            <div
              className="h-full rounded-full bg-neutral-200 transition-all duration-300"
              style={{ width: `${Math.min(100, Math.max(3, active.ai_score))}%` }}
            />
          </div>
        </div>

        {/* 4-Gram Overlap */}
        <div className="space-y-1.5">
          <span className="text-xs text-neutral-400">4-Gram Overlap</span>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-semibold tracking-tight text-neutral-100">
              {similarityScore !== null ? `${similarityScore}%` : "—"}
            </span>
          </div>
          <p className="text-[11px] text-neutral-500">
            {similarityScore !== null
              ? similarityScore < 10
                ? "Original phrasing"
                : "Use Deep mode to lower"
              : "Run humanize to measure"}
          </p>
        </div>

        {/* Burstiness */}
        <div className="space-y-1.5">
          <span className="text-xs text-neutral-400">Burstiness</span>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-semibold tracking-tight text-neutral-100">
              {active.burstiness}%
            </span>
            {before && after && (
              <span className="text-xs text-neutral-500">
                was {before.burstiness}%
              </span>
            )}
          </div>
          <p className="text-[11px] text-neutral-500">
            Avg {active.avg_sentence_length} words / sentence
          </p>
        </div>

        {/* Clichés */}
        <div className="space-y-1.5">
          <span className="text-xs text-neutral-400">AI Markers</span>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-semibold tracking-tight text-neutral-100">
              {active.cliche_count}
            </span>
            {before && after && (
              <span className="text-xs text-neutral-500">
                was {before.cliche_count}
              </span>
            )}
          </div>
          <p className="text-[11px] text-neutral-500">
            Lexical diversity {active.lexical_diversity}%
          </p>
        </div>
      </div>

      {active.detected_cliches.length > 0 && (
        <div className="mt-4 pt-3 border-t border-neutral-800 flex flex-wrap items-center gap-1.5">
          <span className="text-xs text-neutral-500 mr-1">Flagged phrases:</span>
          {active.detected_cliches.map((c) => (
            <span
              key={c}
              className="rounded border border-neutral-800 bg-neutral-950 px-2 py-0.5 text-[11px] text-neutral-300"
            >
              {c}
            </span>
          ))}
        </div>
      )}
    </section>
  );
}
