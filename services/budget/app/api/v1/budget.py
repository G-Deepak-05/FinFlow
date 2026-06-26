from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import CurrentUser, get_current_user
from app.models.budget import Budget
from app.schemas.budget import BudgetCreate, BudgetResponse

router = APIRouter()


@router.post("", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
def create_budget(
    budget_in: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Create a new spending budget for a user and category."""
    # Check if budget already exists for this user + category
    existing = db.query(Budget).filter(
        Budget.user_id == uuid.UUID(current_user.id),
        Budget.category_id == budget_in.category_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Budget already exists for this category",
        )
        
    budget = Budget(
        id=uuid.uuid4(),
        user_id=uuid.UUID(current_user.id),
        category_id=budget_in.category_id,
        limit_amount=budget_in.limit_amount,
        period=budget_in.period
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


@router.get("/user/{user_id}", response_model=List[BudgetResponse])
def get_user_budgets(
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Retrieve all spending budgets configured for a specific user ID."""
    if str(user_id) != current_user.id and "ADMIN" not in current_user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    return db.query(Budget).filter(Budget.user_id == user_id).all()


@router.get("/{id}", response_model=BudgetResponse)
def get_budget(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Retrieve details of a budget by ID."""
    budget = db.query(Budget).filter(Budget.id == id).first()
    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found",
        )
    if str(budget.user_id) != current_user.id and "ADMIN" not in current_user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    return budget
