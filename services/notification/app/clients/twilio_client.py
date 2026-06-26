"""Twilio SMS client wrapper.

The client reads its configuration from environment variables:

* ``TWILIO_ACCOUNT_SID`` – Twilio account identifier
* ``TWILIO_AUTH_TOKEN`` – Auth token for the account
* ``TWILIO_FROM`` – The registered "From" phone number (E.164 format)

It exposes a single ``send_sms`` function that raises an exception on HTTP errors.
"""

import os
from typing import Any

from twilio.rest import Client as TwilioClient

# Load configuration from environment (set via Docker/K8s secrets)
_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
_FROM_NUMBER = os.getenv("TWILIO_FROM")

if not all([_ACCOUNT_SID, _AUTH_TOKEN, _FROM_NUMBER]):
    raise RuntimeError(
        "Twilio environment variables (TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM) are required"
    )

_client = TwilioClient(_ACCOUNT_SID, _AUTH_TOKEN)


def send_sms(to: str, body: str) -> Any:
    """Send an SMS via Twilio.

    Args:
        to: Destination phone number in E.164 format (e.g. ``+15551234567``).
        body: Plain‑text message body.
    Returns:
        The Twilio ``Message`` instance.
    Raises:
        RuntimeError: If Twilio returns a non‑2xx response.
    """
    try:
        message = _client.messages.create(to=to, from_=_FROM_NUMBER, body=body)
        return message
    except Exception as exc:
        # Re‑raise as a generic runtime error to keep the service independent of Twilio internals.
        raise RuntimeError(f"Failed to send SMS via Twilio: {exc}") from exc
