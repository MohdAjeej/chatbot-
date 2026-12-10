from typing import List, Dict, Any
from app.retrieval.search import (
    search_with_scores,
    find_exact_products,
)
from app.chat.system_prompt import build_system_prompt
from app.chat.llm_client import ask_llm

FALLBACK_MESSAGE = (
    "I don't have information about that on our site. "
    "For anything specific, please contact us directly "
    "and our team will help."
)

IMAGE_RELEVANCE_MARGIN = 2

import re

def is_relevant_non_product_image(query, entry):
    def normalize(value):
        return " ".join(re.findall(r"\w+", value.casefold()))

    q = normalize(query)
    topic = normalize(entry.get("topic", ""))

    if not entry.get("image"):
        return False

    if topic and re.search(
        rf"(?<!\w){re.escape(topic)}(?!\w)", q
    ):
        return True

    generic_keywords = {
        "about", "clinic", "product", "price",
        "buy", "show", "image", "photo",
        "information", "details", "wellness",
        "blog", "article", "offer", "campaign",
        "guide", "health", "overview"
    }

    for keyword in entry.get("keywords", []):
        keyword = normalize(keyword)

        if not keyword or keyword in generic_keywords:
            continue

        if re.search(
            rf"(?<!\w){re.escape(keyword)}(?!\w)", q
        ):
            return True

    return False



async def handle_chat_message(
    user_message: str,
    history: List[Dict[str, str]] = None
) -> Dict[str, Any]:

    exact_products = find_exact_products(user_message)
    scored_matches = search_with_scores(user_message)

    if exact_products:
        matches = exact_products
        image_entries = exact_products
    elif scored_matches:
        matches = [entry for entry, _ in scored_matches]
        top_score = scored_matches[0][1]

        # Preserve relevant non-product images, such as offers.
        image_entries = [
            entry for entry, score in scored_matches
            if score >= top_score - IMAGE_RELEVANCE_MARGIN
            and not entry.get("id", "").startswith("product-")
            and is_relevant_non_product_image(user_message, entry)
        ]
    else:
        return {
            "reply": FALLBACK_MESSAGE,
            "images": [],
            "matched_topics": [],
        }

    system_prompt = build_system_prompt(matches)
    reply = await ask_llm(
        system_prompt,
        user_message,
        history or []
    )

    images = []
    seen_urls = set()

    for entry in image_entries:
        img = entry.get("image")

        if isinstance(img, str):
            img = {
                "url": img,
                "alt": entry.get("topic", "Product image"),
            }

        if not isinstance(img, dict):
            continue

        url = img.get("url")

        if not url or url in seen_urls:
            continue

        images.append({
            "url": url,
            "alt": img.get("alt") or entry.get(
                "topic", "Product image"
            ),
        })

        seen_urls.add(url)

    product_topics = list(dict.fromkeys(
        entry.get("topic", "").strip()
        for entry in exact_products
        if entry.get("topic", "").strip()
    ))

    print(
        f"[CHAT] Products matched: {len(product_topics)}, "
        f"Images returned: {len(images)}"
    )

    return {
        "reply": reply,
        "images": images,
        "matched_topics": product_topics,
    }
