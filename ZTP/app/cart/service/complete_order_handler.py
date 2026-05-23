from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.cart.model.order_schema import OrderResponse
from app.cart.service.complete_order_command import CompleteOrderCommand
from app.cart.data import cart_repository
from app.cart.service.order_state_machine import validate_status_transition, OrderStatus, StateTransitionError
from app.cart.service.order_notification_service import create_order_completed_notifications

def handle_complete_order(db: Session, command: CompleteOrderCommand) -> OrderResponse:
    if cart_repository.is_command_already_processed(db, command.command_name, command.idempotency_key):
        order = cart_repository.get_order_by_id_and_user(db, command.order_id, command.user_id)
        return OrderResponse.model_validate(order)

    order = cart_repository.get_order_by_id_and_user(db, command.order_id, command.user_id)
    if not order:
        raise HTTPException(status_code=404, detail="Zamówienie nie istnieje.")

    try:
        validate_status_transition(order.status, OrderStatus.COMPLETED)
    except StateTransitionError as e:
        raise HTTPException(status_code=400, detail=str(e))

    order.status = OrderStatus.COMPLETED
    order = cart_repository.save_order(db, order)

    cart_repository.add_processed_command(
        db=db,
        command_name=command.command_name,
        idempotency_key=command.idempotency_key,
        user_id=command.user_id
    )

    create_order_completed_notifications(
        db=db,
        order=order,
        user_email=command.user_email,
        notify_email=command.notify_email,
        notify_push=command.notify_push
    )

    return OrderResponse.model_validate(order)