# app/services/search_service.py

import os
from opensearchpy import OpenSearch

# Read from environment. Locally: defaults to localhost.
# Inside Docker: set by docker-compose.yml (OPENSEARCH_HOST=opensearch).
OPENSEARCH_HOST = os.getenv("OPENSEARCH_HOST", "localhost")
OPENSEARCH_PORT = int(os.getenv("OPENSEARCH_PORT", 9200))

client = OpenSearch(
    hosts=[{"host": OPENSEARCH_HOST, "port": OPENSEARCH_PORT}],
    use_ssl=False,
    verify_certs=False,
)

INDEX_NAME = "documents"


def create_index_if_not_exists():
    if client.indices.exists(index=INDEX_NAME):
        return
    client.indices.create(
        index=INDEX_NAME,
        body={
            "mappings": {
                "properties": {
                    "title": {"type": "text"},
                    "content": {"type": "text"},
                    "url": {"type": "keyword"},
                    "source_type": {"type": "keyword"},
                    "tags": {"type": "text"},
                    "document_id": {"type": "integer"},
                }
            }
        },
    )


def index_document(document):
    # Uses the Postgres id as the OpenSearch doc id too, so the two
    # stores stay aligned — one document, one id, everywhere.
    client.index(
        index=INDEX_NAME,
        id=document.id,
        body={
            "document_id": document.id,
            "title": document.title,
            "content": document.content,
            "url": document.url,
            "source_type": document.source_type,
            "tags": document.tags,
        },
        refresh=True,
    )


def search_documents(query: str, size: int = 10):
    response = client.search(
        index=INDEX_NAME,
        body={
            "size": size,
            "query": {
                "multi_match": {
                    "query": query,
                    "fields": ["title", "content"],
                }
            },
        },
    )
    return [
        {
            "document_id": hit["_source"]["document_id"],
            "title": hit["_source"]["title"],
            "content": hit["_source"]["content"],
            "url": hit["_source"]["url"],
            "source_type": hit["_source"]["source_type"],
            "tags": hit["_source"]["tags"],
            "bm25_score": hit["_score"],
        }
        for hit in response["hits"]["hits"]
    ]
