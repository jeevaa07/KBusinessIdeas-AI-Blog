
import os
import base64
import re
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


def generate_image(prompt: str, filename: str = None):

    if not ACCOUNT_ID or not API_TOKEN:
        raise RuntimeError("Cloudflare image credentials missing.")

    IMAGE_DIR.mkdir(exist_ok=True)

    if not filename:
        safe_name = re.sub(
            r"[^a-z0-9]+", "-", prompt.lower()
        ).strip("-")[:50]
        filename = f"{safe_name or 'blog-image'}.png"

    if not filename.endswith(".png"):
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
        result = response.json()

        if not result.get("success"):
            raise RuntimeError(
                f"Cloudflare error: {result.get('errors')}"
            )

        image_base64 = result.get("result", {}).get("image")

        if not image_base64:
            raise RuntimeError("No image returned by Cloudflare.")

        image_bytes = base64.b64decode(image_base64)

        file_path = IMAGE_DIR / filename
        file_path.write_bytes(image_bytes)

        return str(file_path)

    except requests.RequestException as e:
        raise RuntimeError(
            f"Cloudflare image API failed: {e}"
        ) from e
