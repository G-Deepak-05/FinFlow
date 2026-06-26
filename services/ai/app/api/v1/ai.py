from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["ai"])
def list_items():
    return []

@router.post("/", tags=["ai"])
def create_item(payload: dict):
    return {"id": 1, **payload}
