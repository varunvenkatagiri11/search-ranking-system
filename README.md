# DSA Search

A learning-to-rank search engine over data structures & algorithms content:
FastAPI + PostgreSQL + OpenSearch on the backend, Next.js on the frontend,
with a LightGBM LambdaMART reranker layered on top of BM25.

## Architecture

- **PostgreSQL** — source of truth for documents, click logs, and relevance
  labels.
- **OpenSearch** — full-text index used for BM25 candidate retrieval.
- **FastAPI backend** (`backend/`) — indexes documents into both stores,
  serves search/rerank/metrics endpoints, and trains the ranking model.
- **Next.js frontend** (`frontend/`) — search UI, a form for adding
  documents, click logging, relevance labeling, and a BM25-vs-reranker
  metrics comparison.

## Running the stack

```bash
docker compose up --build
```

This starts three services:

| Service    | Port |
|------------|------|
| `postgres` | 5432 |
| `opensearch` | 9200 |
| `backend`  | 8000 |

The frontend runs separately:

```bash
cd frontend
npm install
npm run dev
```

Then open `http://localhost:3000`. The frontend talks to the backend at
`http://localhost:8000`.

## Backend API

| Method | Route            | Description |
|--------|------------------|-------------|
| GET    | `/`              | Health check |
| POST   | `/documents`     | Save a document to Postgres and index it in OpenSearch |
| GET    | `/documents`     | List all documents |
| GET    | `/search?q=`     | BM25 search via OpenSearch |
| GET    | `/search-rerank?q=` | Top 100 BM25 candidates reranked by the LightGBM model (falls back to BM25 order if no model is trained yet) |
| POST   | `/click`         | Log a result click (query, document_id, rank_position) |
| POST   | `/labels`        | Submit a graded relevance label (0-3) for a query/document pair |
| GET    | `/labels`        | List all relevance labels |
| GET    | `/metrics?q=`    | Compare BM25 vs reranker NDCG@10, MAP@10, and MRR for a query |

## Seeding data

Populate the index with real Stack Overflow questions about data structures
and algorithms:

```bash
cd backend
python seed_stackoverflow.py
```

## Training the reranker

Once you've collected relevance labels (via the frontend's 0-3 labeling
buttons, or `POST /labels` directly), train the LambdaMART model:

```bash
cd backend
python train_ranker.py
```

This reads `relevance_labels` and `documents` from Postgres, computes
ranking features (BM25 score, keyword overlaps, source type, etc.), trains
a LightGBM ranker, and saves it to `backend/ranker.joblib`. Restart the
backend so `ranking_service` picks up the new model.

## Project layout

```
backend/
  app/
    db/            # SQLAlchemy engine/session setup
    models/        # Document, ClickLog, RelevanceLabel
    schemas/       # Pydantic request/response models
    routes/        # documents, clicks, labels
    services/      # search (OpenSearch), features, ranking, evaluation
    main.py
  train_ranker.py
  seed_stackoverflow.py
frontend/
  src/
    app/           # page.tsx
    components/    # SearchBar, SearchResultCard, DocumentForm
    lib/           # api.ts client
    types/         # shared TS types
docker-compose.yml
```
