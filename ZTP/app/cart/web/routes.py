from fastapi import APIRouter, Depends, HTTPException, status, Cookie, Header
from sqlalchemy.orm import Session
from app.REST.data.database import get_db
from app.identity.service.auth_service import get_current_user, AuthorizationError
from app.identity.model.user_orm import UserORM
from app.cart.model.cart_schema import CartItemCreate, CartItemUpdate, CartResponse
from app.cart.model.order_schema import OrderResponse, OrderListItemResponse
from app.cart.service import cart_service
from app.cart.service.checkout_handler import CheckoutCommand, handle_checkout
from app.cart.data import cart_repository

from app.REST.data import product_repository

from app.cart.service import order_query_service
from app.cart.service.complete_order_command import CompleteOrderCommand
from app.cart.service.complete_order_handler import handle_complete_order
from app.cart.service.cancel_order_command import CancelOrderCommand
from app.cart.service.cancel_order_handler import handle_cancel_order

router = APIRouter(tags=["Cart and Orders"])

def get_logged_user(auth_token: str | None = Cookie(default=None), db: Session = Depends(get_db)) -> UserORM:
    if not auth_token:
        raise HTTPException(status_code=401, detail="Brak autoryzacji")
    try:
        return get_current_user(db, auth_token)
    except AuthorizationError as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.get("/cart", response_model=CartResponse)
def get_cart(db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    return cart_service.get_user_cart(db, current_user.id)

@router.post("/cart/items", response_model=CartResponse)
def add_item(data: CartItemCreate, db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    try:
        return cart_service.add_item_to_cart(db, current_user.id, data, product_repository)
    except cart_service.CartError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/cart/items/{item_id}", response_model=CartResponse)
def update_item(item_id: int, data: CartItemUpdate, db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    try:
        return cart_service.update_item_quantity(db, current_user.id, item_id, data)
    except cart_service.CartError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/cart/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_item(item_id: int, db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    try:
        cart_service.remove_item_from_cart(db, current_user.id, item_id)
    except cart_service.CartError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/cart/checkout", response_model=OrderResponse)
def checkout(db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    try:
        command = CheckoutCommand(user_id=current_user.id)
        return handle_checkout(db, command)
    except cart_service.CartError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/orders", response_model=list[OrderListItemResponse])
def get_orders(db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    return order_query_service.list_orders(db, current_user.id)

@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    return order_query_service.get_order_details(db, current_user.id, order_id)

@router.post("/orders/{order_id}/complete", response_model=OrderResponse)
def complete_order(
    order_id: int,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    db: Session = Depends(get_db),
    current_user: UserORM = Depends(get_logged_user)
):
    command = CompleteOrderCommand(
        user_id=current_user.id,
        order_id=order_id,
        idempotency_key=idempotency_key,
        user_email=current_user.email
    )
    return handle_complete_order(db, command)

@router.get("/orders/dashboard/summary")
def get_dashboard_summary_endpoint(db: Session = Depends(get_db), current_user: UserORM = Depends(get_logged_user)):
    orders = order_query_service.list_orders(db, current_user.id)
    
    total_orders = len(orders)
    pending_orders = sum(1 for o in orders if o.status == "PENDING")
    completed_orders = sum(1 for o in orders if o.status == "COMPLETED")
    cancelled_orders = sum(1 for o in orders if o.status == "CANCELLED")
    
    last_order = orders[0] if orders else None

    return {
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "completed_orders": completed_orders,
        "cancelled_orders": cancelled_orders,
        "last_order": last_order,
        "recent_orders": orders[:5]
    }

@router.post("/orders/{order_id}/cancel", response_model=OrderResponse)
def cancel_order_endpoint(
    order_id: int, 
    db: Session = Depends(get_db), 
    current_user: UserORM = Depends(get_logged_user)
):
    command = CancelOrderCommand(
        user_id=current_user.id,
        order_id=order_id,
        reason="Zamówienie anulowane przez użytkownika."
    )
    
    return handle_cancel_order(db=db, command=command)