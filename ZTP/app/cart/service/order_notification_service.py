from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from app.cart.model.order_orm import OrderORM
from app.notifications.model.notification_schema import NotificationCreate
from app.notifications.service.notification_service import create_notification

def create_order_completed_notifications(db: Session, order: OrderORM, user_email: str, notify_email: bool, notify_push: bool) -> None:
    content = (
        f"Zamówienie {order.order_number} zostało zakończone. "
        f"Kwota: {order.total_amount}. "
        f"Status: {order.status}."
    )
    scheduled_at = datetime.now(timezone.utc) + timedelta(seconds=1)

    if notify_email:
        email_notification = NotificationCreate(
            content=content,
            channel="EMAIL",
            recipient=user_email,
            scheduled_at=scheduled_at,
            timezone="UTC",
        )
        create_notification(db=db, notification_data=email_notification)

    if notify_push:
        push_notification = NotificationCreate(
            content=content,
            channel="PUSH",
            recipient="test",
            scheduled_at=scheduled_at,
            timezone="UTC",
        )
        create_notification(db=db, notification_data=push_notification)