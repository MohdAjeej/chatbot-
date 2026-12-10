import os
import secrets
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app import database
from app.rate_limiter import limiter


router = APIRouter(prefix="/monitoring", tags=["monitoring"])


async def require_monitoring_access(request: Request) -> None:
    expected_token = os.getenv("MONITORING_API_TOKEN", "").strip()
    if not expected_token:
        raise HTTPException(
            status_code=503,
            detail="Monitoring API is disabled until MONITORING_API_TOKEN is configured.",
        )

    authorization = request.headers.get("authorization", "")
    provided_token = request.headers.get("x-monitoring-token", "")
    if authorization.lower().startswith("bearer "):
        provided_token = authorization[7:].strip()
    if not provided_token or not secrets.compare_digest(provided_token, expected_token):
        raise HTTPException(
            status_code=401,
            detail="Valid monitoring credentials are required.",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get("/conversations", dependencies=[Depends(require_monitoring_access)])
@limiter.limit("60/minute")
async def conversations(
    request: Request,
    # New pagination parameters
    page: int = Query(default=1, ge=1, description="Page number"),
    limit: int = Query(default=20, ge=10, le=100, description="Items per page"),
    per_page: int = Query(default=None, ge=10, le=100, description="Alias for limit"),
    # Filtering parameters
    search: Optional[str] = Query(default=None, description="Search by name, email, phone or session ID"),
    status: Optional[str] = Query(default=None, description="Filter by status: active, inactive, completed, incomplete"),
    source: Optional[str] = Query(default=None, description="Filter by source website"),
    start_date: Optional[str] = Query(default=None, description="Filter conversations from this date (ISO format)"),
    end_date: Optional[str] = Query(default=None, description="Filter conversations until this date (ISO format)"),
    # Sorting parameters
    sort_by: str = Query(default="last_activity_at", description="Sort field: last_activity_at, conversation_started_at, name, message_count"),
    sort_order: str = Query(default="desc", description="Sort order: asc or desc"),
    # Legacy parameters for backward compatibility
    offset: int = Query(default=None, ge=0, description="Legacy offset parameter"),
):
    """
    Get paginated list of conversations with filtering and sorting.
    
    Supports both new page-based pagination and legacy offset-based pagination.
    """
    # Use per_page if provided, otherwise use limit
    actual_per_page = per_page if per_page is not None else limit
    
    # If offset is provided, use legacy pagination
    if offset is not None:
        items = database.list_conversations(limit=actual_per_page, offset=offset)
        return {
            "conversations": items,
            "pagination": {"limit": actual_per_page, "offset": offset, "returned": len(items)},
        }
    
    # Use new paginated function
    result = database.list_conversations_paginated(
        page=page,
        per_page=actual_per_page,
        search=search,
        status=status,
        source=source,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    
    return {
        "success": True,
        **result,
    }


@router.get("/stats", dependencies=[Depends(require_monitoring_access)])
@limiter.limit("60/minute")
async def stats(request: Request):
    return {
        "success": True,
        **database.conversation_stats(),
    }


@router.get("/products", dependencies=[Depends(require_monitoring_access)])
@limiter.limit("60/minute")
async def products(request: Request):
    items = database.product_stats()
    return {"products": items, "total_product_interests": sum(item["interest_count"] for item in items)}


@router.get("/conversations/{conversation_id}", dependencies=[Depends(require_monitoring_access)])
@limiter.limit("60/minute")
async def conversation_detail_endpoint(
    request: Request,
    conversation_id: str,
    page: int = Query(default=1, ge=1, description="Page number for messages"),
    limit: int = Query(default=50, ge=10, le=100, description="Messages per page"),
    per_page: int = Query(default=None, ge=10, le=100, description="Alias for limit"),
):
    """
    Get detailed conversation with paginated messages.
    
    Messages are paginated with page 1 containing the latest messages.
    Each page displays messages in chronological order.
    """
    # Use per_page if provided, otherwise use limit
    actual_per_page = per_page if per_page is not None else limit
    
    # Try paginated version first
    detail = database.conversation_detail_paginated(
        session_id=conversation_id,
        page=page,
        per_page=actual_per_page,
    )
    
    if detail is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    
    return {
        "success": True,
        **detail,
    }
