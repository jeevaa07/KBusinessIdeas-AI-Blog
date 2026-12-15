
import os
import json
import requests

from config import (
    MIN_WORDS,
    MAX_WORDS,
    POST_LANGUAGE,
    AUTHOR_STYLE
)

CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/google/gemma-4-26b-a4b-it"


def _cloudflare(prompt: str, system: str = "") -> str:

    if not CLOUDFLARE_ACCOUNT_ID or not CLOUDFLARE_API_TOKEN:
        raise RuntimeError(
            "Cloudflare credentials are missing. "
            "Check your .env file or GitHub Secrets."
        )

    url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/ai/run/{MODEL}"
    )

    headers = {
        "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 4096,
        "temperature": 0.3
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=180
        )

        response.raise_for_status()
        result = response.json()

        if not result.get("success"):
            raise RuntimeError(
                f"Cloudflare AI error: {result.get('errors')}"
            )

        output = result.get("result", {})

        # Read text from Cloudflare chat completion response
        choices = output.get("choices", [])

        if not choices:
            raise RuntimeError(
                f"Cloudflare returned no choices: {output}"
            )

        text = (
            choices[0]
            .get("message", {})
            .get("content", "")
        )

        if not isinstance(text, str) or not text.strip():
            raise RuntimeError(
                "Cloudflare returned an empty text response."
            )

        return text.strip()

    except requests.RequestException as e:
        raise RuntimeError(
            f"Cloudflare AI request failed: {e}"
        )


def generate_article(topic: str) -> dict:

    system = """
You are a professional business blog writer.
Write original, useful and accurate content.
Never invent statistics, sources or guarantees.
Return only one valid JSON object.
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

Requirements:
- Useful introduction.
- Use h2 and h3 headings.
- Include practical examples.
- Include numbered or bullet lists.
- Include a conclusion.
- Include 4 to 6 FAQs.
- No scripts or CSS.
- Do not invent statistics or citations.
- Return valid JSON only.
"""

    for attempt in range(2):

        raw = _cloudflare(prompt, system)

        try:
            start = raw.find("{")
            end = raw.rfind("}")

            if start == -1 or end == -1:
                raise ValueError("JSON object not found")

            data = json.loads(raw[start:end + 1])

            for key in ("title", "meta_description", "html"):
                if (
                    not isinstance(data.get(key), str)
                    or not data[key].strip()
                ):
                    raise ValueError(f"Missing field: {key}")

            labels = data.get("labels", [])

            if not isinstance(labels, list):
                labels = []

            data["labels"] = [
                str(x)[:50] for x in labels[:5]
            ]

            return data

        except (json.JSONDecodeError, ValueError) as e:

            if attempt == 0:
                prompt += (
                    "\nReturn only a complete valid JSON object."
                )
            else:
                raise ValueError(f"AI JSON error: {e}")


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

    return _cloudflare(
        prompt,
        "You are a helpful business and blogging assistant."
    )
