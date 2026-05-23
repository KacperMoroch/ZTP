from sqlalchemy.orm import Session
from app.identity.model.user_orm import UserORM
from app.identity.model.user_session_orm import UserSessionORM

def create_user(db: Session, user: UserORM) -> UserORM:
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_email(db: Session, email: str) -> UserORM | None:
    return db.query(UserORM).filter(UserORM.email == email).first()

def get_user_by_id(db: Session, user_id: int) -> UserORM | None:
    return db.query(UserORM).filter(UserORM.id == user_id).first()

def create_session(db: Session, session: UserSessionORM) -> UserSessionORM:
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

def get_session_by_token(db: Session, session_token: str) -> UserSessionORM | None:
    return db.query(UserSessionORM).filter(UserSessionORM.session_token == session_token).first()

def delete_session_by_id(db: Session, session_id: int) -> None:
    db.query(UserSessionORM).filter(UserSessionORM.id == session_id).delete()
    db.commit()

def delete_session_by_token(db: Session, session_token: str) -> None:
    db.query(UserSessionORM).filter(UserSessionORM.session_token == session_token).delete()
    db.commit()

def update_session_last_used(db: Session, session: UserSessionORM) -> None:
    db.commit()
    db.refresh(session)