"""
Auto-crawl: pulls live content from one or more WordPress sites and builds
app/data/auto_knowledge.json automatically — no manual editing needed.

This runs on a schedule (see app/scheduler.py) so the bot's site-based
knowledge stays reasonably fresh without you touching a JSON file.

It intentionally does LESS filtering than a human curator would — it strips
obvious boilerplate (short nav/footer fragments) but otherwise trusts your
page content. For anything that must be exact (pricing, hours, medical
claims, contact info), keep those in manual_knowledge.json instead — manual
entries always outrank auto-crawled ones in search.py.

Configure via .env:
  WP_SITE_URLS=https://ihp.ind.in,https://ihp.ind.in/Spreading_Smiles
  (comma-separated, one or more WordPress site URLs / WooCommerce stores)
"""
import os
import re
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional
import requests
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = Path(__file__).parent.parent / "data"
OUT_PATH = DATA_DIR / "auto_knowledge.json"

MIN_CHUNK_WORDS = 25       # skip fragments shorter than this (likely nav/footer junk)
MAX_CHUNK_WORDS = 180      # split long content into roughly this size per entry


def get_site_urls() -> List[str]:
    raw = os.getenv("WP_SITE_URLS", "")
    return [u.strip().rstrip("/") for u in raw.split(",") if u.strip()]


def strip_html(html: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.DOTALL)
    text = re.sub(r"<[^>]*>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


def fetch_all(site_url: str, endpoint: str) -> List[Dict[str, Any]]:
    try:
        res = requests.get(
            f"{site_url}/wp-json/wp/v2/{endpoint}",
            params={"per_page": 100, "_embed": "wp:featuredmedia"},
            timeout=15,
        )
        if res.status_code != 200:
            return []
        return res.json()
    except requests.RequestException:
        return []


def extract_featured_image(item: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Pulls the featured image URL from an _embedded page/post response, if present."""
    try:
        media = item.get("_embedded", {}).get("wp:featuredmedia", [])
        if media and media[0].get("source_url"):
            alt = media[0].get("alt_text") or item.get("title", {}).get("rendered", "")
            return {"url": media[0]["source_url"], "alt": alt}
    except (KeyError, IndexError, TypeError):
        pass
    return None


def extract_first_inline_image(raw_html: str) -> Optional[Dict[str, str]]:
    """Fallback: pulls the first <img> tag straight out of the page's raw HTML
    content, used when there's no featured image set."""
    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>', raw_html)
    if not match:
        return None
    src = match.group(1)
    alt_match = re.search(r'alt=["\']([^"\']*)["\']', match.group(0))
    alt = alt_match.group(1) if alt_match else ""
    return {"url": src, "alt": alt}


def chunk_text(text: str, max_words: int = MAX_CHUNK_WORDS) -> List[str]:
    """Splits long text into paragraph-ish chunks, respecting sentence boundaries."""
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
    """Very simple keyword extraction: significant words from the title,
    plus the most frequent non-trivial words in the text."""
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


def make_id(site_url: str, source_id: str, chunk_index: int) -> str:
    raw = f"{site_url}-{source_id}-{chunk_index}"
    return "auto-" + hashlib.md5(raw.encode()).hexdigest()[:10]


def crawl_site(site_url: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []

    # Pages and posts
    for endpoint in ("pages", "posts"):
        for item in fetch_all(site_url, endpoint):
            title = strip_html(item.get("title", {}).get("rendered", ""))
            raw_html = item.get("content", {}).get("rendered", "")
            content = strip_html(raw_html)
            if not content:
                continue

            # Prefer the featured image; fall back to the first image found
            # in the page's own content if no featured image is set.
            image = extract_featured_image(item) or extract_first_inline_image(raw_html)

            for i, chunk in enumerate(chunk_text(content)):
                entries.append({
                    "id": make_id(site_url, item.get("slug", str(item.get("id"))), i),
                    "topic": title or "Untitled",
                    "keywords": extract_keywords(title, chunk),
                    "content": chunk,
                    "image": image,
                    "source_url": item.get("link"),
                })

    # WooCommerce products, if the store exposes them via the standard REST API
    try:
        res = requests.get(f"{site_url}/wp-json/wc/store/v1/products", timeout=15)
        if res.status_code == 200:
            for product in res.json():
                title = product.get("name", "")
                description = strip_html(product.get("description", "") or product.get("short_description", ""))
                price_html = strip_html(product.get("prices", {}).get("price", ""))
                content = f"{description} Price: {price_html}".strip()
                if not content or len(content.split()) < MIN_CHUNK_WORDS:
                    continue

                images = product.get("images", [])
                image = {"url": images[0]["src"], "alt": images[0].get("alt", title)} if images else None

                entries.append({
                    "id": make_id(site_url, "product-" + str(product.get("id")), 0),
                    "topic": title,
                    "keywords": extract_keywords(title, content),
                    "content": content,
                    "image": image,
                    "source_url": product.get("permalink"),
                })
    except requests.RequestException:
        pass

    return entries


def main():
    site_urls = get_site_urls()
    if not site_urls:
        raise SystemExit(
            "Set WP_SITE_URLS in your .env file first, "
            "e.g. WP_SITE_URLS=https://ihp.ind.in,https://ihp.ind.in/Spreading_Smiles"
        )

    all_entries: List[Dict[str, Any]] = []
    for site_url in site_urls:
        print(f"Crawling {site_url} ...")
        site_entries = crawl_site(site_url)
        print(f"  found {len(site_entries)} content chunks")
        all_entries.extend(site_entries)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(all_entries, indent=2), encoding="utf-8")
    print(f"Saved {len(all_entries)} auto-crawled entries to {OUT_PATH}")


if __name__ == "__main__":
    main()
