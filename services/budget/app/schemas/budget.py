from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class BudgetBase(BaseModel):
    category_id: UUID
    limit_amount: Decimal = Field(..., gt=0, decimal_places=4)
    period: str = "monthly"


class BudgetCreate(BudgetBase):
    pass


class BudgetResponse(BudgetBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    current_spent: Decimal
    created_at: datetime
    updated_at: datetime
