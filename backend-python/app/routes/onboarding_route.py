import os
import re
from typing import Optional
from urllib.parse import urlparse

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel

from app import database
from app.rate_limiter import limiter


router = APIRouter(prefix="/onboarding", tags=["onboarding"])

ASK_NAME = "ASK_NAME"
ASK_MOBILE = "ASK_MOBILE"
ASK_EMAIL = "ASK_EMAIL"
COMPLETED = "COMPLETED"

_SESSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{32,128}$")
_EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$", re.UNICODE)


class OnboardingStartRequest(BaseModel):
    session_id: str


class OnboardingStepRequest(BaseModel):
    session_id: str
    value: str


def _prompt_for(visitor: dict) -> str:
    state = visitor["onboarding_status"]
    if state == ASK_NAME:
        return "Hello! Welcome to Spreading Smiles & OJAS. Before we begin, may I know your name?"
    if state == ASK_MOBILE:
        first_name = (visitor.get("name") or "").strip().split()[0]
        return f"Nice to meet you, {first_name}! Please enter your mobile number."
    if state == ASK_EMAIL:
        first_name = (visitor.get("name") or "").strip().split()[0]
        return f"Thank you, {first_name}! Could you please share your email address?"
    first_name = (visitor.get("name") or "").strip().split()[0]
    return f"Thank you, {first_name}! Your details have been saved successfully. How can I assist you today?"


def _website_origin(request: Request) -> str:
    candidate = request.headers.get("origin") or request.headers.get("referer") or ""
    parsed = urlparse(candidate)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return "unknown"
    host = parsed.hostname.lower()
    if ":" in host:
        host = f"[{host}]"
    try:
        port = parsed.port
    except ValueError:
        return "unknown"
    default_port = 443 if parsed.scheme == "https" else 80
    suffix = f":{port}" if port and port != default_port else ""
    return f"{parsed.scheme}://{host}{suffix}"


def _normalize_session_id(session_id: Optional[str]) -> Optional[str]:
    if session_id is None:
        return None
    if not _SESSION_ID_PATTERN.fullmatch(session_id):
        raise HTTPException(status_code=400, detail="Invalid session identifier.")
    return session_id


def _clean_name(value: str) -> Optional[str]:
    name = " ".join((value or "").split())
    if not name or len(name) > 100 or not any(character.isalpha() for character in name):
        return None
    return name


def _normalize_mobile(value: str) -> Optional[str]:
    raw = (value or "").strip()
    if not raw or not re.fullmatch(r"[+0-9().\s-]+", raw):
        return None
    if raw.count("+") > 1 or ("+" in raw and not raw.startswith("+")):
        return None

    has_international_prefix = raw.startswith("+") or raw.startswith("00")
    digits = re.sub(r"\D", "", raw)
    if raw.startswith("00"):
        digits = digits[2:]
    if not 7 <= len(digits) <= 15 or len(set(digits)) == 1:
        return None

    if has_international_prefix:
        if digits.startswith("91") and len(digits) == 12 and digits[2] not in "6789":
            return None
        return f"+{digits}"

    default_country_code = os.getenv("DEFAULT_PHONE_COUNTRY_CODE", "91").strip()
    default_country_code = re.sub(r"\D", "", default_country_code)
    if not default_country_code or len(default_country_code) > 3 or default_country_code.startswith("0"):
        default_country_code = "91"

    if len(digits) == 10:
        if default_country_code == "91" and digits[0] not in "6789":
            return None
        return f"+{default_country_code}{digits}"
    if len(digits) == 11 and digits.startswith("0"):
        national_number = digits[1:]
        if default_country_code == "91" and national_number[0] not in "6789":
            return None
        return f"+{default_country_code}{national_number}"
    if digits.startswith(default_country_code) and len(digits) > len(default_country_code):
        if default_country_code == "91" and len(digits) == 12 and digits[2] not in "6789":
            return None
        return f"+{digits}"

    # International local formats can be valid without a country code. Keep
    # the digits only when their country context cannot be inferred safely.
    return digits


def _clean_email(value: str) -> Optional[str]:
    email = (value or "").strip().lower()
    if len(email) > 254 or not _EMAIL_PATTERN.fullmatch(email):
        return None
    local, domain = email.rsplit("@", 1)
    if len(local) > 64 or domain.startswith(".") or domain.endswith(".") or ".." in domain:
        return None
    return email


def _status_response(visitor: dict) -> dict:
    return {
        "session_id": visitor["session_id"],
        "onboarding_status": visitor["onboarding_status"],
        "prompt": _prompt_for(visitor),
    }


@router.post("/start")
@limiter.limit("20/minute")
async def start_onboarding(request: Request, payload: OnboardingStartRequest):
    session_id = _normalize_session_id(payload.session_id)
    visitor = database.create_or_get_session(session_id, _website_origin(request))
    return _status_response(visitor)


@router.get("/status")
@limiter.limit("60/minute")
async def onboarding_status(
    request: Request,
    session_id: Optional[str] = Header(default=None, alias="X-Chat-Session-ID"),
):
    session_id = _normalize_session_id(session_id)
    if not session_id:
        raise HTTPException(status_code=400, detail="Session identifier is required.")
    visitor = database.get_session(session_id, touch=True)
    if not visitor:
        raise HTTPException(status_code=404, detail="Session not found.")
    return _status_response(visitor)


@router.post("/step")
@limiter.limit("60/minute")
async def onboarding_step(request: Request, payload: OnboardingStepRequest):
    session_id = _normalize_session_id(payload.session_id)
    visitor = database.get_session(session_id)
    if not visitor:
        raise HTTPException(status_code=404, detail="Session not found.")

    state = visitor["onboarding_status"]
    if state == COMPLETED:
        return {
            "accepted": True,
            "onboarding_status": COMPLETED,
            "message": _prompt_for(visitor),
        }

    if state == ASK_NAME:
        name = _clean_name(payload.value)
        if not name:
            return {
                "accepted": False,
                "onboarding_status": ASK_NAME,
                "message": "Please enter your name using at least one letter.",
            }
        changed = database.update_onboarding_step(session_id, ASK_NAME, "name", name, ASK_MOBILE)
    elif state == ASK_MOBILE:
        mobile_number = _normalize_mobile(payload.value)
        if not mobile_number:
            return {
                "accepted": False,
                "onboarding_status": ASK_MOBILE,
                "message": "Please enter a valid mobile number, including your country code if applicable.",
            }
        changed = database.update_onboarding_step(
            session_id, ASK_MOBILE, "mobile_number", mobile_number, ASK_EMAIL
        )
    else:
        email = _clean_email(payload.value)
        if not email:
            return {
                "accepted": False,
                "onboarding_status": ASK_EMAIL,
                "message": "Please enter a valid email address, for example, name@example.com.",
            }
        changed = database.update_onboarding_step(session_id, ASK_EMAIL, "email", email, COMPLETED)

    updated = database.get_session(session_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Session not found.")
    # If another request advanced the session first, return the persisted state
    # instead of overwriting it or falsely claiming that this input was stored.
    return {
        "accepted": bool(changed) or updated["onboarding_status"] == COMPLETED,
        "onboarding_status": updated["onboarding_status"],
        "message": _prompt_for(updated),
    }
