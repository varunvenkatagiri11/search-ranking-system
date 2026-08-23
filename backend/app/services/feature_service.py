# app/services/feature_service.py

SOURCE_TYPE_SCORES = {
    "documentation": 3,
    "tutorial": 2,
    "stackoverflow": 1,
}

# Fixed column order used everywhere a feature dict is turned into a
# model input row (training and inference must agree on this order).
FEATURE_COLUMNS = [
    "bm25_score",
    "title_keyword_overlap",
    "content_keyword_overlap",
    "exact_title_match",
    "title_length",
    "content_length",
    "source_type_score",
    "has_url",
    "tag_overlap",
]


def compute_features(query: str, document: dict) -> dict:
    query_words = query.lower().split()

    title = (document.get("title") or "").lower()
    content = (document.get("content") or "").lower()
    tags = (document.get("tags") or "").lower()
    tag_words = [t.strip() for t in tags.split(",") if t.strip()]

    title_words = title.split()
    content_words = content.split()

    return {
        "bm25_score": document.get("bm25_score", 0.0),
        "title_keyword_overlap": sum(1 for w in query_words if w in title_words),
        "content_keyword_overlap": sum(1 for w in query_words if w in content_words),
        "exact_title_match": 1 if query.lower() in title else 0,
        "title_length": len(title_words),
        "content_length": len(content_words),
        "source_type_score": SOURCE_TYPE_SCORES.get(document.get("source_type"), 0),
        "has_url": 1 if document.get("url") else 0,
        "tag_overlap": sum(1 for w in query_words if w in tag_words),
    }
