# Customer Conversation Monitoring API Documentation

## Base URL

**Local Development:**
```
http://localhost:3001/api/monitoring
```

**Production:**
```
https://ihp.ind.in/chatbot-api/monitoring
```

---

## Authentication

All monitoring endpoints require authentication via Bearer token.

### Setting Up Authentication

1. Generate a secure token:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

2. Add to `.env` file:
```env
MONITORING_API_TOKEN=your-generated-token-here
```

3. Include in API requests:
```
Authorization: Bearer your-generated-token-here
```

Or use custom header:
```
X-Monitoring-Token: your-generated-token-here
```

---

## API Endpoints

### 1. Get Paginated Conversations List

**Endpoint:** `GET /api/monitoring/conversations`

**Description:** Retrieve customer conversations with advanced pagination, filtering, and sorting.

#### Query Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | integer | 1 | Current page number (min: 1) |
| `limit` | integer | 20 | Items per page (min: 10, max: 100) |
| `per_page` | integer | - | Alias for `limit` |
| `search` | string | - | Search by name, email, phone, or session ID |
| `status` | string | - | Filter by: `active`, `inactive`, `completed`, `incomplete` |
| `source` | string | - | Filter by source website |
| `start_date` | string | - | Filter from date (ISO format: 2026-12-01T00:00:00Z) |
| `end_date` | string | - | Filter until date (ISO format) |
| `sort_by` | string | `last_activity_at` | Sort field: `last_activity_at`, `conversation_started_at`, `name`, `message_count` |
| `sort_order` | string | `desc` | Sort order: `asc` or `desc` |

#### Status Filter Values

- `active` - Completed onboarding and active in last 30 minutes
- `inactive` - Completed onboarding but inactive > 30 minutes
- `completed` - Completed all onboarding steps
- `incomplete` - Not completed onboarding

#### Example Requests

**Get first page (20 conversations):**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations?page=1&limit=20" \
  -H "Authorization: Bearer your-token-here"
```

**Search for specific customer:**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations?search=rahul" \
  -H "Authorization: Bearer your-token-here"
```

**Filter active conversations:**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations?status=active&page=1" \
  -H "Authorization: Bearer your-token-here"
```

**Filter by date range:**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations?start_date=2026-12-01T00:00:00Z&end_date=2026-12-31T23:59:59Z" \
  -H "Authorization: Bearer your-token-here"
```

**Custom pagination (50 per page):**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations?page=1&per_page=50" \
  -H "Authorization: Bearer your-token-here"
```

#### Response Format

```json
{
  "success": true,
  "pagination": {
    "current_page": 1,
    "per_page": 20,
    "total_records": 125,
    "total_pages": 7,
    "has_next_page": true,
    "has_previous_page": false,
    "next_page": 2,
    "previous_page": null
  },
  "conversations": [
    {
      "conversation_id": "abc123session",
      "customer": {
        "id": "uuid-visitor-id",
        "name": "Rahul Sharma",
        "email": "rahul@example.com",
        "phone": "+919999999999"
      },
      "source_website": "https://ihp.ind.in",
      "status": "active",
      "total_messages": 12,
      "last_message": "What is the price of Himalayan Honey?",
      "last_message_role": "customer",
      "started_at": "2026-12-10T10:30:00+00:00",
      "last_interaction": "2026-12-10T10:35:00+00:00"
    }
  ]
}
```

#### Field Descriptions

- `conversation_id` - Unique session identifier
- `customer.id` - Unique visitor ID
- `customer.name` - Customer name or "Guest-{id}" if not provided
- `customer.email` - Email address (null if not provided)
- `customer.phone` - Phone number with country code (null if not provided)
- `source_website` - Origin website URL
- `status` - Current conversation status
- `total_messages` - Total messages in conversation
- `last_message` - Most recent message content
- `last_message_role` - Sender of last message: `customer` or `assistant`
- `started_at` - Conversation start timestamp (ISO 8601)
- `last_interaction` - Last activity timestamp (ISO 8601)

---

### 2. Get Conversation Detail with Paginated Messages

**Endpoint:** `GET /api/monitoring/conversations/{conversation_id}`

**Description:** Retrieve detailed conversation including customer info and paginated message history.

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `conversation_id` | string | Unique session identifier |

#### Query Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | integer | 1 | Message page number (min: 1) |
| `limit` | integer | 50 | Messages per page (min: 10, max: 100) |
| `per_page` | integer | - | Alias for `limit` |

#### Message Pagination Logic

- **Page 1** contains the latest messages
- Each page displays messages in **chronological order** (oldest to newest within that page)
- To load older messages, increment the page number
- Prevents duplicate messages across pages

#### Example Requests

**Get conversation with first 50 messages:**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations/abc123session?page=1&limit=50" \
  -H "Authorization: Bearer your-token-here"
```

**Get older messages (page 2):**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations/abc123session?page=2" \
  -H "Authorization: Bearer your-token-here"
```

**Custom message page size:**
```bash
curl -X GET "http://localhost:3001/api/monitoring/conversations/abc123session?per_page=100" \
  -H "Authorization: Bearer your-token-here"
```

#### Response Format

```json
{
  "success": true,
  "conversation_id": "abc123session",
  "customer": {
    "id": "uuid-visitor-id",
    "name": "Rahul Sharma",
    "email": "rahul@example.com",
    "phone": "+919999999999"
  },
  "source_website": "https://ihp.ind.in",
  "status": "active",
  "pagination": {
    "current_page": 1,
    "per_page": 50,
    "total_records": 120,
    "total_pages": 3,
    "has_next_page": true,
    "has_previous_page": false,
    "next_page": 2,
    "previous_page": null
  },
  "messages": [
    {
      "id": "MSG-001",
      "role": "customer",
      "message": "What is the price of Himalayan Honey?",
      "timestamp": "2026-12-10T10:30:00+00:00",
      "images": []
    },
    {
      "id": "MSG-002",
      "role": "assistant",
      "message": "We offer different varieties of Himalayan Honey...",
      "timestamp": "2026-12-10T10:30:02+00:00",
      "images": [
        {
          "url": "https://ihp.ind.in/assets/kesar-honey.jpg",
          "alt": "Kesar Honey"
        }
      ]
    }
  ]
}
```

---

### 3. Get Dashboard Statistics

**Endpoint:** `GET /api/monitoring/stats`

**Description:** Retrieve aggregated statistics for dashboard overview.

#### Example Request

```bash
curl -X GET "http://localhost:3001/api/monitoring/stats" \
  -H "Authorization: Bearer your-token-here"
```

#### Response Format

```json
{
  "success": true,
  "total_visitors": 150,
  "completed_onboarding": 125,
  "incomplete_onboarding": 25,
  "total_customer_leads": 125,
  "active_conversations": 15,
  "product_interests": 450
}
```

#### Field Descriptions

- `total_visitors` - Total unique visitors
- `completed_onboarding` - Visitors who completed all onboarding steps
- `incomplete_onboarding` - Visitors who haven't completed onboarding
- `total_customer_leads` - Same as completed_onboarding (qualified leads)
- `active_conversations` - Conversations active in last 30 minutes
- `product_interests` - Total product interest interactions

---

### 4. Get Product Interest Statistics

**Endpoint:** `GET /api/monitoring/products`

**Description:** Retrieve product interest analytics.

#### Example Request

```bash
curl -X GET "http://localhost:3001/api/monitoring/products" \
  -H "Authorization: Bearer your-token-here"
```

#### Response Format

```json
{
  "products": [
    {
      "product_name": "Kesar Honey",
      "interest_count": 45,
      "visitor_count": 30,
      "last_interested_at": "2026-12-10T10:35:00+00:00"
    }
  ],
  "total_product_interests": 450
}
```

---

## JavaScript Integration Example

### Fetch Conversations from External Dashboard

```javascript
const MONITORING_API_BASE = 'https://ihp.ind.in/chatbot-api/monitoring';
const MONITORING_TOKEN = 'your-secure-token-here'; // Store securely, never expose in frontend

// Function to fetch conversations
async function fetchConversations(page = 1, perPage = 20, filters = {}) {
  const params = new URLSearchParams({
    page: page,
    per_page: perPage,
    ...filters
  });
  
  const response = await fetch(`${MONITORING_API_BASE}/conversations?${params}`, {
    method: 'GET',
    headers: {
      'Authorization': `Bearer ${MONITORING_TOKEN}`,
      'Content-Type': 'application/json'
    }
  });
  
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }
  
  return await response.json();
}

// Function to fetch conversation detail
async function fetchConversationDetail(conversationId, messagePage = 1) {
  const response = await fetch(
    `${MONITORING_API_BASE}/conversations/${conversationId}?page=${messagePage}`,
    {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${MONITORING_TOKEN}`,
        'Content-Type': 'application/json'
      }
    }
  );
  
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }
  
  return await response.json();
}

// Usage examples
(async () => {
  try {
    // Get first page of conversations
    const data = await fetchConversations(1, 20);
    console.log('Total conversations:', data.pagination.total_records);
    console.log('Conversations:', data.conversations);
    
    // Search for specific customer
    const searchResults = await fetchConversations(1, 20, { search: 'rahul' });
    console.log('Search results:', searchResults.conversations);
    
    // Filter active conversations
    const activeConversations = await fetchConversations(1, 20, { status: 'active' });
    console.log('Active conversations:', activeConversations.conversations);
    
    // Get conversation detail
    if (data.conversations.length > 0) {
      const conversationId = data.conversations[0].conversation_id;
      const detail = await fetchConversationDetail(conversationId);
      console.log('Conversation messages:', detail.messages);
    }
  } catch (error) {
    console.error('Error fetching data:', error);
  }
})();
```

### React Example Component

```jsx
import React, { useState, useEffect } from 'react';

const ConversationMonitor = () => {
  const [conversations, setConversations] = useState([]);
  const [pagination, setPagination] = useState({});
  const [loading, setLoading] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  
  const API_BASE = 'https://ihp.ind.in/chatbot-api/monitoring';
  const TOKEN = process.env.REACT_APP_MONITORING_TOKEN;
  
  useEffect(() => {
    fetchConversations(currentPage);
  }, [currentPage]);
  
  const fetchConversations = async (page) => {
    setLoading(true);
    try {
      const response = await fetch(
        `${API_BASE}/conversations?page=${page}&per_page=20`,
        {
          headers: {
            'Authorization': `Bearer ${TOKEN}`,
          }
        }
      );
      const data = await response.json();
      setConversations(data.conversations);
      setPagination(data.pagination);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div>
      <h2>Customer Conversations</h2>
      {loading ? (
        <p>Loading...</p>
      ) : (
        <>
          <table>
            <thead>
              <tr>
                <th>Customer</th>
                <th>Last Message</th>
                <th>Status</th>
                <th>Last Activity</th>
              </tr>
            </thead>
            <tbody>
              {conversations.map((conv) => (
                <tr key={conv.conversation_id}>
                  <td>{conv.customer.name}</td>
                  <td>{conv.last_message}</td>
                  <td>{conv.status}</td>
                  <td>{new Date(conv.last_interaction).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
          
          <div>
            <button 
              onClick={() => setCurrentPage(p => p - 1)}
              disabled={!pagination.has_previous_page}
            >
              Previous
            </button>
            <span>
              Page {pagination.current_page} of {pagination.total_pages}
            </span>
            <button 
              onClick={() => setCurrentPage(p => p + 1)}
              disabled={!pagination.has_next_page}
            >
              Next
            </button>
          </div>
        </>
      )}
    </div>
  );
};

export default ConversationMonitor;
```

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Valid monitoring credentials are required."
}
```

### 404 Not Found
```json
{
  "detail": "Conversation not found."
}
```

### 503 Service Unavailable
```json
{
  "detail": "Monitoring API is disabled until MONITORING_API_TOKEN is configured."
}
```

---

## Security Best Practices

1. **Never expose monitoring tokens in frontend JavaScript**
   - Use environment variables
   - Implement server-side proxy if needed
   - Rotate tokens periodically

2. **Use HTTPS in production**
   - All API calls must use HTTPS
   - Never send tokens over HTTP

3. **Restrict CORS origins**
   - Set `ALLOWED_ORIGIN` to specific domains
   - Never use `*` in production

4. **Rate Limiting**
   - Current limit: 60 requests per minute per IP
   - Implement exponential backoff for retries

5. **Monitor API usage**
   - Log authentication attempts
   - Track suspicious access patterns
   - Implement alerting for anomalies

---

## Deployment Notes

### Environment Variables

Required for production:

```env
# Generate secure token
MONITORING_API_TOKEN=<secure-token>

# Allow specific domains (comma-separated)
ALLOWED_ORIGIN=https://ihp.ind.in,https://admin.ihp.ind.in

# Database path (optional)
DATABASE_PATH=/path/to/chatbot.sqlite3
```

### CORS Configuration

For multiple authorized domains:
```env
ALLOWED_ORIGIN=https://ihp.ind.in,https://admin.ihp.ind.in,https://dashboard.example.com
```

### Reverse Proxy (Nginx Example)

```nginx
location /chatbot-api/ {
    proxy_pass http://localhost:3001/api/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    
    # CORS headers (if needed)
    add_header Access-Control-Allow-Origin "https://admin.ihp.ind.in";
    add_header Access-Control-Allow-Methods "GET, POST, OPTIONS";
    add_header Access-Control-Allow-Headers "Authorization, Content-Type";
}
```

---

## Testing Commands

### Test Authentication
```bash
# Should return 401
curl -X GET "http://localhost:3001/api/monitoring/stats"

# Should return data
curl -X GET "http://localhost:3001/api/monitoring/stats" \
  -H "Authorization: Bearer your-token-here"
```

### Test Pagination
```bash
# First page
curl -X GET "http://localhost:3001/api/monitoring/conversations?page=1&limit=10" \
  -H "Authorization: Bearer your-token-here"

# Second page
curl -X GET "http://localhost:3001/api/monitoring/conversations?page=2&limit=10" \
  -H "Authorization: Bearer your-token-here"
```

### Test Filtering
```bash
# Active conversations only
curl -X GET "http://localhost:3001/api/monitoring/conversations?status=active" \
  -H "Authorization: Bearer your-token-here"

# Search by name
curl -X GET "http://localhost:3001/api/monitoring/conversations?search=john" \
  -H "Authorization: Bearer your-token-here"
```

### Test Conversation Detail
```bash
# Replace SESSION_ID with actual conversation_id
curl -X GET "http://localhost:3001/api/monitoring/conversations/SESSION_ID?page=1" \
  -H "Authorization: Bearer your-token-here"
```

---

## Support & Troubleshooting

### Common Issues

**Issue: 503 Service Unavailable**
- **Solution:** Set `MONITORING_API_TOKEN` in `.env` file

**Issue: 401 Unauthorized**
- **Solution:** Verify token is correct and matches `.env` file
- **Solution:** Check Authorization header format: `Bearer <token>`

**Issue: CORS errors in browser**
- **Solution:** Add dashboard domain to `ALLOWED_ORIGIN` in `.env`
- **Solution:** Restart backend after updating `.env`

**Issue: Empty conversations list**
- **Solution:** Ensure customers have interacted with chatbot
- **Solution:** Check database path is correct

**Issue: Pagination not working**
- **Solution:** Verify page and limit parameters are valid integers
- **Solution:** Check total_records to ensure data exists

---

## Changelog

### Version 1.0.0 (2026-12-10)
- Initial release with paginated conversations endpoint
- Added conversation detail with message pagination
- Implemented filtering (search, status, source, date range)
- Added sorting capabilities
- Backward compatible with legacy offset-based pagination
- Added comprehensive authentication
- Added CORS configuration for cross-origin access
- Added database indexes for performance optimization
