"use client";

import { useState } from "react";
import SearchBar from "@/components/SearchBar";
import SearchResultCard from "@/components/SearchResultCard";
import DocumentForm from "@/components/DocumentForm";
import { getMetrics, searchDocuments } from "@/lib/api";
import type { MetricsComparison, SearchResult } from "@/types/search";

export default function Home() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [searched, setSearched] = useState(false);
  const [metrics, setMetrics] = useState<MetricsComparison | null>(null);
  const [metricsLoading, setMetricsLoading] = useState(false);

  const handleSearch = async (searchQuery: string) => {
    setQuery(searchQuery);
    setMetrics(null);
    if (!searchQuery.trim()) {
      setResults([]);
      setSearched(false);
      return;
    }
    const data = await searchDocuments(searchQuery);
    setResults(data);
    setSearched(true);
  };

  const handleCompareMetrics = async () => {
    setMetricsLoading(true);
    try {
      const data = await getMetrics(query);
      setMetrics(data);
    } catch (err) {
      console.error("Failed to load metrics", err);
    } finally {
      setMetricsLoading(false);
    }
  };

  return (
    <div className="mx-auto flex min-h-screen w-full max-w-2xl flex-col gap-8 px-6 py-12">
      <h1 className="text-xl font-semibold text-zinc-900 dark:text-zinc-50">
        DSA Search
      </h1>

      <SearchBar onSearch={handleSearch} />

      <div className="flex flex-col gap-3">
        {searched && results.length === 0 && (
          <p className="text-sm text-zinc-500">No results found.</p>
        )}
        {results.map((result, index) => (
          <SearchResultCard
            key={`${query}-${result.document_id}`}
            result={result}
            query={query}
            rankPosition={index}
          />
        ))}
      </div>

      {searched && results.length > 0 && (
        <div className="flex flex-col gap-3">
          <button
            onClick={handleCompareMetrics}
            disabled={metricsLoading}
            className="self-start rounded border border-zinc-300 px-4 py-2 text-sm font-medium text-zinc-900 hover:bg-zinc-100 disabled:opacity-50 dark:border-zinc-700 dark:text-zinc-50 dark:hover:bg-zinc-900"
          >
            {metricsLoading ? "Comparing..." : "Compare BM25 vs ML"}
          </button>

          {metrics && (
            <div className="grid grid-cols-2 gap-4 rounded border border-zinc-200 p-4 text-sm dark:border-zinc-800">
              <div>
                <h3 className="mb-2 font-semibold text-zinc-900 dark:text-zinc-50">
                  BM25
                </h3>
                <p>NDCG@10: {metrics.bm25.ndcg_at_10.toFixed(3)}</p>
                <p>MAP@10: {metrics.bm25.map_at_10.toFixed(3)}</p>
                <p>MRR: {metrics.bm25.mrr.toFixed(3)}</p>
              </div>
              <div>
                <h3 className="mb-2 font-semibold text-zinc-900 dark:text-zinc-50">
                  Reranker
                </h3>
                <p>NDCG@10: {metrics.reranker.ndcg_at_10.toFixed(3)}</p>
                <p>MAP@10: {metrics.reranker.map_at_10.toFixed(3)}</p>
                <p>MRR: {metrics.reranker.mrr.toFixed(3)}</p>
              </div>
            </div>
          )}
        </div>
      )}

      <DocumentForm />
    </div>
  );
}
