from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["filestorage"])
def list_items():
    return []

@router.post("/", tags=["filestorage"])
def create_item(payload: dict):
    return {"id": 1, **payload}
