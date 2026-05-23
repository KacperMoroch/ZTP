from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select

from app.REST.model.product_orm import ProductORM
from app.REST.data.database import Base, engine

def create_tables():
    Base.metadata.create_all(engine)

def get_all_products(db: Session):
    query = select(ProductORM).options(joinedload(ProductORM.category))
    result = db.execute(query)
    return result.scalars().all()

def get_product_by_id(db: Session, product_id: int):
    query = (
        select(ProductORM)
        .where(ProductORM.id == product_id)
        .options(joinedload(ProductORM.category))
    )
    result = db.execute(query)
    return result.scalars().first()


def get_product_by_name(db: Session, name: str):
    """Pobiera produkt po nazwie (używane do sprawdzania unikalności)"""
    query = select(ProductORM).where(ProductORM.name == name)
    result = db.execute(query)
    return result.scalars().first()

def add_product(db: Session, product: ProductORM):
    """Dodaje nowy produkt do bazy (POST)"""
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

def save_product(db: Session, product: ProductORM):
    """Zapisuje zmiany w istniejącym produkcie (PUT/PATCH)"""
    db.commit()
    db.refresh(product)
    return product

def delete_product(db: Session, product: ProductORM):
    """Usuwa produkt z bazy (DELETE)"""
    db.delete(product)
    db.commit()