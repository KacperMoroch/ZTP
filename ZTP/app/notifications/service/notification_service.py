from sqlalchemy.orm import Session
from app.notifications.model.notification_schema import NotificationCreate
from app.notifications.model.notification_orm import NotificationORM
from app.notifications.model.notification_status import NotificationStatus
from app.notifications.service.notification_dispatcher import dispatch_notification
from app.notifications.data import notification_repository
from app.notifications.service.notification_state_machine import can_transition
from .notification_validators import (
    validate_content, validate_recipient, validate_timezone, validate_scheduled_at, convert_to_utc
)
from app.notifications.data.notification_repository import add_notification
from fastapi import HTTPException
import secrets

def generate_idempotency_key() -> str:
    return f"notif_{secrets.token_urlsafe(24)}"

def create_notification(db: Session, notification_data: NotificationCreate) -> NotificationORM:
    validate_content(notification_data.content)
    validate_recipient(notification_data.recipient)
    validate_timezone(notification_data.timezone)
    validate_scheduled_at(notification_data.scheduled_at, notification_data.timezone)

    scheduled_at_utc = convert_to_utc(notification_data.scheduled_at, notification_data.timezone)
    
    notification = NotificationORM(
            content=notification_data.content,
            channel=notification_data.channel.value,
            recipient=notification_data.recipient,
            scheduled_at=scheduled_at_utc.replace(tzinfo=None),
            timezone=notification_data.timezone,
            status=NotificationStatus.PENDING.value,
            idempotency_key=generate_idempotency_key(),
        )

    return add_notification(db, notification)

def get_all_notifications(db: Session):
    return notification_repository.get_all_notifications(db)

def get_notification_by_id(db: Session, notification_id: int):
    notification = notification_repository.get_notification_by_id(db, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Powiadomienie o podanym ID nie istnieje.")
    return notification

def update_notification_status(db: Session, notification_id: int, new_status_str: str):
    notification = get_notification_by_id(db, notification_id)

    try:
        current_status_enum = NotificationStatus(notification.status)
        new_status_enum = NotificationStatus(new_status_str)
    except ValueError:
        raise HTTPException(status_code=422, detail=f"Nieznany status powiadomienia: {new_status_str}")

    if not can_transition(current_status_enum, new_status_enum):
        raise HTTPException(
            status_code=422, 
            detail=f"Niedozwolona zmiana statusu z {notification.status} na {new_status_str}"
        )

    return notification_repository.update_status(db, notification, new_status_str)

def execute_notification(db: Session, notification_id: int) -> NotificationORM:
    notification = get_notification_by_id(db, notification_id)
    
    current_status = NotificationStatus(notification.status)

    if current_status != NotificationStatus.PENDING:
        raise ValueError("Wykonać można wyłącznie powiadomienie w statusie PENDING.")

    try:
        dispatch_notification(notification)
        
        notification.status = NotificationStatus.SENT.value
    except Exception as e:
        print(f"Błąd wysyłki: {e}")
        notification.status = NotificationStatus.FAILED.value

    return notification_repository.save_notification(db, notification)