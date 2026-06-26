from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["user"])
def list_users():
    """Placeholder endpoint – returns an empty list of users."""
    return []

@router.post("/", tags=["user"])
def create_user(payload: dict):
    """Placeholder endpoint – echoes back the provided payload with a fake ID."""
    return {"id": 1, **payload}
