from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
from app.cart.data import cart_repository
from app.cart.model.order_orm import OrderORM, OrderItemORM
from app.cart.model.order_schema import OrderResponse
from app.cart.service.cart_service import CartError

class CheckoutCommand(BaseModel):
    user_id: int

def handle_checkout(db: Session, command: CheckoutCommand) -> OrderResponse:
    cart = cart_repository.get_cart_by_user_id(db, command.user_id)

    if not cart or not cart.items:
        raise CartError("Koszyk jest pusty.")

    total_amount = 0.0
    for item in cart.items:
        if item.quantity > item.product.available_pieces:
            raise CartError(f"Produkt {item.product.name} jest niedostępny w żądanej ilości.")
        total_amount += float(item.product.price) * item.quantity

    order = OrderORM(
        user_id=command.user_id,
        order_number="TEMP",
        status="PENDING", 
        total_amount=total_amount
    )
    order = cart_repository.add_order(db, order)

    today = datetime.now().strftime("%Y%m%d")
    order.order_number = f"ZAM-{today}-{order.id:06d}"
    db.add(order)

    for item in cart.items:
        order_item = OrderItemORM(
            order_id=order.id,
            product_id=item.product_id,
            product_name=item.product.name,
            product_price=item.product.price,
            quantity=item.quantity
        )
        db.add(order_item)
        
        item.product.available_pieces -= item.quantity
        db.add(item.product)

    cart_repository.clear_cart_items(db, cart.id)
    db.commit()
    db.refresh(order)

    return order