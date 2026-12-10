import json
import re
from pathlib import Path
from typing import List, Dict, Any

DATA_DIR = Path(__file__).parent.parent / "data"
MANUAL_PATH = DATA_DIR / "manual_knowledge.json"
AUTO_PATH = DATA_DIR / "auto_knowledge.json"

# Manual entries get a flat score bonus so they win over auto-crawled content
# when both match a query about the same topic (e.g. pricing, hours).
MANUAL_PRIORITY_BONUS = 10

_manual_entries: List[Dict[str, Any]] = []
_auto_entries: List[Dict[str, Any]] = []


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
    """
    q = query.lower()
    score = 0

    for keyword in entry.get("keywords", []):
        if re.search(rf"(?<!\w){re.escape(keyword.lower())}(?!\w)", q):
            score += 3

    if entry.get("topic", "").lower() in q:
        score += 2

    content_words = set(re.split(r"\W+", entry.get("content", "").lower()))
    query_words = [w for w in re.split(r"\W+", q) if len(w) > 3]
    for word in query_words:
        if word in content_words:
            score += 1

    return score


def search_with_scores(query: str, top_n: int = 3, min_score: int = 2) -> List[tuple]:
    """
    Same matching as search(), but returns (entry, score) pairs instead of
    just entries. Used when callers need to know HOW relevant each match is
    relative to the others — e.g. to decide which matched entries' images
    are relevant enough to show, vs. entries that only weakly tagged along.
    """
    manual_scored = []
    for entry in _manual_entries:
        relevance = _score_entry(query, entry)
        if relevance >= min_score:
            manual_scored.append((entry, relevance + MANUAL_PRIORITY_BONUS))

    auto_scored = []
    for entry in _auto_entries:
        relevance = _score_entry(query, entry)
        if relevance >= min_score:
            auto_scored.append((entry, relevance))

    combined = manual_scored + auto_scored
    combined.sort(key=lambda pair: pair[1], reverse=True)

    return combined[:top_n]


def search(query: str, top_n: int = 3, min_score: int = 2) -> List[Dict[str, Any]]:
    """
    Returns the top N matching knowledge entries for a query, checking
    manually curated facts first (pricing, hours, key claims) and only
    falling back to auto-crawled site content when nothing manual matches
    well enough. This keeps critical facts under your control while letting
    everything else stay automatically up to date with your live site.
    """
    return [entry for entry, _ in search_with_scores(query, top_n, min_score)]


def reload() -> None:
    """Call after auto_crawl.py runs to pick up freshly crawled content
    without restarting the server."""
    load_knowledge_base()
