from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.cart.model.order_schema import OrderResponse
from app.cart.service.cancel_order_command import CancelOrderCommand
from app.cart.data import cart_repository

from app.REST.data import product_repository 

from app.cart.service.order_state_machine import validate_status_transition, OrderStatus, StateTransitionError

def handle_cancel_order(db: Session, command: CancelOrderCommand) -> OrderResponse:
    order = cart_repository.get_order_by_id_and_user(db, command.order_id, command.user_id)
    
    if not order:
        raise HTTPException(status_code=404, detail="Zamówienie nie istnieje.")

    try:
        validate_status_transition(order.status, OrderStatus.CANCELLED)
    except StateTransitionError as e:
        raise HTTPException(status_code=400, detail=str(e))

    for item in order.items:
        product = product_repository.get_product_by_id(db, item.product_id)
        if product:
            product.available_pieces += item.quantity 

    order.status = OrderStatus.CANCELLED
    order = cart_repository.save_order(db, order)

    return OrderResponse.model_validate(order)