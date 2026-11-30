# Spreading Smiles & OJAS Chatbot

A site-restricted chatbot that only answers using your own content — dental clinic + product site — and can show product/pamphlet/gift photos inline. Powered by Groq's free LLM API.

> **Migration note:** this project originally shipped for a WordPress frontend + WordPress content source. The frontend has since moved to Next.js/React, and the content site (`ihp.ind.in`) is no longer WordPress either. See `nextjs-widget/` and the crawler section below — the old `widget/` and `wordpress-integration/` folders are kept only for reference and are no longer the recommended path.

## How it works

1. **Knowledge base** — a hybrid of two sources, merged automatically at query time:
   - `backend-python/app/data/manual_knowledge.json` — hand-curated facts (pricing, hours, contact info, key claims, offers, products, gift hampers). **Always takes priority** over auto-crawled content when both match a question.
   - `backend-python/app/data/auto_knowledge.json` — automatically rebuilt on a schedule by crawling your live site, so general content stays fresh without manual editing.
2. **Backend** (`backend-python/`) — FastAPI service. On each message it searches both knowledge sources → sends only the matched context to Groq → returns the answer + any matched images. If nothing relevant is found, it replies with a fallback instead of calling the LLM at all.
3. **Widget** (`nextjs-widget/`) — a React component (`ChatWidget.jsx` + CSS module) for the current Next.js site. Talks to your backend. (`widget/` holds the old vanilla-JS version for the retired WordPress frontend.)
4. **Images** (`nextjs-public-images/`) — every photo referenced by `manual_knowledge.json`, ready to copy into your Next.js `public/images/` folder.

## Setup steps

### 1. Backend
```bash
cd backend-python
cp .env.example .env
# fill in GROQ_API_KEY, CLINIC_NAME, ALLOWED_ORIGIN, SITE_URLS
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 3001   # local test at http://localhost:3001
```
Deploy it somewhere reachable from the internet (Railway, Render, a small VPS, etc.). Note the deployed URL, e.g. `https://your-backend.up.railway.app`. Update `ALLOWED_ORIGIN` to your live Next.js domain (CORS).

**Getting a free Groq API key:** sign up at [console.groq.com](https://console.groq.com) (no credit card required) and create an API key. The default model (`llama-3.3-70b-versatile`) gets 1,000 free requests/day; switch to `llama-3.1-8b-instant` in `.env` for 14,400/day if you need higher volume.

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

### 4. Images
Copy everything in `nextjs-public-images/` into your Next.js project's `public/images/` folder. These are referenced by `manual_knowledge.json` via relative paths, so they render correctly wherever the site is hosted.

### (Retired) WordPress integration
`widget/` and `wordpress-integration/` contain the original vanilla-JS widget and PHP loader snippet for the old WordPress frontend. No longer needed post-migration — kept for reference only.

## Growing beyond this MVP
This ships with simple keyword-based matching, which works well for a knowledge base of dozens to low hundreds of entries. If you outgrow that, swap `app/retrieval/search.py` for a real embeddings + vector DB setup (Pinecone/pgvector) — the merge logic (manual-wins-over-auto) can stay the same, just applied at the vector-search layer instead of keyword scoring.

