# app/services/ranking_service.py

import os

import joblib

from app.services.feature_service import FEATURE_COLUMNS, compute_features

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "ranker.joblib")

try:
    model = joblib.load(MODEL_PATH)
except FileNotFoundError:
    model = None


def rerank(query: str, candidates: list[dict]) -> list[dict]:
    if model is None or not candidates:
        return [{**c, "ml_score": 0.0} for c in candidates]

    feature_rows = [compute_features(query, c) for c in candidates]
    feature_matrix = [[row[col] for col in FEATURE_COLUMNS] for row in feature_rows]

    scores = model.predict(feature_matrix)

    scored_candidates = [
        {**candidate, "ml_score": float(score)}
        for candidate, score in zip(candidates, scores)
    ]
    scored_candidates.sort(key=lambda c: c["ml_score"], reverse=True)
    return scored_candidates
