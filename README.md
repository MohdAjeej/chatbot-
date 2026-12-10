# Spreading Smiles & OJAS Chatbot

A site-restricted chatbot that only answers using your own content — dental clinic + product site — and can show product/pamphlet/gift photos inline. Powered by GroqCloud inference.

> **Migration note:** this project originally shipped for a WordPress frontend + WordPress content source. The frontend has since moved to Next.js/React, and the content site (`ihp.ind.in`) is no longer WordPress either. See `nextjs-widget/` and the crawler section below — the old `widget/` and `wordpress-integration/` folders are kept only for reference and are no longer the recommended path.

## How it works

1. **Visitor onboarding** — a short conversation collects name, mobile number, and email before AI chat is enabled. An opaque session ID is kept in browser local storage; contact details are stored only by the backend.
2. **Knowledge base** — a hybrid of two sources, merged automatically at query time:
   - `backend-python/app/data/manual_knowledge.json` — hand-curated facts (pricing, hours, contact info, key claims, offers, products, gift hampers). **Always takes priority** over auto-crawled content when both match a question.
   - `backend-python/app/data/auto_knowledge.json` — automatically rebuilt on a schedule by crawling your live site, so general content stays fresh without manual editing.
3. **Backend** (`backend-python/`) — FastAPI service. On each completed-session message it searches both knowledge sources → sends only the matched context and redacted conversation text to Groq → returns the answer + any matched images. If nothing relevant is found, it replies with a fallback instead of calling the LLM at all.
4. **Widget** (`nextjs-widget/`) — a React component (`ChatWidget.jsx` + CSS module) for the current Next.js site. Talks to your backend. (`widget/` holds the vanilla-JS integration for older WordPress or standalone installs; both source widgets now use the same onboarding API.)
5. **Images** (`nextjs-public-images/`) — every photo referenced by `manual_knowledge.json`, ready to copy into your Next.js `public/images/` folder.

## Setup steps

### 1. Backend
```bash
cd backend-python
cp .env.example .env
# fill in GROQ_API_KEY, CLINIC_NAME, ALLOWED_ORIGIN, SITE_URLS,
# MONITORING_API_TOKEN, and (if needed) DEFAULT_PHONE_COUNTRY_CODE
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 3001   # local test at http://localhost:3001
```

Use Python 3.12 for the current pinned dependency set (`pydantic==2.9.2`); its native `pydantic-core` pin does not build with Python 3.14.
Deploy it somewhere reachable from the internet (Railway, Render, a small VPS, etc.). Note the deployed URL, e.g. `https://your-backend.up.railway.app`. Update `ALLOWED_ORIGIN` to your live Next.js domain (CORS).

**Groq API setup:** create an API key at [console.groq.com](https://console.groq.com). The backend defaults to `openai/gpt-oss-120b`; set `GROQ_MODEL` in `.env` if your account uses a different supported model. Check Groq's [supported models](https://console.groq.com/docs/models) before changing the model ID.

The backend stores onboarding records and conversation turns in SQLite at `app/data/chatbot.sqlite3` by default. Set `DATABASE_PATH` to a persistent volume path on your host before deploying; ephemeral container storage will lose leads when the instance is replaced. Set `MONITORING_API_TOKEN` to a long random secret (for example, generate one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`). Monitoring endpoints return `503` until this token is configured. The optional `DEFAULT_PHONE_COUNTRY_CODE` defaults to `91`; ten-digit local numbers are normalized using that country code.

### 2. Set up your knowledge sources

**Manual facts** (`app/data/manual_knowledge.json`) — hand-curated: clinic info, dental service pricing, OJAS products, honey variants, gift hampers, and current offers (referral program, hotel upgrade, family free-checkup, Smile For A Smile campaign). Edit this directly whenever something important changes and you want it reflected instantly. Each entry:
- `keywords`: words a visitor might use to ask about it
- `content`: the factual answer
- `image`: optional `{ url, alt }` — use a path like `/images/filename.jpg` (served from your Next.js `public/images/` folder) rather than an external URL, so images keep working through any future domain/hosting changes

**Auto-crawled content** (`app/data/auto_knowledge.json`) — rebuilt automatically by `app/ingestion/site_crawl.py`, a **generic HTML crawler** (not WordPress-specific — the site it reads from isn't WordPress anymore). It discovers pages via `sitemap.xml` first, falling back to following internal links from the homepage. Configure via `.env`:
```
SITE_URLS=https://ihp.ind.in,https://ihp.ind.in/Spreading_Smiles
```
Once the backend is running, it re-crawls every `AUTO_CRAWL_INTERVAL_HOURS` (default 24) and rebuilds `auto_knowledge.json` in the background. Trigger a one-off crawl manually anytime:
```bash
python -m app.ingestion.site_crawl
```
**Note:** if `ihp.ind.in` is a fully client-side-rendered Next.js app (content only appears after JS runs), this script — which reads raw HTML like "View Source" — will see near-empty pages. Check by viewing page source on the live site; if the real text isn't there, a Playwright-based version is needed instead.

`app/ingestion/auto_crawl.py` (the original WordPress REST API crawler) is kept for reference only — it won't return anything against a non-WordPress site.

If a topic exists in both files, the manual entry always wins — so you never need to worry about auto-crawled content overriding a price or fact you've deliberately set.

### 3. Widget (Next.js)
See `nextjs-widget/NEXTJS-INTEGRATION.md` for full steps. Short version:
1. Copy `nextjs-widget/ChatWidget.jsx` and `ChatWidget.module.css` into your Next.js project's `components/` folder.
2. Set `NEXT_PUBLIC_CHATBOT_BACKEND_URL` in `.env.local` to your deployed backend's `/api` URL.
3. Mount `<ChatWidget />` in `app/layout.tsx` (App Router) or `pages/_app.jsx` (Pages Router).

Set `NEXT_PUBLIC_PRIVACY_POLICY_URL` in the website's `.env.local` to the actual privacy-policy URL. The component defaults to `/privacy-policy`. The plain JavaScript widget accepts a `data-privacy-policy-url` script attribute and otherwise uses the same path.

### 4. Images
Copy everything in `nextjs-public-images/` into your Next.js project's `public/images/` folder. These are referenced by `manual_knowledge.json` via relative paths, so they render correctly wherever the site is hosted.

### (Retired) WordPress integration
`widget/` and `wordpress-integration/` contain the original vanilla-JS widget and PHP loader snippet for the old WordPress frontend. No longer needed post-migration — kept for reference only.

## Growing beyond this MVP
This ships with simple keyword-based matching, which works well for a knowledge base of dozens to low hundreds of entries. If you outgrow that, swap `app/retrieval/search.py` for a real embeddings + vector DB setup (Pinecone/pgvector) — the merge logic (manual-wins-over-auto) can stay the same, just applied at the vector-search layer instead of keyword scoring.

## Conversational onboarding and API

The backend is the source of truth for these states: `ASK_NAME`, `ASK_MOBILE`, `ASK_EMAIL`, and `COMPLETED`. Onboarding messages never enter the AI history. `POST /api/chat` requires a completed `session_id`; a missing or incomplete session receives HTTP `428`. The server also redacts likely email addresses and phone numbers from chat text and supplied history before calling Groq or storing conversation text.

The browser stores only a random opaque session identifier under `spreading-smiles-chat-session`. Names, phone numbers, and emails are sent to the onboarding endpoints and stored in SQLite. Ten-digit mobile numbers use the configured default country code; explicit `+` and `00` international prefixes are normalized. The privacy notice appears before the first question. Configure the privacy-policy URL as described above.

### Onboarding endpoints

Start or resume a session (repeating the same ID does not create a duplicate lead):

```http
POST /api/onboarding/start
Content-Type: application/json

{"session_id":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"}
```

```json
{
  "session_id": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "onboarding_status": "ASK_NAME",
  "prompt": "Hello! Welcome to Spreading Smiles & OJAS. Before we begin, may I know your name?"
}
```

Submit one answer at a time. The server decides which field is expected from the stored state:

```http
POST /api/onboarding/step
Content-Type: application/json

{"session_id":"<random opaque session ID>","value":"Priya Shah"}
```

```json
{
  "accepted": true,
  "onboarding_status": "ASK_MOBILE",
  "message": "Nice to meet you, Priya! Please enter your mobile number."
}
```

Refresh status without sending the session ID in the URL:

```http
GET /api/onboarding/status
X-Chat-Session-ID: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
```

After the email is validated and committed to the database, the API responds with `onboarding_status: "COMPLETED"` and the completion message. Invalid input returns `accepted: false`, keeps the existing state, and includes the validation prompt.

### Chat endpoint

The existing endpoint and response fields remain available to both widgets. Include the completed session ID:

```http
POST /api/chat
Content-Type: application/json

{"session_id":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","message":"Tell me about Acacia Honey","history":[]}
```

```json
{"reply":"Here is information from the knowledge base.","images":[]}
```

The server persists redacted user/assistant turns and matched product-related topics with the same visitor record. No contact details from onboarding are included in requests to Groq.

### Protected monitoring API

No monitoring dashboard is present in this repository. These endpoints provide its integration contract. Every monitoring request must include `Authorization: Bearer <MONITORING_API_TOKEN>` (or `X-Monitoring-Token`). Without valid authorization, personal details are never returned.

- `GET /api/monitoring/conversations?limit=50&offset=0` — paginated leads with name, mobile number, email, source website, conversation ID, onboarding status, start time, last activity, and product interests.
- `GET /api/monitoring/conversations/{conversation_id}` — the lead and its stored conversation messages.
- `GET /api/monitoring/stats` — total visitors, completed and incomplete onboarding, customer leads, active conversations (activity in the last 30 minutes with at least one chat turn), and product-interest events.
- `GET /api/monitoring/products` — product-related matched topics with interest and visitor counts.

Example authorized list response (fictional customer):

```json
{
  "conversations": [{
    "visitor_id": "e7b64e61-5e6d-4a40-8a26-4ea64074618b",
    "conversation_id": "<opaque conversation ID>",
    "name": "Priya Shah",
    "mobile_number": "+919876543210",
    "email": "priya@example.com",
    "source_website": "https://ihp.ind.in",
    "onboarding_status": "COMPLETED",
    "conversation_started_at": "2026-12-09T09:30:00+00:00",
    "last_activity_at": "2026-12-09T09:33:00+00:00",
    "message_count": 2,
    "product_interests": ["Acacia Honey"]
  }],
  "pagination": {"limit": 50, "offset": 0, "returned": 1}
}
```

### Database changes and rollback

The previous project had no database or historical conversation store. Startup creates three additive SQLite tables: `visitors` (including the required visitor/session/contact/status/source/timestamp fields), `conversation_messages`, and `product_interests`. Existing knowledge JSON and backup files are not migrated or modified. Back up the SQLite file and keep it on persistent storage.

To roll back the application code, redeploy the previous backend and widget versions together and retain the SQLite file as a backup. The old API client does not send a session ID, so deploy the updated widget and backend as one coordinated release. Rolling back the backend does not require deleting the new database; the newer backend can be restored later and resume from it.

### Tests

Install the optional test dependencies and run the onboarding/monitoring API tests:

```bash
cd backend-python
pip install -r requirements-test.txt
python -m unittest discover -s tests
```

The existing API smoke script now creates a disposable test lead before sending its sample chat questions:

```bash
python test_chatbot.py
```

Check the plain JavaScript widget and embedded test page script syntax from the project root:

```bash
node backend-python/tests/check_frontend_scripts.cjs
```

