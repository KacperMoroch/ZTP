from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.cart.data import cart_repository
from app.cart.model.order_schema import OrderResponse, OrderListItemResponse

def list_orders(db: Session, user_id: int) -> list[OrderListItemResponse]:
    orders = cart_repository.get_orders_by_user_id(db, user_id)
    return [OrderListItemResponse.model_validate(o) for o in orders]

def get_order_details(db: Session, user_id: int, order_id: int) -> OrderResponse:
    order = cart_repository.get_order_by_id_and_user(db, order_id, user_id)
    if not order:
        raise HTTPException(status_code=404, detail="Zamówienie nie istnieje.")
    return OrderResponse.model_validate(order)