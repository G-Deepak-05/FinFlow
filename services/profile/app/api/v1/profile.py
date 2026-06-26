from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["profile"])
def list_items():
    return []

@router.post("/", tags=["profile"])
def create_item(payload: dict):
    return {"id": 1, **payload}
