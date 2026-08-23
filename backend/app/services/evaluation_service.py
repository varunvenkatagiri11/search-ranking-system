# app/services/evaluation_service.py

import numpy as np
from sqlalchemy.orm import Session

from app.models.relevance_label import RelevanceLabel


def ndcg_at_k(labels: list[int], k: int = 10) -> float:
    labels = labels[:k]
    if not labels:
        return 0.0

    dcg = sum(
        (2 ** rel - 1) / np.log2(i + 2) for i, rel in enumerate(labels)
    )
    ideal_labels = sorted(labels, reverse=True)
    idcg = sum(
        (2 ** rel - 1) / np.log2(i + 2) for i, rel in enumerate(ideal_labels)
    )

    if idcg == 0:
        return 0.0
    return float(dcg / idcg)


def mean_average_precision(labels: list[int], k: int = 10) -> float:
    labels = labels[:k]
    relevant_flags = [1 if label > 0 else 0 for label in labels]

    if sum(relevant_flags) == 0:
        return 0.0

    hits = 0
    precision_sum = 0.0
    for i, rel in enumerate(relevant_flags):
        if rel:
            hits += 1
            precision_sum += hits / (i + 1)

    return float(precision_sum / hits)


def mean_reciprocal_rank(labels: list[int]) -> float:
    for i, label in enumerate(labels):
        if label > 0:
            return float(1 / (i + 1))
    return 0.0


def evaluate_query(query: str, ranked_document_ids: list[int], db: Session) -> dict:
    label_rows = (
        db.query(RelevanceLabel).filter(RelevanceLabel.query == query).all()
    )
    label_lookup = {row.document_id: row.label for row in label_rows}

    labels = [label_lookup.get(doc_id, 0) for doc_id in ranked_document_ids]

    return {
        "ndcg_at_10": ndcg_at_k(labels, k=10),
        "map_at_10": mean_average_precision(labels, k=10),
        "mrr": mean_reciprocal_rank(labels),
    }
