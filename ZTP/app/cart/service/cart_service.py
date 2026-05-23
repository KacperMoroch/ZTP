from sqlalchemy.orm import Session
from app.cart.data import cart_repository
from app.cart.model.cart_schema import CartItemCreate, CartItemUpdate, CartResponse, CartItemResponse

class CartError(Exception):
    pass

def get_user_cart(db: Session, user_id: int) -> CartResponse:
    cart = cart_repository.get_or_create_cart(db, user_id)
    items_response = []
    total_price = 0.0

    for item in cart.items:
        item_total = float(item.product.price) * item.quantity
        total_price += item_total
        items_response.append(CartItemResponse(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product.name,
            product_price=float(item.product.price),
            quantity=item.quantity,
            item_total=item_total
        ))

    return CartResponse(
        id=cart.id,
        user_id=cart.user_id,
        items=items_response,
        total_price=total_price
    )

def add_item_to_cart(db: Session, user_id: int, data: CartItemCreate, product_repo):
    cart = cart_repository.get_or_create_cart(db, user_id)
    product = product_repo.get_product_by_id(db, data.product_id)

    if not product:
        raise CartError("Produkt nie istnieje.")

    existing_item = cart_repository.get_cart_item(db, cart.id, data.product_id)
    new_quantity = data.quantity if not existing_item else existing_item.quantity + data.quantity

    if new_quantity > product.available_pieces:
        raise CartError("Niewystarczająca ilość produktu w magazynie.")

    if existing_item:
        cart_repository.update_cart_item_quantity(db, existing_item, new_quantity)
    else:
        cart_repository.add_cart_item(db, cart.id, data.product_id, data.quantity)

    return get_user_cart(db, user_id)

def update_item_quantity(db: Session, user_id: int, item_id: int, data: CartItemUpdate):
    cart = cart_repository.get_or_create_cart(db, user_id)
    item = cart_repository.get_cart_item_by_id(db, item_id)

    if not item or item.cart_id != cart.id:
        raise CartError("Pozycja nie istnieje w twoim koszyku.")

    if data.quantity > item.product.available_pieces:
        raise CartError("Niewystarczająca ilość produktu w magazynie.")

    cart_repository.update_cart_item_quantity(db, item, data.quantity)
    return get_user_cart(db, user_id)

def remove_item_from_cart(db: Session, user_id: int, item_id: int):
    cart = cart_repository.get_or_create_cart(db, user_id)
    item = cart_repository.get_cart_item_by_id(db, item_id)

    if not item or item.cart_id != cart.id:
        raise CartError("Pozycja nie istnieje w twoim koszyku.")

    cart_repository.delete_cart_item(db, item)