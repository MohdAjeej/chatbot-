import os
from typing import List, Dict
from openai import OpenAI

# Groq's API is OpenAI-compatible, so we just point the OpenAI SDK at Groq's
# endpoint. Get a free key at https://console.groq.com (no credit card needed).
_client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

# Default to Groq's currently supported production model. Override with
# GROQ_MODEL when deploying an account-specific model choice.
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


async def ask_llm(system_prompt: str, user_message: str, history: List[Dict[str, str]] = None) -> str:
    history = history or []
    messages = [
        {"role": "system", "content": system_prompt},
        *history,
        {"role": "user", "content": user_message},
    ]

    response = _client.chat.completions.create(
        model=MODEL,
        max_tokens=500,
        messages=messages,
    )

    return response.choices[0].message.content or ""
