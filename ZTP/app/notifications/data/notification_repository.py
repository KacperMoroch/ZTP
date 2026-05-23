from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.notifications.model.notification_orm import NotificationORM
from app.notifications.model.notification_status import NotificationStatus

def add_notification(db: Session, notification: NotificationORM) -> NotificationORM:
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification

def get_all_notifications(db: Session):
    return db.query(NotificationORM).all()

def get_notification_by_id(db: Session, notification_id: int):
    return db.query(NotificationORM).filter(NotificationORM.id == notification_id).first()

def update_status(db: Session, notification: NotificationORM, new_status: str):
    notification.status = new_status
    db.commit()
    db.refresh(notification)
    return notification

def get_ready_notifications(db: Session) -> list[NotificationORM]:
    now_utc = datetime.now(timezone.utc)
    return (
        db.query(NotificationORM)
        .filter(NotificationORM.status == NotificationStatus.PENDING.value)
        .filter(NotificationORM.scheduled_at <= now_utc)
        .order_by(NotificationORM.scheduled_at.asc())
        .all()
    )

def save_notification(db: Session, notification: NotificationORM) -> NotificationORM:
    db.commit()
    db.refresh(notification)
    return notification

def count_notifications_by_status(db: Session, status_value: str) -> int:
    return (
        db.query(NotificationORM)
        .filter(NotificationORM.status == status_value)
        .count()
    )

def count_notifications_by_status_and_channel(
    db: Session,
    status_value: str,
    channel_value: str,
) -> int:
    return (
        db.query(NotificationORM)
        .filter(NotificationORM.status == status_value)
        .filter(NotificationORM.channel == channel_value)
        .count()
    )