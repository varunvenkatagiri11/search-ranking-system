import type { MetricsComparison, SearchResult } from "@/types/search";

const BACKEND_URL = "http://localhost:8000";

export interface NewDocument {
  title: string;
  content: string;
  url?: string | null;
  source_type?: string | null;
  tags?: string | null;
}

export interface DocumentResponse extends NewDocument {
  id: number;
  created_at: string;
}

export async function searchDocuments(q: string): Promise<SearchResult[]> {
  const res = await fetch(
    `${BACKEND_URL}/search?q=${encodeURIComponent(q)}`
  );
  if (!res.ok) {
    throw new Error(`Search failed: ${res.status}`);
  }
  return res.json();
}

export async function addDocument(
  doc: NewDocument
): Promise<DocumentResponse> {
  const res = await fetch(`${BACKEND_URL}/documents`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(doc),
  });
  if (!res.ok) {
    throw new Error(`Failed to add document: ${res.status}`);
  }
  return res.json();
}

export async function logClick(
  query: string,
  document_id: number,
  rank_position: number
): Promise<void> {
  const res = await fetch(`${BACKEND_URL}/click`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, document_id, rank_position }),
  });
  if (!res.ok) {
    throw new Error(`Failed to log click: ${res.status}`);
  }
}

export async function submitLabel(
  query: string,
  document_id: number,
  label: number
): Promise<void> {
  const res = await fetch(`${BACKEND_URL}/labels`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, document_id, label }),
  });
  if (!res.ok) {
    throw new Error(`Failed to submit label: ${res.status}`);
  }
}

export async function getMetrics(q: string): Promise<MetricsComparison> {
  const res = await fetch(
    `${BACKEND_URL}/metrics?q=${encodeURIComponent(q)}`
  );
  if (!res.ok) {
    throw new Error(`Failed to fetch metrics: ${res.status}`);
  }
  return res.json();
}
