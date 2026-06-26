from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["workspace"])
def list_items():
    return []

@router.post("/", tags=["workspace"])
def create_item(payload: dict):
    return {"id": 1, **payload}
