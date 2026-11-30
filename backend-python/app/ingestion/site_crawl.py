"""
Generic site crawl: pulls live content from any regular website (not
WordPress-specific) and builds app/data/auto_knowledge.json automatically.

Use this instead of auto_crawl.py when your site is NOT running WordPress
(e.g. it's a static Next.js site, or anything else that doesn't expose the
WP REST API). It works by reading actual rendered page HTML instead of a
CMS API, so it works against any site.

How it discovers pages:
  1. Tries {site}/sitemap.xml (and common variants) first — fast and complete
     if present.
  2. Falls back to crawling internal links starting from the homepage,
     staying on the same domain, up to MAX_CRAWL_PAGES / MAX_CRAWL_DEPTH.

Configure via .env:
  SITE_URLS=https://ihp.ind.in,https://ihp.ind.in/Spreading_Smiles
  (comma-separated. Falls back to WP_SITE_URLS if SITE_URLS isn't set, so
  you don't have to touch .env again if you already had that configured.)
  MAX_CRAWL_PAGES=200        (safety cap, default 200)
  MAX_CRAWL_DEPTH=4          (link-following fallback only, default 4)
  CRAWL_DELAY_SECONDS=0.5    (politeness delay between requests, default 0.5)

IMPORTANT — client-rendered sites: this fetches raw HTML with `requests`,
same as a browser's "View Source". If your Next.js site is fully
client-side rendered (content only appears after JS runs — check by viewing
source and seeing if the text is actually there), this script will see
near-empty pages. If that happens, tell me and I'll swap this to a
Playwright-based version that renders JS before extracting text.

This script does not consult robots.txt. It's your own site and your own
data-sync tool, not a third-party crawler — robots.txt is a convention
aimed at external bots, and Python's `requests` doesn't check it by
default. Be a reasonable citizen: keep CRAWL_DELAY_SECONDS at a sane value
so you're not hammering your own server.
"""
import os
import re
import json
import time
import hashlib
from pathlib import Path
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Any, Optional, Set
import requests
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = Path(__file__).parent.parent / "data"
OUT_PATH = DATA_DIR / "auto_knowledge.json"

MIN_CHUNK_WORDS = 25       # skip fragments shorter than this (likely nav/footer junk)
MAX_CHUNK_WORDS = 180      # split long content into roughly this size per entry
MAX_CRAWL_PAGES = int(os.getenv("MAX_CRAWL_PAGES", "200"))
MAX_CRAWL_DEPTH = int(os.getenv("MAX_CRAWL_DEPTH", "4"))
CRAWL_DELAY_SECONDS = float(os.getenv("CRAWL_DELAY_SECONDS", "0.5"))

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; SpreadingSmilesBot/1.0; "
        "+internal knowledge-base sync for our own chatbot)"
    )
}

# Common boilerplate link targets to skip — not real content pages.
SKIP_PATH_PATTERNS = re.compile(
    r"(\.(jpg|jpeg|png|gif|svg|webp|pdf|zip|css|js|ico|xml|json)$"
    r"|/wp-admin|/wp-login|/cart|/checkout|/my-account"
    r"|mailto:|tel:|javascript:|#)",
    re.IGNORECASE,
)


def get_site_urls() -> List[str]:
    raw = os.getenv("SITE_URLS") or os.getenv("WP_SITE_URLS", "")
    return [u.strip().rstrip("/") for u in raw.split(",") if u.strip()]


def strip_html(html: str) -> str:
    text = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", html, flags=re.DOTALL)
    text = re.sub(r"<[^>]*>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"')
    return re.sub(r"\s+", " ", text).strip()


def extract_title(html: str) -> str:
    match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    if match:
        return strip_html(match.group(1))
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.IGNORECASE | re.DOTALL)
    return strip_html(h1.group(1)) if h1 else "Untitled"


def extract_main_content_html(html: str) -> str:
    """Prefer <main>...</main> if present, since it usually excludes nav/footer
    boilerplate. Falls back to <body>, then the whole document."""
    for tag in ("main", "body"):
        match = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", html, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1)
    return html


def extract_og_image(html: str, base_url: str) -> Optional[Dict[str, str]]:
    match = re.search(
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        html, re.IGNORECASE,
    )
    if not match:
        match = re.search(
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
            html, re.IGNORECASE,
        )
    if match:
        return {"url": urljoin(base_url, match.group(1)), "alt": ""}
    return None


def extract_first_inline_image(html: str, base_url: str) -> Optional[Dict[str, str]]:
    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>', html)
    if not match:
        return None
    src = urljoin(base_url, match.group(1))
    alt_match = re.search(r'alt=["\']([^"\']*)["\']', match.group(0))
    alt = alt_match.group(1) if alt_match else ""
    return {"url": src, "alt": alt}


def chunk_text(text: str, max_words: int = MAX_CHUNK_WORDS) -> List[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, current, count = [], [], 0

    for sentence in sentences:
        words = sentence.split()
        if count + len(words) > max_words and current:
            chunks.append(" ".join(current))
            current, count = [], 0
        current.append(sentence)
        count += len(words)

    if current:
        chunks.append(" ".join(current))

    return [c for c in chunks if len(c.split()) >= MIN_CHUNK_WORDS]


def extract_keywords(title: str, text: str, limit: int = 8) -> List[str]:
    stopwords = {
        "the", "and", "for", "are", "with", "you", "your", "this", "that",
        "our", "from", "have", "has", "will", "can", "all", "also", "was",
        "were", "not", "but", "into", "more", "about", "which", "their",
    }
    words = re.findall(r"[a-zA-Z]{4,}", (title + " " + text).lower())
    words = [w for w in words if w not in stopwords]

    freq: Dict[str, int] = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1

    ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
    keywords = [w for w, _ in ranked[:limit]]

    title_words = [w for w in re.findall(r"[a-zA-Z]{4,}", title.lower()) if w not in stopwords]
    for w in title_words:
        if w not in keywords:
            keywords.insert(0, w)

    return keywords[:limit]


def make_id(url: str, chunk_index: int) -> str:
    raw = f"{url}-{chunk_index}"
    return "auto-" + hashlib.md5(raw.encode()).hexdigest()[:10]


def fetch(url: str) -> Optional[str]:
    try:
        res = requests.get(url, headers=HEADERS, timeout=15)
        if res.status_code == 200 and "text/html" in res.headers.get("Content-Type", ""):
            return res.text
        return None
    except requests.RequestException:
        return None


def discover_via_sitemap(site_url: str) -> List[str]:
    """Tries common sitemap locations. Returns [] if none found/parseable."""
    for path in ("/sitemap.xml", "/sitemap_index.xml", "/sitemap-0.xml"):
        xml = fetch(site_url + path)
        if not xml:
            continue
        # Handle sitemap index files (a sitemap of sitemaps) one level deep.
        sub_sitemaps = re.findall(r"<loc>\s*([^<]+\.xml)\s*</loc>", xml)
        urls = re.findall(r"<loc>\s*([^<]+)\s*</loc>", xml)
        urls = [u for u in urls if not u.strip().endswith(".xml")]
        if sub_sitemaps:
            for sm in sub_sitemaps[:20]:  # cap to avoid runaway nested sitemaps
                sub_xml = fetch(sm)
                if sub_xml:
                    urls.extend(re.findall(r"<loc>\s*([^<]+)\s*</loc>", sub_xml))
        if urls:
            return urls
    return []


def discover_via_links(start_url: str, allowed_domain: str) -> List[str]:
    """BFS crawl following internal links from the homepage, same-domain only."""
    visited: Set[str] = set()
    queue = [(start_url, 0)]
    found: List[str] = []

    while queue and len(found) < MAX_CRAWL_PAGES:
        url, depth = queue.pop(0)
        if url in visited or depth > MAX_CRAWL_DEPTH:
            continue
        visited.add(url)

        html = fetch(url)
        time.sleep(CRAWL_DELAY_SECONDS)
        if not html:
            continue

        found.append(url)

        for href in re.findall(r'href=["\']([^"\']+)["\']', html):
            if SKIP_PATH_PATTERNS.search(href):
                continue
            absolute = urljoin(url, href)
            parsed = urlparse(absolute)
            if parsed.netloc != allowed_domain:
                continue
            clean = absolute.split("#")[0].rstrip("/")
            if clean not in visited:
                queue.append((clean, depth + 1))

    return found


def crawl_site(site_url: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    allowed_domain = urlparse(site_url).netloc

    urls = discover_via_sitemap(site_url)
    if urls:
        print(f"  found {len(urls)} URLs via sitemap")
        urls = [u for u in urls if urlparse(u).netloc == allowed_domain][:MAX_CRAWL_PAGES]
    else:
        print("  no sitemap found, falling back to link-following crawl...")
        urls = discover_via_links(site_url, allowed_domain)
        print(f"  found {len(urls)} URLs via link crawl")

    for url in urls:
        html = fetch(url)
        time.sleep(CRAWL_DELAY_SECONDS)
        if not html:
            continue

        title = extract_title(html)
        main_html = extract_main_content_html(html)
        content = strip_html(main_html)
        if not content:
            continue

        image = extract_og_image(html, url) or extract_first_inline_image(main_html, url)

        for i, chunk in enumerate(chunk_text(content)):
            entries.append({
                "id": make_id(url, i),
                "topic": title,
                "keywords": extract_keywords(title, chunk),
                "content": chunk,
                "image": image,
                "source_url": url,
            })

    return entries


def main():
    site_urls = get_site_urls()
    if not site_urls:
        raise SystemExit(
            "Set SITE_URLS in your .env file first, "
            "e.g. SITE_URLS=https://ihp.ind.in,https://ihp.ind.in/Spreading_Smiles"
        )

    all_entries: List[Dict[str, Any]] = []
    for site_url in site_urls:
        print(f"Crawling {site_url} ...")
        site_entries = crawl_site(site_url)
        print(f"  extracted {len(site_entries)} content chunks")
        all_entries.extend(site_entries)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(all_entries, indent=2), encoding="utf-8")
    print(f"Saved {len(all_entries)} auto-crawled entries to {OUT_PATH}")


if __name__ == "__main__":
    main()
