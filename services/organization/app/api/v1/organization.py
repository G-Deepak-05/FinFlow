from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["organization"])
def list_items():
    return []

@router.post("/", tags=["organization"])
def create_item(payload: dict):
    return {"id": 1, **payload}
