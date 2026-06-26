from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from decimal import Decimal


class CategoryBase(BaseModel):
    name: str


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class TransactionCreate(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=4)
    currency: str = Field(..., min_length=3, max_length=3)
    merchant: str = Field(..., min_length=1)
    category_id: UUID
    date: Optional[datetime] = None
    notes: Optional[str] = None


class TransactionUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=4)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    merchant: Optional[str] = None
    category_id: Optional[UUID] = None
    notes: Optional[str] = None


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    amount: Decimal
    currency: str
    category_id: UUID
    merchant_name: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime
