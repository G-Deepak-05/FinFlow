from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["billing"])
def list_items():
    return []

@router.post("/", tags=["billing"])
def create_item(payload: dict):
    return {"id": 1, **payload}
