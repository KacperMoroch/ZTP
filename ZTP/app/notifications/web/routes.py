from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.REST.data.database import get_db
from app.notifications.model.notification_schema import NotificationCreate, NotificationResponse
from app.notifications.service import notification_service
from fastapi.responses import PlainTextResponse
from app.notifications.model.notification_status import NotificationStatus
from app.notifications.model.notification_channel import NotificationChannel
from app.notifications.data.notification_repository import count_notifications_by_status, count_notifications_by_status_and_channel
from app.notifications.service.notification_worker import process_ready_notifications

class StatusUpdateRequest(BaseModel):
    status: str

router = APIRouter(tags=["Notifications"])

@router.get("/api/v1/notifications", response_model=List[NotificationResponse])
def get_notifications(db: Session = Depends(get_db)):
    return notification_service.get_all_notifications(db)

@router.get("/api/v1/notifications/{id}", response_model=NotificationResponse)
def get_notification_by_id_endpoint(id: int, db: Session = Depends(get_db)):
    return notification_service.get_notification_by_id(db, id)

@router.post("/api/v1/notifications", response_model=NotificationResponse, status_code=201)
def post_notification(payload: NotificationCreate, db: Session = Depends(get_db)):
    try:
        return notification_service.create_notification(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

@router.patch("/api/v1/notifications/{id}/status", response_model=NotificationResponse)
def patch_notification_status_endpoint(
    id: int, 
    payload: StatusUpdateRequest, 
    db: Session = Depends(get_db)
):
    return notification_service.update_notification_status(db, id, payload.status)

@router.post(
    "/api/v1/notifications/{id}/send-now",
    response_model=NotificationResponse,
    status_code=status.HTTP_200_OK,
)
def send_notification_now_endpoint(
    id: int,
    db: Session = Depends(get_db),
):
    try:
        return notification_service.execute_notification(db, id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        )

@router.post(
    "/api/v1/notifications/process-ready",
    status_code=status.HTTP_200_OK,
)
def process_ready_notifications_endpoint(db: Session = Depends(get_db)):
    processed = process_ready_notifications(db)
    return {"processed_count": processed}

@router.get(
    "/metrics",
    status_code=status.HTTP_200_OK,
)
def metrics_endpoint(db: Session = Depends(get_db)):
    sent = count_notifications_by_status(db, NotificationStatus.SENT.value)
    failed = count_notifications_by_status(db, NotificationStatus.FAILED.value)
    pending = count_notifications_by_status(db, NotificationStatus.PENDING.value)
    cancelled = count_notifications_by_status(db, NotificationStatus.CANCELLED.value)

    metrics_text = (
        "# HELP notifications_sent_total Number of sent notifications\n"
        "# TYPE notifications_sent_total gauge\n"
        f"notifications_sent_total {sent}\n"
        "# HELP notifications_failed_total Number of failed notifications\n"
        "# TYPE notifications_failed_total gauge\n"
        f"notifications_failed_total {failed}\n"
        "# HELP notifications_pending_total Number of pending notifications\n"
        "# TYPE notifications_pending_total gauge\n"
        f"notifications_pending_total {pending}\n"
        "# HELP notifications_cancelled_total Number of cancelled notifications\n"
        "# TYPE notifications_cancelled_total gauge\n"
        f"notifications_cancelled_total {cancelled}\n"
        "# HELP notifications_by_channel Number of notifications by status and channel\n"
        "# TYPE notifications_by_channel gauge\n"
    )

    for status_value in NotificationStatus:
        for channel_value in NotificationChannel:
            value = count_notifications_by_status_and_channel(
                db,
                status_value.value,
                channel_value.value,
            )
            metrics_text += (
                f'notifications_by_channel{{status="{status_value.value}",channel="{channel_value.value}"}} {value}\n'
            )

    return PlainTextResponse(metrics_text)