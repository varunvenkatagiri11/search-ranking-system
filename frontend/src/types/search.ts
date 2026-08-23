export interface SearchResult {
  document_id: number;
  title: string;
  content: string;
  url: string | null;
  source_type: string | null;
  tags: string | null;
  bm25_score: number;
}

export interface QueryMetrics {
  ndcg_at_10: number;
  map_at_10: number;
  mrr: number;
}

export interface MetricsComparison {
  bm25: QueryMetrics;
  reranker: QueryMetrics;
}
