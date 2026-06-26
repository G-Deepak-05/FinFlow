from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["sms"])
def list_items():
    return []

@router.post("/", tags=["sms"])
def create_item(payload: dict):
    return {"id": 1, **payload}
