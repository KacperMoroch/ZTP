from pydantic import BaseModel, computed_field
from datetime import datetime

class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_price: float
    quantity: int

    @computed_field
    @property
    def item_total(self) -> float:
        return self.product_price * self.quantity

    model_config = {"from_attributes": True}

class OrderResponse(BaseModel):
    id: int
    user_id: int
    order_number: str
    status: str
    total_amount: float
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = {"from_attributes": True}

class OrderListItemResponse(BaseModel):
    id: int
    order_number: str
    status: str
    total_amount: float
    created_at: datetime

    model_config = {"from_attributes": True}