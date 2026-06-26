import os
from elasticsearch import Elasticsearch
from app.core.config import settings

# Initialize Elasticsearch client using the URL from settings
es = Elasticsearch(hosts=[settings.ELASTICSEARCH_URL])

def index_document(index: str, doc_id: str, document: dict):
    """Index a document into Elasticsearch.

    Args:
        index (str): Index name.
        doc_id (str): Document ID.
        document (dict): Document body.
    """
    return es.index(index=index, id=doc_id, document=document)

def search_documents(index: str, query: str, size: int = 10):
    """Perform a simple match query on the given index.

    Args:
        index (str): Index name.
        query (str): Query string.
        size (int, optional): Number of results. Defaults to 10.
    """
    body = {
        "query": {
            "multi_match": {
                "query": query,
                "fields": ["*"]
            }
        },
        "size": size
    }
    return es.search(index=index, body=body)
