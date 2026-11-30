import os
from typing import List, Dict
from openai import OpenAI

# Groq's API is OpenAI-compatible, so we just point the OpenAI SDK at Groq's
# endpoint. Get a free key at https://console.groq.com (no credit card needed).
_client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

# Llama 3.3 70B is a strong free general-purpose model on Groq.
# Other free options: "llama-3.1-8b-instant" (faster, lighter),
# "mixtral-8x7b-32768" (bigger context window).
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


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
