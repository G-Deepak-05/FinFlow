import logging

logger = logging.getLogger(__name__)

def send_sms(to_number: str, message: str) -> None:
    """Mock SMS sender.

    In a real deployment you could integrate an open‑source SMS gateway such as
    :code:`gammu` or use a third‑party API, but for the purposes of this project
    we simply log the message. This keeps the service completely free and
    self‑contained.
    """
    logger.info("SMS sent to %s: %s", to_number, message)
    # No external network call – suitable for CI/CD and offline testing.
