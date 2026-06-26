from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel
from typing import List, Any
from app.core.elasticsearch_client import index_document, search_documents

router = APIRouter()

class SearchItem(BaseModel):
    id: str
    content: dict

@router.get("/search", tags=["search"]) 
def search_items(q: str = Query(..., description="Query string"), size: int = 10):
    """Search documents in Elasticsearch.
    Returns list of hits.
    """
    try:
        result = search_documents(index="search-index", query=q, size=size)
        hits = result.get("hits", {}).get("hits", [])
        return [hit["_source"] for hit in hits]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", tags=["search"]) 
def index_item(item: SearchItem):
    """Index a new document into Elasticsearch.
    The item id is used as document ID.
    """
    try:
        index_document(index="search-index", doc_id=item.id, document=item.content)
        return {"status": "indexed", "id": item.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
