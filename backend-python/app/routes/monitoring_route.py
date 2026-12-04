"""
Monitoring API endpoints for admin dashboard
Provides conversation tracking and analytics
"""

from fastapi import APIRouter, HTTPException, Query
from app.database import (
    get_all_conversations,
    get_conversation_detail,
    get_stats,
    get_product_interests
)
from app.product_detector import get_product_display_name

router = APIRouter()

@router.get("/monitoring/conversations")
async def list_conversations(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: str = Query(None)
):
    """
    Get list of all conversations with pagination
    
    Query Parameters:
        - limit: Number of conversations per page (default: 50, max: 100)
        - offset: Pagination offset (default: 0)
        - status: Filter by status (optional): 'active', 'completed', 'abandoned'
    
    Returns:
        List of conversations with basic info
    """
    try:
        result = get_all_conversations(limit=limit, offset=offset)
        
        # Format for display
        for conv in result['conversations']:
            # Add product display names
            if conv.get('products'):
                conv['product_names'] = [
                    get_product_display_name(p) for p in conv['products']
                ]
        
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching conversations: {str(e)}")

@router.get("/monitoring/conversations/{session_id}")
async def get_conversation(session_id: str):
    """
    Get full conversation details with all messages
    
    Path Parameters:
        - session_id: UUID of the conversation session
    
    Returns:
        Complete conversation with all messages and detected products
    """
    try:
        data = get_conversation_detail(session_id)
        
        if not data:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Format messages with product names
        for msg in data['messages']:
            if msg.get('detected_products'):
                msg['product_names'] = [
                    get_product_display_name(p) for p in msg['detected_products']
                ]
        
        return {
            "success": True,
            "data": data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching conversation: {str(e)}")

@router.get("/monitoring/stats")
async def get_statistics():
    """
    Get overall chatbot statistics
    
    Returns:
        - Total conversations (all time)
        - Conversations today
        - Conversations this week
        - Total messages
        - Messages today
        - Active conversations (last 24h)
        - Top 5 products by mentions
    """
    try:
        stats = get_stats()
        
        # Format top products with display names
        for product in stats.get('top_products', []):
            product['display_name'] = get_product_display_name(product['product'])
        
        return {
            "success": True,
            "data": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stats: {str(e)}")

@router.get("/monitoring/products")
async def get_products():
    """
    Get product interest statistics
    
    Returns:
        List of products with:
        - Total mentions
        - Interested customers (unique sessions)
        - Price inquiry count
        - Benefit inquiry count
        - Purchase inquiry count
        - Availability inquiry count
    """
    try:
        products = get_product_interests()
        
        # Add display names
        for product in products:
            product['display_name'] = get_product_display_name(product['product_name'])
        
        return {
            "success": True,
            "data": products,
            "total": len(products)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching product interests: {str(e)}")

@router.get("/monitoring/products/{product_id}/sessions")
async def get_product_sessions(product_id: str):
    """
    Get all conversation sessions where a specific product was discussed
    
    Path Parameters:
        - product_id: Product identifier (e.g., 'kesar-honey')
    
    Returns:
        List of sessions with product mentions
    """
    try:
        import sqlite3
        from pathlib import Path
        
        db_file = Path(__file__).parent.parent.parent / "chatbot_conversations.db"
        conn = sqlite3.connect(str(db_file))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Find messages mentioning this product
        cursor.execute("""
            SELECT DISTINCT m.session_id, m.created_at, m.query_type, m.message,
                   c.context, c.total_messages
            FROM messages m
            JOIN conversations c ON m.session_id = c.session_id
            WHERE m.detected_products LIKE ?
            ORDER BY m.created_at DESC
        """, (f'%{product_id}%',))
        
        sessions = []
        for row in cursor.fetchall():
            sessions.append(dict(row))
        
        conn.close()
        
        return {
            "success": True,
            "product_id": product_id,
            "product_name": get_product_display_name(product_id),
            "sessions": sessions,
            "total": len(sessions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching product sessions: {str(e)}")

@router.get("/monitoring/analytics/daily")
async def get_daily_analytics(days: int = Query(7, ge=1, le=30)):
    """
    Get daily conversation analytics for the last N days
    
    Query Parameters:
        - days: Number of days to include (default: 7, max: 30)
    
    Returns:
        Daily breakdown of conversations and messages
    """
    try:
        import sqlite3
        from pathlib import Path
        
        db_file = Path(__file__).parent.parent.parent / "chatbot_conversations.db"
        conn = sqlite3.connect(str(db_file))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Daily conversations
        cursor.execute("""
            SELECT DATE(first_message_at) as date,
                   COUNT(*) as conversations,
                   SUM(total_messages) as messages
            FROM conversations
            WHERE DATE(first_message_at) >= DATE('now', ? || ' days')
            GROUP BY DATE(first_message_at)
            ORDER BY date DESC
        """, (f'-{days}',))
        
        daily_data = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return {
            "success": True,
            "days": days,
            "data": daily_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching daily analytics: {str(e)}")

@router.get("/monitoring/health")
async def monitoring_health():
    """Health check for monitoring system"""
    try:
        # Try to query database
        stats = get_stats()
        return {
            "status": "ok",
            "database": "connected",
            "total_conversations": stats.get('total_conversations', 0)
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "error",
            "error": str(e)
        }
