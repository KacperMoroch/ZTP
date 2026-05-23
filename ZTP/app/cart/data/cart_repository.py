from sqlalchemy.orm import Session
from app.cart.model.cart_orm import CartORM, CartItemORM
from app.cart.model.order_orm import OrderORM
from app.cart.model.processed_command_orm import ProcessedCommandORM

def get_cart_by_user_id(db: Session, user_id: int) -> CartORM | None:
    return db.query(CartORM).filter(CartORM.user_id == user_id).first()

def create_cart(db: Session, user_id: int) -> CartORM:
    cart = CartORM(user_id=user_id)
    db.add(cart)
    db.commit()
    db.refresh(cart)
    return cart

def get_or_create_cart(db: Session, user_id: int) -> CartORM:
    cart = get_cart_by_user_id(db, user_id)
    if cart is not None:
        return cart
    return create_cart(db, user_id)

def get_cart_item(db: Session, cart_id: int, product_id: int) -> CartItemORM | None:
    return db.query(CartItemORM).filter(
        CartItemORM.cart_id == cart_id,
        CartItemORM.product_id == product_id
    ).first()

def get_cart_item_by_id(db: Session, item_id: int) -> CartItemORM | None:
    return db.query(CartItemORM).filter(CartItemORM.id == item_id).first()

def add_cart_item(db: Session, cart_id: int, product_id: int, quantity: int) -> CartItemORM:
    item = CartItemORM(cart_id=cart_id, product_id=product_id, quantity=quantity)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def update_cart_item_quantity(db: Session, item: CartItemORM, quantity: int) -> CartItemORM:
    item.quantity = quantity
    db.commit()
    db.refresh(item)
    return item

def delete_cart_item(db: Session, item: CartItemORM) -> None:
    db.delete(item)
    db.commit()

def clear_cart_items(db: Session, cart_id: int) -> None:
    db.query(CartItemORM).filter(CartItemORM.cart_id == cart_id).delete()
    db.commit()

def add_order(db: Session, order: OrderORM) -> OrderORM:
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

def get_orders_by_user_id(db: Session, user_id: int) -> list[OrderORM]:
    return db.query(OrderORM).filter(OrderORM.user_id == user_id).order_by(OrderORM.created_at.desc()).all()

def get_order_by_id_and_user(db: Session, order_id: int, user_id: int) -> OrderORM | None:
    return db.query(OrderORM).filter(OrderORM.id == order_id, OrderORM.user_id == user_id).first()

def is_command_already_processed(db: Session, command_name: str, idempotency_key: str) -> bool:
    return db.query(ProcessedCommandORM).filter(
        ProcessedCommandORM.command_name == command_name,
        ProcessedCommandORM.idempotency_key == idempotency_key
    ).first() is not None

def add_processed_command(db: Session, command_name: str, idempotency_key: str, user_id: int) -> None:
    cmd = ProcessedCommandORM(
        command_name=command_name,
        idempotency_key=idempotency_key,
        user_id=user_id
    )
    db.add(cmd)
    db.commit()

def save_order(db: Session, order: OrderORM) -> OrderORM:
    db.commit()
    db.refresh(order)
    return order