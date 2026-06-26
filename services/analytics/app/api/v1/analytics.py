from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["analytics"])
def list_items():
    return []

@router.post("/", tags=["analytics"])
def create_item(payload: dict):
    return {"id": 1, **payload}
