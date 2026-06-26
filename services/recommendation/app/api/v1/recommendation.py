from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.recommender import get_recommendations

router = APIRouter()

class RecommendRequest(BaseModel):
    user_id: int
    top_n: int = 5

@router.post("/recommend", tags=["recommendation"])
def recommend(req: RecommendRequest):
    """Return top‑N recommendations for a user."""
    try:
        recs = get_recommendations(user_id=req.user_id, n=req.top_n)
        return {"user_id": req.user_id, "recommendations": recs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
