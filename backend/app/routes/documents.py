from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentCreate, DocumentResponse
from app.services import evaluation_service, ranking_service, search_service

router = APIRouter()


@router.post("/documents", response_model=DocumentResponse)
def create_document(document: DocumentCreate, db: Session = Depends(get_db)):
    db_document = Document(**document.model_dump())
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    search_service.index_document(db_document)
    return db_document


@router.get("/documents", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).all()


@router.get("/search")
def search(q: str):
    return search_service.search_documents(q)


@router.get("/search-rerank")
def search_rerank(q: str):
    candidates = search_service.search_documents(q, size=100)
    reranked = ranking_service.rerank(q, candidates)
    return reranked[:10]


@router.get("/metrics")
def metrics(q: str, db: Session = Depends(get_db)):
    bm25_results = search_service.search_documents(q)
    reranked_results = ranking_service.rerank(
        q, search_service.search_documents(q, size=100)
    )[:10]

    bm25_ids = [r["document_id"] for r in bm25_results]
    reranked_ids = [r["document_id"] for r in reranked_results]

    return {
        "bm25": evaluation_service.evaluate_query(q, bm25_ids, db),
        "reranker": evaluation_service.evaluate_query(q, reranked_ids, db),
    }
