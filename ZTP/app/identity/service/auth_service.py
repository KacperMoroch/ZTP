import secrets
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.identity.model.user_orm import UserORM
from app.identity.model.user_session_orm import UserSessionORM
from app.identity.model.auth_schema import RegisterRequest
from app.identity.data.user_repository import (
    create_user, get_user_by_email, get_user_by_id,
    create_session, get_session_by_token, delete_session_by_id,
    delete_session_by_token, update_session_last_used
)
from app.identity.service.password_hasher import hash_password, verify_password
from app.identity.service.auth_validators import validate_registration_data, ValidationError

SESSION_MAX_AGE_SECONDS = 1800

class AuthenticationError(Exception):
    pass

class AuthorizationError(Exception):
    pass

def register_user(db: Session, data: RegisterRequest) -> UserORM:
    validate_registration_data(data, db)

    if get_user_by_email(db, data.email) is not None:
        raise ValidationError("Konto z podanym adresem email już istnieje.")

    new_user = UserORM(
        email=data.email,
        password_hash=hash_password(data.password),
        first_name=data.first_name,
        last_name=data.last_name
    )
    return create_user(db, new_user)

def login_user(db: Session, email: str, password: str) -> tuple[UserORM, str]:
    user = get_user_by_email(db, email)
    if user is None:
        raise AuthenticationError("Nieprawidłowy email lub hasło.")

    if not verify_password(password, user.password_hash):
        raise AuthenticationError("Nieprawidłowy email lub hasło.")

    if not user.is_active:
        raise AuthorizationError("Konto jest nieaktywne.")

    session_token = secrets.token_urlsafe(32)
    new_session = UserSessionORM(
        user_id=user.id,
        session_token=session_token,
        last_used_at=datetime.now()
    )
    create_session(db, new_session)
    
    return user, session_token

def is_session_expired(last_used_at: datetime) -> bool:
    return datetime.now() - last_used_at > timedelta(seconds=SESSION_MAX_AGE_SECONDS)

def get_current_user(db: Session, session_token: str) -> UserORM:
    session = get_session_by_token(db, session_token)
    if session is None:
        raise AuthorizationError("Brak aktywnej sesji.")

    if is_session_expired(session.last_used_at):
        delete_session_by_id(db, session.id)
        raise AuthorizationError("Sesja wygasła.")

    user = get_user_by_id(db, session.user_id)
    if user is None or not user.is_active:
        delete_session_by_id(db, session.id)
        raise AuthorizationError("Użytkownik nie istnieje lub jest nieaktywny.")

    session.last_used_at = datetime.now()
    update_session_last_used(db, session)
    
    return user

def logout_user(db: Session, session_token: str) -> None:
    delete_session_by_token(db, session_token)