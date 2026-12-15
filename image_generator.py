
import os
import base64
import requests
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/black-forest-labs/flux-1-schnell"


def generate_image(prompt: str, filename: str = "blog_image.jpg"):

    if not ACCOUNT_ID or not API_TOKEN:
        raise RuntimeError(
            "Cloudflare Account ID or API Token missing in .env"
        )

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{ACCOUNT_ID}/ai/run/{MODEL}"
    )

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "prompt": prompt,
        "steps": 4
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=300
        )
        response.raise_for_status()

        result = response.json()

        # Cloudflare REST API response
        image_base64 = result.get("result", {}).get("image")

        # Also support a direct image field
        if not image_base64:
            image_base64 = result.get("image")

        if not image_base64:
            raise RuntimeError(
                f"Image missing in Cloudflare response: {str(result)[:500]}"
            )

        image_bytes = base64.b64decode(image_base64)

        output_folder = ROOT / "generated_images"
        output_folder.mkdir(exist_ok=True)

        file_path = output_folder / filename
        file_path.write_bytes(image_bytes)

        return str(file_path)

    except requests.RequestException as e:
        raise RuntimeError(
            f"Cloudflare API request failed: {e}"
        )
