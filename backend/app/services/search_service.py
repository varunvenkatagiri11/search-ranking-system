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
)

INDEX_NAME = "documents"


def index_document(document):
    # Uses the Postgres id as the OpenSearch doc id too, so the two
    # stores stay aligned — one document, one id, everywhere.
    client.index(
        index=INDEX_NAME,
        id=document.id,
        body={
            "id": document.id,
            "title": document.title,
            "content": document.content,
            "url": document.url,
            "source_type": document.source_type,
            "tags": document.tags,
        },
        refresh=True,
    )


def search_documents(query: str):
    response = client.search(
        index=INDEX_NAME,
        body={
            "query": {
                "multi_match": {
                    "query": query,
                    "fields": ["title", "content"],
                }
            }
        },
    )
    return [
        {**hit["_source"], "score": hit["_score"]}
        for hit in response["hits"]["hits"]
    ]
