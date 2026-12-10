from typing import List, Dict, Any
from app.retrieval.search import search, search_with_scores
from app.chat.system_prompt import build_system_prompt
from app.chat.llm_client import ask_llm

FALLBACK_MESSAGE = (
    "I don't have information about that on our site. For anything specific, "
    "please contact us directly and our team will help."
)

# How close a secondary match's score must be to the top match's score to
# have its image included too. A big gap usually means the secondary entry
# only tagged along via a shared generic keyword (e.g. "honey") rather than
# genuinely being what the visitor asked about — showing its image alongside
# an unrelated answer is more confusing than just showing one correct photo.
IMAGE_RELEVANCE_MARGIN = 2
PRODUCT_TOPIC_MARKERS = (
    "product", "honey", "gift", "hamper", "wedding", "immunity", "booster",
    "juice", "stevia", "aroma", "breathe", "wellness", "herbal",
)


async def handle_chat_message(
    user_message: str, history: List[Dict[str, str]] = None
) -> Dict[str, Any]:
    scored_matches = search_with_scores(user_message)

    # Guardrail: if nothing relevant was found, don't call the model at all —
    # just return the fallback. This keeps off-topic questions from ever
    # reaching Claude with irrelevant/empty context.
    if not scored_matches:
        return {"reply": FALLBACK_MESSAGE, "images": [], "matched_topics": []}

    matches = [entry for entry, _ in scored_matches]
    system_prompt = build_system_prompt(matches)
    reply = await ask_llm(system_prompt, user_message, history or [])

    top_score = scored_matches[0][1]
    images = []
    for entry, score in scored_matches:
        if score >= top_score - IMAGE_RELEVANCE_MARGIN:
            img = entry.get("image")
            if img:
                # Handle both formats: dict with url/alt OR string URL
                if isinstance(img, dict) and img.get("url"):
                    images.append(img)
                elif isinstance(img, str):
                    images.append({"url": img, "alt": entry.get("topic", "Product image")})
    
    # Debug logging
    print(f"[DEBUG] Query: {user_message}")
    print(f"[DEBUG] Top score: {top_score}")
    print(f"[DEBUG] Scored matches: {[(entry.get('id'), score) for entry, score in scored_matches]}")
    print(f"[DEBUG] Images found: {len(images)}")
    for img in images:
        print(f"[DEBUG] Image URL: {img.get('url', 'N/A')}")

    product_topics = []
    for entry in matches:
        topic = entry.get("topic", "").strip()
        searchable = " ".join(
            [entry.get("id", ""), topic, " ".join(entry.get("keywords", []))]
        ).lower()
        if topic and any(marker in searchable for marker in PRODUCT_TOPIC_MARKERS):
            if topic not in product_topics:
                product_topics.append(topic)

    return {"reply": reply, "images": images, "matched_topics": product_topics}
