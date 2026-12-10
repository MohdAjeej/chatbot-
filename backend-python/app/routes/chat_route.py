from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional, Literal

from app import database
from app.chat.chat_controller import handle_chat_message
from app.chat.privacy import redact_contact_info
from app.rate_limiter import limiter

router = APIRouter()


class HistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str = ""


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[HistoryItem]] = None
    session_id: Optional[str] = None


@router.post("/chat")
@limiter.limit("30/10minutes")
async def chat(request: Request, payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message is required.")

    if not payload.session_id:
        raise HTTPException(
            status_code=428,
            detail="Please complete onboarding before chatting.",
        )
    visitor = database.get_session(payload.session_id)
    if not visitor:
        raise HTTPException(status_code=404, detail="Session not found. Please restart the chat.")
    if visitor["onboarding_status"] != "COMPLETED":
        raise HTTPException(
            status_code=428,
            detail="Please complete onboarding before chatting.",
        )

    # Contact details are collected separately and must never be sent to Groq,
    # even if a direct API caller places them in a message or supplied history.
    safe_message = redact_contact_info(message)
    history = [
        {"role": item.role, "content": redact_contact_info(item.content)}
        for item in (payload.history or [])[-10:]
    ]

    try:
        result = await handle_chat_message(safe_message, history)
        product_interests = result.pop("matched_topics", [])
        if not database.save_chat_turn(
            payload.session_id,
            safe_message,
            result.get("reply", ""),
            product_interests,
        ):
            raise HTTPException(status_code=428, detail="Please complete onboarding before chatting.")
        return result
    except HTTPException:
        raise
    except Exception:
        # Do not include message, contact information, or exception details in logs.
        print("Chat request failed.")
        raise HTTPException(
            status_code=500, detail="Something went wrong. Please try again."
        )
