"""SendGrid email client wrapper.

Environment variables required:
* ``SENDGRID_API_KEY`` – API key with Mail Send permission.
* ``SENDGRID_FROM_EMAIL`` – Verified sender address.

Provides a ``send_email`` function that raises on failure.
"""

import os
from typing import Any

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

_API_KEY = os.getenv("SENDGRID_API_KEY")
_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL")

if not _API_KEY or not _FROM_EMAIL:
    raise RuntimeError("SendGrid environment variables SENDGRID_API_KEY and SENDGRID_FROM_EMAIL are required")

_client = SendGridAPIClient(_API_KEY)


def send_email(to: str, subject: str, body: str) -> Any:
    """Send an email via SendGrid.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Plain‑text email body.
    Returns:
        SendGrid response object.
    Raises:
        RuntimeError: If SendGrid returns a non‑2xx status.
    """
    message = Mail(from_email=_FROM_EMAIL, to_emails=to, subject=subject, plain_text_content=body)
    try:
        response = _client.send(message)
        if 200 <= response.status_code < 300:
            return response
        else:
            raise RuntimeError(
                f"SendGrid returned status {response.status_code}: {response.body}"
            )
    except Exception as exc:
        raise RuntimeError(f"Failed to send email via SendGrid: {exc}") from exc
