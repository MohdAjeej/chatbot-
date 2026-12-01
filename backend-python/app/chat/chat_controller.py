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
# 
# With improved scoring (exact matches get +20, generic matches get +3):
# - "kesar honey" query → Kesar Honey gets ~35, other honey products get ~15
# - Score gap = 20, so only Kesar Honey's image shows (gap > margin)
IMAGE_RELEVANCE_MARGIN = 5


async def handle_chat_message(
    user_message: str, history: List[Dict[str, str]] = None, context_filter: str = "both"
) -> Dict[str, Any]:
    scored_matches = search_with_scores(user_message, context_filter=context_filter)

    # Guardrail: if nothing relevant was found, don't call the model at all —
    # just return the fallback. This keeps off-topic questions from ever
    # reaching Claude with irrelevant/empty context.
    if not scored_matches:
        return {"reply": FALLBACK_MESSAGE, "images": []}

    matches = [entry for entry, _ in scored_matches]
    system_prompt = build_system_prompt(matches)
    reply = await ask_llm(system_prompt, user_message, history or [])

    top_score = scored_matches[0][1]
    images = [
        entry["image"]
        for entry, score in scored_matches
        if entry.get("image") and score >= top_score - IMAGE_RELEVANCE_MARGIN
    ]

    return {"reply": reply, "images": images}
