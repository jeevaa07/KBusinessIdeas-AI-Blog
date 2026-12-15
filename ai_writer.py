
import json
import requests
from config import (
    OLLAMA_URL,
    OLLAMA_MODEL,
    MIN_WORDS,
    MAX_WORDS,
    POST_LANGUAGE,
    AUTHOR_STYLE
)


def _ollama(prompt: str, system: str = "", json_mode=False) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "num_ctx": 4096
        }
    }

    if json_mode:
        payload["format"] = "json"

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json=payload,
            timeout=600
        )
        response.raise_for_status()
        return response.json().get("response", "").strip()

    except requests.RequestException as e:
        raise RuntimeError(
            "Could not contact Ollama. Check whether Ollama is running. "
            f"Details: {e}"
        )


def generate_article(topic: str) -> dict:

    system = """
You are a professional business blog writer.
Write original, useful and accurate content.
Never invent statistics, sources or guarantees.
Return only one valid JSON object.
Use double quotes for JSON keys and string values.
Do not use markdown code fences.
"""

    prompt = f"""
Create an SEO blog article for KBusinessIdeas.

Topic: {topic}
Language: {POST_LANGUAGE}
Style: {AUTHOR_STYLE}
Article body target: {MIN_WORDS}-{MAX_WORDS} words.

Return exactly this JSON structure:

{{
  "title": "Article title",
  "meta_description": "150 to 160 character description",
  "labels": ["Business", "Finance", "Ideas"],
  "html": "<h2>Introduction</h2><p>Article content...</p>"
}}

HTML requirements:
- Write a useful introduction.
- Use h2 and h3 headings.
- Include practical examples.
- Include numbered or bullet lists.
- Include a conclusion.
- Include 4 to 6 FAQs.
- Do not include scripts or CSS.
- Do not invent statistics or citations.
- Escape quotation marks correctly inside JSON strings.
- Return valid JSON only.
"""

    for attempt in range(2):
        raw = _ollama(prompt, system, json_mode=True)

        try:
            data = json.loads(raw)

            for key in ("title", "meta_description", "html"):
                if not isinstance(data.get(key), str) or not data[key].strip():
                    raise ValueError(f"Missing or invalid field: {key}")

            labels = data.get("labels", [])
            if not isinstance(labels, list):
                labels = []

            data["labels"] = [
                str(x)[:50] for x in labels[:5]
            ]

            return data

        except (json.JSONDecodeError, ValueError) as e:
            if attempt == 0:
                prompt += """
IMPORTANT: Your previous response was invalid.
Return a complete valid JSON object.
Do not add markdown or explanations.
"""
            else:
                raise ValueError(
                    f"AI JSON error after retry: {e}. Please try again."
                )


def chat_with_ai(message: str, history=None) -> str:

    history = history or []

    context = "\n".join(
        f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
        for m in history[-6:]
    )

    prompt = f"""
You are the KBusinessIdeas blog assistant.
Help with business, blogging, marketing and personal finance education.
Use simple English.
Do not invent facts or guarantee investment returns.

Conversation:
{context}

User: {message}
Assistant:
"""

    return _ollama(prompt)
