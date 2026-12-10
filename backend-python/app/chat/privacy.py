"""Helpers that keep contact details out of prompts sent to the LLM."""

import re


_EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE
)
_PHONE_PATTERN = re.compile(r"(?<!\w)\+?\d[\d\s().-]{5,}\d(?!\w)")


def redact_contact_info(text: str) -> str:
    """Replace likely email addresses and phone numbers before LLM use/logging."""
    without_emails = _EMAIL_PATTERN.sub("[email removed]", text or "")
    return _PHONE_PATTERN.sub("[phone number removed]", without_emails)
