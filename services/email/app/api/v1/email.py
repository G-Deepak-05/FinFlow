from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["email"])
def list_items():
    return []

@router.post("/", tags=["email"])
def create_item(payload: dict):
    return {"id": 1, **payload}
