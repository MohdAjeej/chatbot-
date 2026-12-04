from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional, Dict
import uuid

from app.chat.chat_controller import handle_chat_message
from app.rate_limiter import limiter
from app.database import save_conversation
from app.product_detector import detect_products_and_intent

router = APIRouter()


class HistoryItem(BaseModel):
    role: str
    content: str = ""


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[HistoryItem]] = None
    context: Optional[str] = None  # "dental", "wellness", or None for "both"
    session_id: Optional[str] = None  # ⭐ NEW: Optional session ID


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
    
    # ⭐ NEW: Generate or use existing session ID
    session_id = payload.session_id or str(uuid.uuid4())
    
    # Get visitor IP
    visitor_ip = request.client.host if request.client else None

    try:
        # Get chatbot response
        result = await handle_chat_message(message, history, context_filter)
        bot_reply = result.get("reply", "")
        
        # ⭐ NEW: Detect product interests and intent
        detection = detect_products_and_intent(message, bot_reply)
        
        # ⭐ NEW: Save conversation to database (async, don't block response)
        try:
            save_conversation(
                session_id=session_id,
                user_message=message,
                bot_reply=bot_reply,
                detected_products=detection,
                context=context_filter,
                visitor_ip=visitor_ip
            )
        except Exception as db_error:
            # Log error but don't fail the request
            print(f"⚠️ Failed to save conversation: {db_error}")
        
        # Return response with session_id
        return {
            **result,
            "session_id": session_id,  # ⭐ NEW: Include session ID in response
            "detected_products": detection.get("products", [])  # ⭐ NEW: Optional for debugging
        }
        
    except Exception as exc:
        print(f"Chat error: {exc}")
        raise HTTPException(
            status_code=500, detail="Something went wrong. Please try again."
        )
