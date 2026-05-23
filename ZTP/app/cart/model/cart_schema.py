from pydantic import BaseModel, field_validator
from typing import Any

class CartItemCreate(BaseModel):
    product_id: int
    quantity: int

    @field_validator('quantity', mode='before')
    @classmethod
    def validate_quantity(cls, value: Any):
        if isinstance(value, float):
            raise ValueError('Ilość musi być liczbą całkowitą (bez ułamków).')
        
        try:
            val_int = int(value)
        except (ValueError, TypeError):
            raise ValueError('Ilość musi być liczbą całkowitą (nie tekstem)')
            
        if val_int <= 0:
            raise ValueError('Ilość musi być liczbą całkowitą większą od zera.')
            
        return val_int

class CartItemUpdate(BaseModel):
    quantity: int

    @field_validator('quantity', mode='before')
    @classmethod
    def validate_quantity(cls, value: Any):
        if isinstance(value, float):
            raise ValueError('Ilość musi być liczbą całkowitą (bez ułamków).')
        try:
            val_int = int(value)
        except (ValueError, TypeError):
            raise ValueError('Ilość musi być liczbą całkowitą (nie tekstem)')
        if val_int <= 0:
            raise ValueError('Ilość musi być liczbą całkowitą większą od zera.')
        return val_int

class CartItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_price: float
    quantity: int
    item_total: float

    model_config = {"from_attributes": True}

class CartResponse(BaseModel):
    id: int
    user_id: int
    items: list[CartItemResponse]
    total_price: float
    
    model_config = {"from_attributes": True}