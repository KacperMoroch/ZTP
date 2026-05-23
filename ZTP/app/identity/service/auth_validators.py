import re
from sqlalchemy import select
from app.identity.model.user_orm import UserORM as User

class ValidationError(ValueError):
    pass

SPECIAL_CHARACTER_PATTERN = re.compile(r"[!@#$%^&*()_\-+=\[{\]};:'\",<.>/?\\|`~]")
UPPERCASE_PATTERN = re.compile(r"[A-Z]")
DIGIT_PATTERN = re.compile(r"\d")
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

def validate_password_strength(password: str):
    if len(password) < 8:
        raise ValidationError("Hasło musi mieć co najmniej 8 znaków.")

    if UPPERCASE_PATTERN.search(password) is None:
        raise ValidationError("Hasło musi zawierać co najmniej jedną wielką literę.")

    if DIGIT_PATTERN.search(password) is None:
        raise ValidationError("Hasło musi zawierać co najmniej jedną cyfrę.")

    if SPECIAL_CHARACTER_PATTERN.search(password) is None:
        raise ValidationError("Hasło musi zawierać co najmniej jeden znak specjalny.")

def validate_passwords_match(password: str, confirm_password: str):
    if password != confirm_password:
        raise ValidationError("Hasło i jego potwierdzenie nie są identyczne.")

def validate_email_format(email: str):
    if not EMAIL_PATTERN.match(email):
        raise ValidationError("Podany adres email ma niepoprawny format.")

def validate_name_length(first_name: str, last_name: str):
    first_name = first_name.strip()
    last_name = last_name.strip()
    
    if not (2 <= len(first_name) <= 50):
        raise ValidationError("Imię musi mieć od 2 do 50 znaków.")
        
    if not (2 <= len(last_name) <= 50):
        raise ValidationError("Nazwisko musi mieć od 2 do 50 znaków.")
    
def validate_email_uniqueness(email: str, db_session):
    stmt = select(User).where(User.email == email)
    existing_user = db_session.execute(stmt).scalar_one_or_none()
    if existing_user:
        raise ValidationError("Konto z podanym adresem email już istnieje.")

def validate_registration_data(data, db_session):
    validate_email_format(data.email)
    validate_email_uniqueness(data.email, db_session)
    validate_password_strength(data.password)
    validate_passwords_match(data.password, data.password_confirmation)
    validate_name_length(data.first_name, data.last_name)