import os
import logging
import smtplib
from email.message import EmailMessage

logger = logging.getLogger(__name__)

SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))  # default to local dev mail server
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

def send_email(to_address: str, subject: str, body: str) -> None:
    """Send an email using SMTP.

    This implementation uses the standard library ``smtplib`` which works with any
    SMTP server. In a development environment you can run a dummy server with
    ``python -m smtpd -c DebuggingServer -n localhost:1025`` to see the raw MIME
    message printed to the console.
    """
    msg = EmailMessage()
    msg["From"] = SMTP_USER or "no-reply@finflow.local"
    msg["To"] = to_address
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as client:
            if SMTP_USER and SMTP_PASSWORD:
                client.starttls()
                client.login(SMTP_USER, SMTP_PASSWORD)
            client.send_message(msg)
        logger.info("Email sent to %s via %s:%s", to_address, SMTP_HOST, SMTP_PORT)
    except Exception as exc:
        logger.error("Failed to send email to %s: %s", to_address, exc)
        # In production you would push the failed message to a dead‑letter queue
        raise
