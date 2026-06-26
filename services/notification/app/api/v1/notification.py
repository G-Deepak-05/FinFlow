from fastapi import APIRouter, BackgroundTasks
import logging
from pydantic import BaseModel, EmailStr

router = APIRouter()

logger = logging.getLogger(__name__)

class EmailNotification(BaseModel):
    to: EmailStr
    subject: str
    body: str

class SMSNotification(BaseModel):
    to: str  # E.164 phone number
    message: str

@router.post("/email", tags=["notification"])
async def send_email(notification: EmailNotification, background_tasks: BackgroundTasks):
    """Queue an email using the email provider (SMTP)."""
    background_tasks.add_task(_send_email, notification)
    return {"status": "queued"}

@router.post("/sms", tags=["notification"])
async def send_sms(notification: SMSNotification, background_tasks: BackgroundTasks):
    """Queue an SMS using the SMS provider (mock)."""
    background_tasks.add_task(_send_sms, notification)
    return {"status": "queued"}

def _send_email(notification: EmailNotification):
    try:
        from app.providers.email import send_email
        send_email(notification.to, notification.subject, notification.body)
        logger.info("Email sent to %s", notification.to)
    except Exception as exc:
        logger.error("Failed to send email: %s", exc)

def _send_sms(notification: SMSNotification):
    try:
        from app.providers.sms import send_sms
        send_sms(notification.to, notification.message)
        logger.info("SMS sent to %s", notification.to)
    except Exception as exc:
        logger.error("Failed to send SMS: %s", exc)
