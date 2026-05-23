from app.REST.data.product_repository import get_product_by_name
from app.REST.data.category_repository import get_category_by_id
from app.REST.data.forbidden_name_repository import get_forbidden_names

class ValidationError(Exception):
    pass

class ConflictError(Exception):
    pass

class ResourceNotFoundError(Exception):
    pass

def validate_product_name_length(name: str):
    if not (3 <= len(name) <= 20):
        raise ValidationError("Nazwa produktu musi mieć długość od 3 do 20 znaków.")

def validate_product_name_alphanumeric(name: str):
    if not all(c.isalnum() or c.isspace() for c in name):
        raise ValidationError("Nazwa produktu może zawierać wyłącznie litery, cyfry i spacje.")

def validate_product_name_unique(db, name: str, current_product_id=None):
    existing = get_product_by_name(db, name)
    if existing:
        if current_product_id is None or existing.id != current_product_id:
            raise ConflictError("Produkt o takiej nazwie już istnieje.")

def validate_category_exists(db, category_id: int):
    category = get_category_by_id(db, category_id)
    if category is None:
        raise ResourceNotFoundError("Wskazana kategoria nie istnieje.")
    return category

def validate_available_pieces_non_negative(available_pieces: int):
    if available_pieces < 0:
        raise ValidationError("Ilość dostępnych sztuk nie może być ujemna.")

def validate_price_range(category, price: float):
    if price < category.min_price or price > category.max_price:
        raise ValidationError(f"Cena wykracza poza zakres dopuszczalny dla tej kategorii ({category.min_price} - {category.max_price}).")

def validate_name_forbidden_phrases(db, name: str):
    forbidden_names = get_forbidden_names(db)
    name_lower = name.lower()
    for forbidden in forbidden_names:
        if forbidden.name.lower() in name_lower:
            raise ValidationError(f"Nazwa produktu zawiera zakazane słowo: '{forbidden.name}'.")