from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional, Dict

from app.chat.chat_controller import handle_chat_message
from app.rate_limiter import limiter

router = APIRouter()


class HistoryItem(BaseModel):
    role: str
    content: str = ""


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[HistoryItem]] = None
    context: Optional[str] = None  # "dental", "wellness", or None for "both"


@router.post("/chat")
@limiter.limit("30/10minutes")
async def chat(request: Request, payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message is required.")

    history = [h.dict() for h in payload.history] if payload.history else []
    
    # Determine context filter
    context_filter = payload.context or "both"
    
    # Validate context
    if context_filter not in ["dental", "wellness", "both"]:
        context_filter = "both"

    try:
        result = await handle_chat_message(message, history, context_filter)
        return result
    except Exception as exc:
        print(f"Chat error: {exc}")
        raise HTTPException(
            status_code=500, detail="Something went wrong. Please try again."
        )
