import json
import re
from pathlib import Path
from typing import List, Dict, Any
import os

DATA_DIR = Path(__file__).parent.parent / "data"
MANUAL_PATH = DATA_DIR / "manual_knowledge.json"
AUTO_PATH = DATA_DIR / "auto_knowledge.json"

# Manual entries get a flat score bonus so they win over auto-crawled content
# when both match a query about the same topic (e.g. pricing, hours).
MANUAL_PRIORITY_BONUS = 10

_manual_entries: List[Dict[str, Any]] = []
_auto_entries: List[Dict[str, Any]] = []


def _get_entry_category(entry: Dict[str, Any]) -> str:
    """
    Determines if an entry belongs to 'dental' (Spreading Smiles) or 'wellness' (OJAS)
    based on its ID prefix.
    """
    entry_id = entry.get("id", "")
    
    # Dental clinic related IDs
    dental_prefixes = ["clinic-", "services-", "pricing-", "doctor-", "international-", "why-choose"]
    
    # OJAS wellness related IDs  
    wellness_prefixes = ["ojas-", "product-", "gift-", "blog-"]
    
    # Offers can belong to either based on their ID
    if entry_id.startswith("offer-"):
        # Referral, hotel, family checkup, smile campaign = dental
        if any(x in entry_id for x in ["referral", "hotel", "family", "smile-for"]):
            return "dental"
        return "wellness"
    
    for prefix in dental_prefixes:
        if entry_id.startswith(prefix):
            return "dental"
    
    for prefix in wellness_prefixes:
        if entry_id.startswith(prefix):
            return "wellness"
    
    # Default to both if unclear
    return "both"


def _is_blog_entry(entry: Dict[str, Any]) -> bool:
    """Check if entry is a blog article (informational content vs product)."""
    return entry.get("id", "").startswith("blog-")


def _load_json(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_knowledge_base() -> None:
    """Loads both knowledge sources from disk into memory."""
    global _manual_entries, _auto_entries
    _manual_entries = _load_json(MANUAL_PATH)
    _auto_entries = _load_json(AUTO_PATH)


load_knowledge_base()


def _score_entry(query: str, entry: Dict[str, Any]) -> int:
    """
    Simple relevance scoring: counts keyword/topic/content overlap between
    the user's query and a knowledge entry. Good enough for a knowledge base
    of dozens to low hundreds of entries. Swap for embeddings + a vector DB
    (e.g. pgvector, Pinecone) if this grows much larger or phrasing varies a lot.
    
    Enhanced with exact matching: If user asks for specific product (e.g. "kesar honey"),
    that exact product gets much higher score than related products.
    
    Blog entries get lower priority than actual products when both match,
    so "birthday gift hamper" query shows products (with images) before the blog.
    
    Entries with images get bonus when competing with blog entries, ensuring
    visual products are prioritized over informational content.
    """
    q = query.lower()
    score = 0
    
    # Check for exact topic match first (e.g. "Kesar Honey" topic matches "kesar honey" query)
    topic = entry.get("topic", "").lower()
    if topic and topic in q:
        # Exact topic match gets high bonus
        score += 20
    
    # Check for exact keyword phrase match (e.g. "kesar honey" keyword matches "kesar honey" query)
    exact_match_found = False
    for keyword in entry.get("keywords", []):
        keyword_lower = keyword.lower()
        if keyword_lower in q:
            # Check if this is an exact multi-word match vs partial match
            # e.g. "kesar honey" is exact, but "honey" in "kesar honey" is partial
            query_words = set(re.split(r"\W+", q))
            keyword_words = set(re.split(r"\W+", keyword_lower))
            
            # If all words in keyword appear in query, it's a strong match
            if keyword_words.issubset(query_words):
                if len(keyword_words) > 1:  # Multi-word exact match
                    score += 15
                    exact_match_found = True
                else:  # Single word match
                    score += 3
            else:
                score += 2  # Partial match

    # Content word matching (less important than keywords)
    content_words = set(re.split(r"\W+", entry.get("content", "").lower()))
    query_words = [w for w in re.split(r"\W+", q) if len(w) > 3]
    for word in query_words:
        if word in content_words:
            score += 1
    
    # Blog entries get a penalty when competing with actual products
    # This ensures "birthday gift hamper" shows products (with images) before the blog
    if _is_blog_entry(entry):
        score = int(score * 0.5)  # 50% penalty for blogs
    
    # Entries with images get a bonus when score is close (within 10 points)
    # This helps products with images win over blog entries
    if entry.get("image") and score > 15:
        score += 8  # Bonus for having a visual product image

    return score


def search_with_scores(query: str, top_n: int = 3, min_score: int = 2, context_filter: str = "both") -> List[tuple]:
    """
    Same matching as search(), but returns (entry, score) pairs instead of
    just entries. Used when callers need to know HOW relevant each match is
    relative to the others — e.g. to decide which matched entries' images
    are relevant enough to show, vs. entries that only weakly tagged along.
    
    Args:
        context_filter: "dental", "wellness", or "both" to filter content by category
    """
    manual_scored = [
        (entry, _score_entry(query, entry) + MANUAL_PRIORITY_BONUS)
        for entry in _manual_entries
    ]
    auto_scored = [
        (entry, _score_entry(query, entry))
        for entry in _auto_entries
    ]

    combined = manual_scored + auto_scored
    
    # Filter by category if specified
    if context_filter != "both":
        combined = [
            (entry, score) for entry, score in combined
            if _get_entry_category(entry) in [context_filter, "both"]
        ]
    
    combined = [pair for pair in combined if pair[1] >= min_score]
    combined.sort(key=lambda pair: pair[1], reverse=True)

    return combined[:top_n]


def search(query: str, top_n: int = 3, min_score: int = 2, context_filter: str = "both") -> List[Dict[str, Any]]:
    """
    Returns the top N matching knowledge entries for a query, checking
    manually curated facts first (pricing, hours, key claims) and only
    falling back to auto-crawled site content when nothing manual matches
    well enough. This keeps critical facts under your control while letting
    everything else stay automatically up to date with your live site.
    
    Args:
        context_filter: "dental", "wellness", or "both" to filter content by category
    """
    return [entry for entry, _ in search_with_scores(query, top_n, min_score, context_filter)]


def reload() -> None:
    """Call after auto_crawl.py runs to pick up freshly crawled content
    without restarting the server."""
    load_knowledge_base()
