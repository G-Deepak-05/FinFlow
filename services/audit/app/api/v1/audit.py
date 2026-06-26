from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["audit"])
def list_items():
    return []

@router.post("/", tags=["audit"])
def create_item(payload: dict):
    return {"id": 1, **payload}
