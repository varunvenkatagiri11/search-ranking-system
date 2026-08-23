"use client";

import { useState } from "react";
import type { SearchResult } from "@/types/search";
import { logClick, submitLabel } from "@/lib/api";

interface SearchResultCardProps {
  result: SearchResult;
  query: string;
  rankPosition: number;
}

export default function SearchResultCard({
  result,
  query,
  rankPosition,
}: SearchResultCardProps) {
  const [labeled, setLabeled] = useState<number | null>(null);

  const preview =
    result.content.length > 150
      ? `${result.content.slice(0, 150)}...`
      : result.content;

  const handleClick = () => {
    logClick(query, result.document_id, rankPosition).catch((err) => {
      console.error("Failed to log click", err);
    });
  };

  const handleLabel = (label: number) => {
    submitLabel(query, result.document_id, label)
      .then(() => setLabeled(label))
      .catch((err) => {
        console.error("Failed to submit label", err);
      });
  };

  return (
    <div
      onClick={handleClick}
      className="cursor-pointer rounded border border-zinc-200 p-4 dark:border-zinc-800"
    >
      <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-50">
        {result.title}
      </h3>
      <p className="mt-1 text-sm text-zinc-600 dark:text-zinc-400">
        {preview}
      </p>
      <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-zinc-500 dark:text-zinc-500">
        {result.source_type && (
          <span className="rounded bg-zinc-100 px-2 py-0.5 dark:bg-zinc-800">
            {result.source_type}
          </span>
        )}
        {result.tags && (
          <span className="rounded bg-zinc-100 px-2 py-0.5 dark:bg-zinc-800">
            {result.tags}
          </span>
        )}
        <span className="ml-auto font-mono">
          BM25: {result.bm25_score.toFixed(3)}
        </span>
      </div>

      <div
        onClick={(e) => e.stopPropagation()}
        className="mt-3 flex items-center gap-2 border-t border-zinc-100 pt-3 dark:border-zinc-800"
      >
        <span className="text-xs text-zinc-500">Relevance:</span>
        {[0, 1, 2, 3].map((label) => (
          <button
            key={label}
            onClick={() => handleLabel(label)}
            className={`h-6 w-6 rounded text-xs font-medium ${
              labeled === label
                ? "bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900"
                : "bg-zinc-100 text-zinc-700 hover:bg-zinc-200 dark:bg-zinc-800 dark:text-zinc-300 dark:hover:bg-zinc-700"
            }`}
          >
            {label}
          </button>
        ))}
        {labeled !== null && (
          <span className="text-xs text-green-600 dark:text-green-400">
            Labeled {labeled}
          </span>
        )}
      </div>
    </div>
  );
}
