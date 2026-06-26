from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["rbac"])
def list_items():
    return []

@router.post("/", tags=["rbac"])
def create_item(payload: dict):
    return {"id": 1, **payload}
