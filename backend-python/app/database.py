"""SQLite persistence for visitor onboarding and conversations.

Schema creation is additive and uses CREATE TABLE IF NOT EXISTS, so starting
the service never deletes or rewrites existing files or knowledge-base data.
"""

import os
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, Optional


DEFAULT_DATABASE_PATH = Path(__file__).parent / "data" / "chatbot.sqlite3"
_configured_database_path = os.getenv("DATABASE_PATH", "").strip()
DATABASE_PATH = Path(_configured_database_path) if _configured_database_path else DEFAULT_DATABASE_PATH


class _ClosingSQLiteConnection(sqlite3.Connection):
    """Commit or roll back a context-managed connection, then release its file."""

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(
        DATABASE_PATH, timeout=10, factory=_ClosingSQLiteConnection
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")
    return connection


def initialize_database() -> None:
    """Create the new lead/conversation tables without touching other data."""
    with _connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS visitors (
                visitor_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL UNIQUE,
                name TEXT,
                mobile_number TEXT,
                email TEXT,
                onboarding_status TEXT NOT NULL DEFAULT 'ASK_NAME'
                    CHECK (onboarding_status IN ('ASK_NAME', 'ASK_MOBILE', 'ASK_EMAIL', 'COMPLETED')),
                source_website TEXT NOT NULL DEFAULT 'unknown',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                conversation_started_at TEXT NOT NULL,
                last_activity_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS conversation_messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                visitor_id TEXT NOT NULL REFERENCES visitors(visitor_id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS product_interests (
                visitor_id TEXT NOT NULL REFERENCES visitors(visitor_id) ON DELETE CASCADE,
                product_name TEXT NOT NULL,
                interest_count INTEGER NOT NULL DEFAULT 1,
                first_seen_at TEXT NOT NULL,
                last_seen_at TEXT NOT NULL,
                PRIMARY KEY (visitor_id, product_name)
            );

            CREATE INDEX IF NOT EXISTS idx_visitors_status_activity
                ON visitors(onboarding_status, last_activity_at);
            CREATE INDEX IF NOT EXISTS idx_messages_visitor_created
                ON conversation_messages(visitor_id, created_at);
            CREATE INDEX IF NOT EXISTS idx_product_interests_name
                ON product_interests(product_name);
            CREATE INDEX IF NOT EXISTS idx_visitors_last_activity
                ON visitors(last_activity_at DESC);
            CREATE INDEX IF NOT EXISTS idx_visitors_session
                ON visitors(session_id);
            CREATE INDEX IF NOT EXISTS idx_visitors_search
                ON visitors(name, email, mobile_number);
            CREATE INDEX IF NOT EXISTS idx_messages_visitor_id
                ON conversation_messages(visitor_id, message_id);
            """
        )


def create_or_get_session(session_id: Optional[str], source_website: str) -> Dict[str, Any]:
    """Create a session idempotently, or return the existing visitor record."""
    session_id = session_id or secrets.token_urlsafe(32)
    now = _now()
    visitor_id = str(uuid.uuid4())
    initialize_database()
    with _connect() as connection:
        connection.execute(
            """
            INSERT INTO visitors (
                visitor_id, session_id, onboarding_status, source_website,
                created_at, updated_at, conversation_started_at, last_activity_at
            ) VALUES (?, ?, 'ASK_NAME', ?, ?, ?, ?, ?)
            ON CONFLICT(session_id) DO NOTHING
            """,
            (visitor_id, session_id, source_website or "unknown", now, now, now, now),
        )
        connection.execute(
            "UPDATE visitors SET last_activity_at = ? WHERE session_id = ?",
            (now, session_id),
        )
        row = connection.execute(
            "SELECT * FROM visitors WHERE session_id = ?", (session_id,)
        ).fetchone()
        return dict(row)


def get_session(session_id: str, touch: bool = False) -> Optional[Dict[str, Any]]:
    initialize_database()
    with _connect() as connection:
        if touch:
            connection.execute(
                "UPDATE visitors SET last_activity_at = ? WHERE session_id = ?",
                (_now(), session_id),
            )
        row = connection.execute(
            "SELECT * FROM visitors WHERE session_id = ?", (session_id,)
        ).fetchone()
        return dict(row) if row else None


def update_onboarding_step(
    session_id: str,
    expected_status: str,
    field: str,
    value: str,
    next_status: str,
) -> bool:
    """Atomically advance only the expected step; duplicate requests are safe."""
    allowed_fields = {"name", "mobile_number", "email"}
    if field not in allowed_fields:
        raise ValueError("Unsupported onboarding field")
    now = _now()
    initialize_database()
    with _connect() as connection:
        cursor = connection.execute(
            f"""UPDATE visitors
                SET {field} = ?, onboarding_status = ?, updated_at = ?, last_activity_at = ?
                WHERE session_id = ? AND onboarding_status = ?""",
            (value, next_status, now, now, session_id, expected_status),
        )
        return cursor.rowcount == 1


def save_chat_turn(
    session_id: str,
    user_message: str,
    assistant_message: str,
    product_names: Iterable[str],
) -> bool:
    """Persist a completed-session turn and matched product interests."""
    now = _now()
    initialize_database()
    with _connect() as connection:
        connection.execute("BEGIN IMMEDIATE")
        visitor = connection.execute(
            "SELECT visitor_id FROM visitors WHERE session_id = ? AND onboarding_status = 'COMPLETED'",
            (session_id,),
        ).fetchone()
        if not visitor:
            return False

        visitor_id = visitor["visitor_id"]
        connection.executemany(
            "INSERT INTO conversation_messages (visitor_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            [
                (visitor_id, "user", user_message, now),
                (visitor_id, "assistant", assistant_message, now),
            ],
        )
        for product_name in dict.fromkeys(
            name.strip()[:150] for name in product_names if name and name.strip()
        ):
            connection.execute(
                """
                INSERT INTO product_interests (
                    visitor_id, product_name, interest_count, first_seen_at, last_seen_at
                ) VALUES (?, ?, 1, ?, ?)
                ON CONFLICT(visitor_id, product_name) DO UPDATE SET
                    interest_count = interest_count + 1,
                    last_seen_at = excluded.last_seen_at
                """,
                (visitor_id, product_name, now, now),
            )
        connection.execute(
            "UPDATE visitors SET updated_at = ?, last_activity_at = ? WHERE visitor_id = ?",
            (now, now, visitor_id),
        )
        return True


def _product_names(connection: sqlite3.Connection, visitor_id: str) -> list[str]:
    rows = connection.execute(
        "SELECT product_name FROM product_interests WHERE visitor_id = ? ORDER BY last_seen_at DESC",
        (visitor_id,),
    ).fetchall()
    return [row["product_name"] for row in rows]


def list_conversations(limit: int = 50, offset: int = 0) -> list[Dict[str, Any]]:
    """Legacy function for backward compatibility - use list_conversations_paginated instead"""
    initialize_database()
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT v.visitor_id, v.session_id AS conversation_id, v.name, v.mobile_number,
                   v.email, v.source_website, v.onboarding_status,
                   v.conversation_started_at, v.last_activity_at,
                   COUNT(m.message_id) AS message_count
            FROM visitors v
            LEFT JOIN conversation_messages m ON m.visitor_id = v.visitor_id
            GROUP BY v.visitor_id
            ORDER BY v.last_activity_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()
        conversations = []
        for row in rows:
            item = dict(row)
            item["product_interests"] = _product_names(connection, item["visitor_id"])
            conversations.append(item)
        return conversations


def list_conversations_paginated(
    page: int = 1,
    per_page: int = 20,
    search: Optional[str] = None,
    status: Optional[str] = None,
    source: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    sort_by: str = "last_activity_at",
    sort_order: str = "desc",
) -> Dict[str, Any]:
    """
    Get paginated conversations with filtering and sorting.
    Returns conversations with pagination metadata.
    """
    initialize_database()
    
    # Validate and sanitize inputs
    page = max(1, page)
    per_page = min(max(10, per_page), 100)  # Clamp between 10 and 100
    
    # Validate sort_by to prevent SQL injection
    allowed_sort_fields = {
        "last_activity_at": "v.last_activity_at",
        "conversation_started_at": "v.conversation_started_at",
        "name": "v.name",
        "message_count": "message_count",
    }
    sort_field = allowed_sort_fields.get(sort_by, "v.last_activity_at")
    sort_direction = "DESC" if sort_order.lower() == "desc" else "ASC"
    
    # Build WHERE clause
    where_conditions = []
    params = []
    
    if search:
        where_conditions.append(
            "(v.name LIKE ? OR v.email LIKE ? OR v.mobile_number LIKE ? OR v.session_id LIKE ?)"
        )
        search_pattern = f"%{search}%"
        params.extend([search_pattern, search_pattern, search_pattern, search_pattern])
    
    if status:
        if status.lower() == "active":
            # Active = completed onboarding and has messages in last 30 minutes
            where_conditions.append(
                "v.onboarding_status = 'COMPLETED' AND v.last_activity_at >= datetime('now', '-30 minutes')"
            )
        elif status.lower() == "inactive":
            where_conditions.append(
                "v.onboarding_status != 'COMPLETED' OR v.last_activity_at < datetime('now', '-30 minutes')"
            )
        elif status.lower() == "completed":
            where_conditions.append("v.onboarding_status = 'COMPLETED'")
        elif status.lower() == "incomplete":
            where_conditions.append("v.onboarding_status != 'COMPLETED'")
    
    if source:
        where_conditions.append("v.source_website LIKE ?")
        params.append(f"%{source}%")
    
    if start_date:
        where_conditions.append("v.conversation_started_at >= ?")
        params.append(start_date)
    
    if end_date:
        where_conditions.append("v.conversation_started_at <= ?")
        params.append(end_date)
    
    where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
    
    with _connect() as connection:
        # Get total count
        count_query = f"""
            SELECT COUNT(DISTINCT v.visitor_id) as total
            FROM visitors v
            WHERE {where_clause}
        """
        total_records = connection.execute(count_query, params).fetchone()["total"]
        
        # Calculate pagination
        total_pages = (total_records + per_page - 1) // per_page if total_records > 0 else 1
        page = min(page, total_pages) if total_pages > 0 else 1
        offset = (page - 1) * per_page
        
        # Get paginated data with last message
        data_query = f"""
            SELECT 
                v.visitor_id,
                v.session_id AS conversation_id,
                v.name,
                v.mobile_number,
                v.email,
                v.source_website,
                v.onboarding_status,
                v.conversation_started_at,
                v.last_activity_at,
                COUNT(m.message_id) AS message_count,
                (
                    SELECT content 
                    FROM conversation_messages 
                    WHERE visitor_id = v.visitor_id 
                    ORDER BY message_id DESC 
                    LIMIT 1
                ) AS last_message,
                (
                    SELECT role 
                    FROM conversation_messages 
                    WHERE visitor_id = v.visitor_id 
                    ORDER BY message_id DESC 
                    LIMIT 1
                ) AS last_message_role
            FROM visitors v
            LEFT JOIN conversation_messages m ON m.visitor_id = v.visitor_id
            WHERE {where_clause}
            GROUP BY v.visitor_id
            ORDER BY {sort_field} {sort_direction}, v.visitor_id {sort_direction}
            LIMIT ? OFFSET ?
        """
        
        rows = connection.execute(data_query, params + [per_page, offset]).fetchall()
        
        conversations = []
        for row in rows:
            item = dict(row)
            
            # Determine status
            if item["onboarding_status"] == "COMPLETED":
                # Check if active (has activity in last 30 minutes)
                try:
                    last_activity = datetime.fromisoformat(item["last_activity_at"])
                    cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)
                    item["status"] = "active" if last_activity >= cutoff else "inactive"
                except:
                    item["status"] = "inactive"
            else:
                item["status"] = "incomplete"
            
            # Format customer data
            item["customer"] = {
                "id": item["visitor_id"],
                "name": item["name"] if item["name"] else f"Guest-{item['visitor_id'][:8]}",
                "email": item["email"],
                "phone": item["mobile_number"],
            }
            
            # Rename fields for API consistency
            item["total_messages"] = item["message_count"]
            item["started_at"] = item["conversation_started_at"]
            item["last_interaction"] = item["last_activity_at"]
            
            # Clean up redundant fields
            del item["visitor_id"]
            del item["name"]
            del item["mobile_number"]
            del item["email"]
            del item["message_count"]
            del item["conversation_started_at"]
            del item["last_activity_at"]
            del item["onboarding_status"]
            
            conversations.append(item)
        
        return {
            "conversations": conversations,
            "pagination": {
                "current_page": page,
                "per_page": per_page,
                "total_records": total_records,
                "total_pages": total_pages,
                "has_next_page": page < total_pages,
                "has_previous_page": page > 1,
                "next_page": page + 1 if page < total_pages else None,
                "previous_page": page - 1 if page > 1 else None,
            },
        }


def conversation_stats() -> Dict[str, int]:
    initialize_database()
    with _connect() as connection:
        row = connection.execute(
            """
            SELECT COUNT(*) AS total_visitors,
                   SUM(CASE WHEN onboarding_status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_onboarding,
                   SUM(CASE WHEN onboarding_status <> 'COMPLETED' THEN 1 ELSE 0 END) AS incomplete_onboarding,
                   SUM(CASE WHEN onboarding_status = 'COMPLETED' THEN 1 ELSE 0 END) AS total_customer_leads
            FROM visitors
            """
        ).fetchone()
        # Activity timestamps are ISO strings; use Python for a stable UTC comparison.
        visitors = connection.execute(
            "SELECT visitor_id, onboarding_status, last_activity_at FROM visitors"
        ).fetchall()
        cutoff = datetime.fromtimestamp(datetime.now(timezone.utc).timestamp() - 30 * 60, timezone.utc)
        active_count = 0
        for visitor in visitors:
            try:
                last_activity = datetime.fromisoformat(visitor["last_activity_at"])
                if last_activity >= cutoff:
                    message_count = connection.execute(
                        "SELECT COUNT(*) FROM conversation_messages WHERE visitor_id = ?",
                        (visitor["visitor_id"],),
                    ).fetchone()[0]
                    if visitor["onboarding_status"] == "COMPLETED" and message_count > 0:
                        active_count += 1
            except (TypeError, ValueError):
                continue
        interest_count = connection.execute(
            "SELECT COALESCE(SUM(interest_count), 0) FROM product_interests"
        ).fetchone()[0]
        return {
            "total_visitors": row["total_visitors"] or 0,
            "completed_onboarding": row["completed_onboarding"] or 0,
            "incomplete_onboarding": row["incomplete_onboarding"] or 0,
            "total_customer_leads": row["total_customer_leads"] or 0,
            "active_conversations": active_count,
            "product_interests": interest_count or 0,
        }


def product_stats() -> list[Dict[str, Any]]:
    initialize_database()
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT product_name, SUM(interest_count) AS interest_count,
                   COUNT(DISTINCT visitor_id) AS visitor_count,
                   MAX(last_seen_at) AS last_interested_at
            FROM product_interests
            GROUP BY product_name
            ORDER BY interest_count DESC, product_name ASC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def conversation_detail(session_id: str) -> Optional[Dict[str, Any]]:
    """Legacy function - use conversation_detail_paginated for better performance"""
    initialize_database()
    with _connect() as connection:
        visitor = connection.execute(
            """
            SELECT visitor_id, session_id AS conversation_id, name, mobile_number, email,
                   source_website, onboarding_status, conversation_started_at, last_activity_at
            FROM visitors WHERE session_id = ?
            """,
            (session_id,),
        ).fetchone()
        if not visitor:
            return None
        detail = dict(visitor)
        detail["product_interests"] = _product_names(connection, detail["visitor_id"])
        detail["messages"] = [
            dict(row)
            for row in connection.execute(
                "SELECT role, content, created_at FROM conversation_messages WHERE visitor_id = ? ORDER BY message_id ASC",
                (detail["visitor_id"],),
            ).fetchall()
        ]
        return detail


def conversation_detail_paginated(
    session_id: str,
    page: int = 1,
    per_page: int = 50,
) -> Optional[Dict[str, Any]]:
    """
    Get conversation detail with paginated messages.
    Messages are loaded latest first, but each page is in chronological order.
    """
    initialize_database()
    
    # Validate inputs
    page = max(1, page)
    per_page = min(max(10, per_page), 100)  # Clamp between 10 and 100
    
    with _connect() as connection:
        # Get visitor details
        visitor = connection.execute(
            """
            SELECT visitor_id, session_id AS conversation_id, name, mobile_number, email,
                   source_website, onboarding_status, conversation_started_at, last_activity_at
            FROM visitors WHERE session_id = ?
            """,
            (session_id,),
        ).fetchone()
        
        if not visitor:
            return None
        
        visitor_id = visitor["visitor_id"]
        
        # Get total message count
        total_records = connection.execute(
            "SELECT COUNT(*) as total FROM conversation_messages WHERE visitor_id = ?",
            (visitor_id,),
        ).fetchone()["total"]
        
        # Calculate pagination
        total_pages = (total_records + per_page - 1) // per_page if total_records > 0 else 1
        page = min(page, total_pages) if total_pages > 0 else 1
        
        # For latest-first pagination, we need to reverse the offset calculation
        # Page 1 = latest messages, so we offset from the end
        offset = max(0, total_records - (page * per_page))
        actual_limit = min(per_page, total_records - offset)
        
        # Get messages in chronological order for this page
        messages = connection.execute(
            """
            SELECT message_id, role, content, created_at
            FROM conversation_messages
            WHERE visitor_id = ?
            ORDER BY message_id ASC
            LIMIT ? OFFSET ?
            """,
            (visitor_id, actual_limit, offset),
        ).fetchall()
        
        # Format messages
        formatted_messages = [
            {
                "id": f"MSG-{row['message_id']}",
                "role": row["role"],
                "message": row["content"],
                "timestamp": row["created_at"],
                "images": [],  # Images will be added separately if needed
            }
            for row in messages
        ]
        
        # Determine status
        if visitor["onboarding_status"] == "COMPLETED":
            try:
                last_activity = datetime.fromisoformat(visitor["last_activity_at"])
                cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)
                status = "active" if last_activity >= cutoff else "inactive"
            except:
                status = "inactive"
        else:
            status = "incomplete"
        
        return {
            "conversation_id": visitor["conversation_id"],
            "customer": {
                "id": visitor_id,
                "name": visitor["name"] if visitor["name"] else f"Guest-{visitor_id[:8]}",
                "email": visitor["email"],
                "phone": visitor["mobile_number"],
            },
            "source_website": visitor["source_website"],
            "status": status,
            "pagination": {
                "current_page": page,
                "per_page": per_page,
                "total_records": total_records,
                "total_pages": total_pages,
                "has_next_page": page < total_pages,
                "has_previous_page": page > 1,
                "next_page": page + 1 if page < total_pages else None,
                "previous_page": page - 1 if page > 1 else None,
            },
            "messages": formatted_messages,
        }
