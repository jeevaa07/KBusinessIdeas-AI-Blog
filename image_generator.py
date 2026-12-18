
import os
import base64
import re
import uuid
import requests

from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGE_DIR = ROOT / "images"

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")

API_TOKEN = (
    os.getenv("CLOUDFLARE_IMAGE_API_TOKEN")
    or os.getenv("CLOUDFLARE_API_TOKEN")
)

MODEL = "@cf/black-forest-labs/flux-1-schnell"


# Important topics only
IMPORTANT_TOPICS = {
    "business": [
        "business idea", "small business", "startup",
        "entrepreneur", "business plan", "home business"
    ],
    "online_business": [
        "make money online", "online business",
        "freelancing", "affiliate marketing",
        "dropshipping", "ecommerce", "e-commerce"
    ],
    "finance": [
        "personal finance", "money management",
        "financial freedom", "passive income",
        "saving money", "budgeting"
    ],
    "investing": [
        "stock market", "investing", "investment",
        "mutual fund", "sip", "stocks", "trading"
    ],
    "marketing": [
        "digital marketing", "seo", "content marketing",
        "social media marketing", "email marketing",
        "online advertising"
    ],
    "technology": [
        "artificial intelligence", "ai tools",
        "technology trends", "automation",
        "online tools"
    ],
    "insurance": [
        "insurance", "life insurance",
        "health insurance", "business insurance"
    ]
}


def get_image_category(topic: str):
    topic_lower = topic.lower()

    for category, keywords in IMPORTANT_TOPICS.items():
        if any(keyword in topic_lower for keyword in keywords):
            return category

    return None


def create_image_prompt(topic: str, category: str):
    return f"""
Create a professional, realistic featured image for a business
and finance blog article.

Article topic: {topic}

Category: {category}

Requirements:
- Image must visually match the exact article topic.
- Professional editorial photography style.
- Modern, clean and premium appearance.
- Realistic objects and environment.
- Balanced composition.
- Suitable for a business website.
- Wide landscape 16:9 composition.
- High quality and visually attractive.
- No text, no letters, no watermark, no logo.
"""


def generate_image(prompt: str, filename: str = None):

    if not ACCOUNT_ID or not API_TOKEN:
        raise RuntimeError("Cloudflare image credentials missing.")

    IMAGE_DIR.mkdir(exist_ok=True)

    if not filename:
        safe_name = re.sub(
            r"[^a-z0-9]+", "-", prompt.lower()
        ).strip("-")[:40]

        filename = f"{safe_name}-{uuid.uuid4().hex[:8]}.png"

    if not filename.lower().endswith(".png"):
        filename = filename.rsplit(".", 1)[0] + ".png"

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{ACCOUNT_ID}/ai/run/{MODEL}"
    )

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json={"prompt": prompt, "steps": 4},
            timeout=300
        )

        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "application/json" in content_type:
            result = response.json()

            if not result.get("success", True):
                raise RuntimeError(
                    f"Cloudflare error: {result.get('errors')}"
                )

            image_data = result.get("result")

            if isinstance(image_data, dict):
                image_data = image_data.get("image")

            if not image_data:
                image_data = result.get("image")

            if not image_data or not isinstance(image_data, str):
                raise RuntimeError("No Base64 image found.")

            image_bytes = base64.b64decode(image_data)

        else:
            image_bytes = response.content

        if not image_bytes:
            raise RuntimeError("Generated image is empty.")

        file_path = IMAGE_DIR / filename
        file_path.write_bytes(image_bytes)

        return str(file_path)

    except requests.RequestException as e:
        raise RuntimeError(
            f"Cloudflare image API failed: {e}"
        ) from e


def generate_featured_image(topic: str):

    category = get_image_category(topic)

    if not category:
        print(f"Image skipped: {topic}")
        return None

    prompt = create_image_prompt(topic, category)

    print(f"Generating image for: {topic}")

    return generate_image(prompt)


def upload_image_to_github(file_path: str):

    github_token = os.getenv("GITHUB_TOKEN")

    if not github_token:
        raise RuntimeError("GitHub token is missing.")

    filename = Path(file_path).name
    image_bytes = Path(file_path).read_bytes()

    api_url = (
        "https://api.github.com/repos/"
        "jeevaa07/KBusinessIdeas-AI-Blog/contents/images/"
        f"{filename}"
    )

    headers = {
        "Authorization": f"Bearer {github_token}",
        "Accept": "application/vnd.github+json"
    }

    payload = {
        "message": f"Add featured image: {filename}",
        "content": base64.b64encode(image_bytes).decode("utf-8")
    }

    response = requests.put(
        api_url,
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return (
        "https://raw.githubusercontent.com/"
        "jeevaa07/KBusinessIdeas-AI-Blog/main/images/"
        f"{filename}"
    )
