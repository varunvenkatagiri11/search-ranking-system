# backend/train_ranker.py
#
# Trains a LightGBM LambdaMART ranking model from collected relevance
# labels and saves it to backend/ranker.joblib for ranking_service to load.
#
# Usage: python train_ranker.py   (run from the backend/ directory)

import os

import joblib
import lightgbm as lgb
import pandas as pd
from sqlalchemy import create_engine, text

from app.services import search_service
from app.services.feature_service import FEATURE_COLUMNS, compute_features

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://searchuser:searchpass@localhost:5432/searchdb",
)

MODEL_PATH = os.path.join(os.path.dirname(__file__), "ranker.joblib")


def load_relevance_labels(engine):
    with engine.connect() as conn:
        rows = conn.execute(
            text("SELECT query, document_id, label FROM relevance_labels")
        ).fetchall()
    return [dict(row._mapping) for row in rows]


def load_document(engine, document_id: int) -> dict | None:
    with engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT id, title, content, url, source_type, tags "
                "FROM documents WHERE id = :id"
            ),
            {"id": document_id},
        ).fetchone()
    return dict(row._mapping) if row else None


def bm25_score_for(query: str, document_id: int) -> float:
    results = search_service.search_documents(query, size=100)
    for result in results:
        if result["document_id"] == document_id:
            return result["bm25_score"]
    return 0.0


def build_training_frame(engine) -> pd.DataFrame:
    label_rows = load_relevance_labels(engine)

    records = []
    for row in label_rows:
        document = load_document(engine, row["document_id"])
        if document is None:
            continue

        bm25_score = bm25_score_for(row["query"], row["document_id"])
        document_with_score = {**document, "bm25_score": bm25_score}

        features = compute_features(row["query"], document_with_score)
        records.append(
            {
                **features,
                "label": row["label"],
                "query_id": row["query"],
            }
        )

    return pd.DataFrame.from_records(records)


def train(df: pd.DataFrame) -> lgb.LGBMRanker:
    # LightGBM's ranker needs same-query rows grouped contiguously,
    # with group sizes given in the order they appear in the frame.
    df = df.sort_values("query_id").reset_index(drop=True)
    group_sizes = df.groupby("query_id", sort=False).size().tolist()

    X = df[FEATURE_COLUMNS]
    y = df["label"]

    ranker = lgb.LGBMRanker(objective="lambdarank", metric="ndcg")
    ranker.fit(X, y, group=group_sizes)
    return ranker


def main():
    engine = create_engine(DATABASE_URL)

    df = build_training_frame(engine)
    if df.empty:
        print("No relevance labels found — nothing to train on.")
        return

    ranker = train(df)

    joblib.dump(ranker, MODEL_PATH)
    print(f"Saved trained model to {MODEL_PATH}")

    print("Feature importances:")
    for feature, importance in zip(FEATURE_COLUMNS, ranker.feature_importances_):
        print(f"  {feature}: {importance}")


if __name__ == "__main__":
    main()
