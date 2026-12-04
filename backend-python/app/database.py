"""
Simple SQLite database for chatbot conversation tracking
No external database setup needed
"""

import sqlite3
from datetime import datetime
import json
import os
from pathlib import Path

# Database file location
DB_DIR = Path(__file__).parent.parent
DB_FILE = DB_DIR / "chatbot_conversations.db"

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_FILE))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create tables if not exist"""
    conn = sqlite3.connect(str(DB_FILE))
    cursor = conn.cursor()
    
    # Conversations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE NOT NULL,
            context TEXT,
            visitor_ip TEXT,
            first_message_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_message_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_messages INTEGER DEFAULT 0,
            status TEXT DEFAULT 'active'
        )
    ''')
    
    # Messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            message_type TEXT NOT NULL,
            message TEXT NOT NULL,
            detected_products TEXT,
            query_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES conversations(session_id)
        )
    ''')
    
    # Create indexes for better performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_session ON messages(session_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_created ON messages(created_at DESC)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_conv_updated ON conversations(last_message_at DESC)')
    
    conn.commit()
    conn.close()
    print(f"✅ Database initialized: {DB_FILE}")

def save_conversation(session_id: str, user_message: str, bot_reply: str, 
                     detected_products: dict, context: str, visitor_ip: str = None):
    """Save conversation to database"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if conversation exists
        cursor.execute('SELECT id FROM conversations WHERE session_id = ?', (session_id,))
        exists = cursor.fetchone()
        
        if not exists:
            # Create new conversation
            cursor.execute('''
                INSERT INTO conversations (session_id, context, visitor_ip)
                VALUES (?, ?, ?)
            ''', (session_id, context, visitor_ip))
        
        # Save user message
        cursor.execute('''
            INSERT INTO messages (session_id, message_type, message, detected_products, query_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            session_id, 
            'user', 
            user_message, 
            json.dumps(detected_products.get('products', [])),
            detected_products.get('query_type', 'general')
        ))
        
        # Save bot reply
        cursor.execute('''
            INSERT INTO messages (session_id, message_type, message, detected_products, query_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            session_id, 
            'bot', 
            bot_reply, 
            json.dumps(detected_products.get('products', [])),
            detected_products.get('query_type', 'general')
        ))
        
        # Update conversation stats
        cursor.execute('''
            UPDATE conversations 
            SET last_message_at = CURRENT_TIMESTAMP,
                total_messages = total_messages + 2
            WHERE session_id = ?
        ''', (session_id,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error saving conversation: {e}")
        return False

def get_all_conversations(limit: int = 50, offset: int = 0):
    """Get all conversations with pagination"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT c.*, 
               (SELECT message FROM messages 
                WHERE session_id = c.session_id 
                  AND message_type = 'user'
                ORDER BY created_at DESC LIMIT 1) as last_user_message,
               (SELECT detected_products FROM messages 
                WHERE session_id = c.session_id 
                  AND detected_products != '[]'
                ORDER BY created_at DESC LIMIT 1) as products
        FROM conversations c
        ORDER BY last_message_at DESC
        LIMIT ? OFFSET ?
    ''', (limit, offset))
    
    conversations = []
    for row in cursor.fetchall():
        conv = dict(row)
        # Parse products JSON
        if conv.get('products'):
            try:
                conv['products'] = json.loads(conv['products'])
            except:
                conv['products'] = []
        else:
            conv['products'] = []
        conversations.append(conv)
    
    # Get total count
    cursor.execute('SELECT COUNT(*) as total FROM conversations')
    total = cursor.fetchone()['total']
    
    conn.close()
    
    return {
        'conversations': conversations,
        'total': total,
        'limit': limit,
        'offset': offset
    }

def get_conversation_detail(session_id: str):
    """Get full conversation with all messages"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get conversation info
    cursor.execute('SELECT * FROM conversations WHERE session_id = ?', (session_id,))
    conversation_row = cursor.fetchone()
    
    if not conversation_row:
        conn.close()
        return None
    
    conversation = dict(conversation_row)
    
    # Get all messages
    cursor.execute('''
        SELECT * FROM messages 
        WHERE session_id = ? 
        ORDER BY created_at ASC
    ''', (session_id,))
    
    messages = []
    for row in cursor.fetchall():
        msg = dict(row)
        # Parse products JSON
        if msg.get('detected_products'):
            try:
                msg['detected_products'] = json.loads(msg['detected_products'])
            except:
                msg['detected_products'] = []
        else:
            msg['detected_products'] = []
        messages.append(msg)
    
    conn.close()
    
    return {
        'conversation': conversation,
        'messages': messages
    }

def get_stats():
    """Get overall statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Total conversations
    cursor.execute("SELECT COUNT(*) as total FROM conversations")
    total_conversations = cursor.fetchone()['total']
    
    # Active today
    cursor.execute("""
        SELECT COUNT(*) as today FROM conversations 
        WHERE DATE(last_message_at) = DATE('now')
    """)
    conversations_today = cursor.fetchone()['today']
    
    # Active this week
    cursor.execute("""
        SELECT COUNT(*) as week FROM conversations 
        WHERE DATE(last_message_at) >= DATE('now', '-7 days')
    """)
    conversations_week = cursor.fetchone()['week']
    
    # Total messages
    cursor.execute("SELECT COUNT(*) as total FROM messages")
    total_messages = cursor.fetchone()['total']
    
    # Messages today
    cursor.execute("""
        SELECT COUNT(*) as today FROM messages 
        WHERE DATE(created_at) = DATE('now')
    """)
    messages_today = cursor.fetchone()['today']
    
    # Active conversations (last 24 hours)
    cursor.execute("""
        SELECT COUNT(*) as active FROM conversations 
        WHERE datetime(last_message_at) >= datetime('now', '-24 hours')
    """)
    active_conversations = cursor.fetchone()['active']
    
    # Top products
    cursor.execute("""
        SELECT detected_products, COUNT(*) as count
        FROM messages
        WHERE detected_products != '[]' AND detected_products IS NOT NULL
        GROUP BY detected_products
        ORDER BY count DESC
        LIMIT 10
    """)
    
    top_products_raw = cursor.fetchall()
    top_products = []
    
    for row in top_products_raw:
        try:
            products = json.loads(row['detected_products'])
            for product in products:
                top_products.append({
                    'product': product,
                    'mentions': row['count']
                })
        except:
            pass
    
    conn.close()
    
    return {
        'total_conversations': total_conversations,
        'conversations_today': conversations_today,
        'conversations_this_week': conversations_week,
        'total_messages': total_messages,
        'messages_today': messages_today,
        'active_conversations': active_conversations,
        'top_products': top_products[:5]  # Top 5
    }

def get_product_interests():
    """Get product interest statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get all messages with products
    cursor.execute("""
        SELECT detected_products, query_type, session_id
        FROM messages
        WHERE detected_products != '[]' AND detected_products IS NOT NULL
    """)
    
    product_stats = {}
    
    for row in cursor.fetchall():
        try:
            products = json.loads(row['detected_products'])
            query_type = row['query_type']
            session_id = row['session_id']
            
            for product in products:
                if product not in product_stats:
                    product_stats[product] = {
                        'product_name': product,
                        'total_mentions': 0,
                        'unique_sessions': set(),
                        'price_inquiries': 0,
                        'benefit_inquiries': 0,
                        'purchase_inquiries': 0,
                        'availability_inquiries': 0,
                        'general_inquiries': 0
                    }
                
                product_stats[product]['total_mentions'] += 1
                product_stats[product]['unique_sessions'].add(session_id)
                
                # Count query types
                if query_type == 'price':
                    product_stats[product]['price_inquiries'] += 1
                elif query_type == 'benefits':
                    product_stats[product]['benefit_inquiries'] += 1
                elif query_type == 'purchase':
                    product_stats[product]['purchase_inquiries'] += 1
                elif query_type == 'availability':
                    product_stats[product]['availability_inquiries'] += 1
                else:
                    product_stats[product]['general_inquiries'] += 1
        except:
            pass
    
    conn.close()
    
    # Convert to list and format
    result = []
    for product, stats in product_stats.items():
        result.append({
            'product_name': product,
            'total_mentions': stats['total_mentions'],
            'interested_customers': len(stats['unique_sessions']),
            'price_inquiries': stats['price_inquiries'],
            'benefit_inquiries': stats['benefit_inquiries'],
            'purchase_inquiries': stats['purchase_inquiries'],
            'availability_inquiries': stats['availability_inquiries'],
            'general_inquiries': stats['general_inquiries']
        })
    
    # Sort by interested customers
    result.sort(key=lambda x: x['interested_customers'], reverse=True)
    
    return result

# Initialize database on import
init_db()
