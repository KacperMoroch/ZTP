from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

class Category(BaseModel):
    id: int
    name: str
    min_price: float
    max_price: float

    model_config = ConfigDict(from_attributes=True)

class ProductCreate(BaseModel):
    name: str
    category_id: int
    price: float
    available_pieces: int

class ProductUpdate(BaseModel):
    name: str | None = None
    category_id: int | None = None
    price: float | None = None
    available_pieces: int | None = None

class Product(BaseModel):
    id: int
    name: str
    price: float
    available_pieces: int
    category: Category
    # category_id: int

    model_config = ConfigDict(from_attributes=True)

class ProductHistoryEntry(BaseModel):
    id: int
    product_id: int
    action: str
    previous_state: dict[str, Any]
    current_state: dict[str, Any]
    changed_at: datetime

    model_config = ConfigDict(from_attributes=True)