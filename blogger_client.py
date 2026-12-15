
import os
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import GOOGLE_CREDENTIALS, TOKEN_FILE, BLOG_URL

SCOPES = ["https://www.googleapis.com/auth/blogger"]


def get_service():

    # GitHub Actions: use GitHub Secrets
    client_id = os.getenv("BLOGGER_CLIENT_ID")
    client_secret = os.getenv("BLOGGER_CLIENT_SECRET")
    refresh_token = os.getenv("BLOGGER_REFRESH_TOKEN")

    if client_id and client_secret and refresh_token:

        creds = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
            scopes=SCOPES
        )

        creds.refresh(Request())

    else:
        # Local computer: use credentials.json and token.json
        if not GOOGLE_CREDENTIALS.exists():
            raise FileNotFoundError(
                f"Missing {GOOGLE_CREDENTIALS.name}. "
                "Place credentials.json beside dashboard.py."
            )

        creds = None

        if TOKEN_FILE.exists():
            creds = Credentials.from_authorized_user_file(
                str(TOKEN_FILE), SCOPES
            )

        if not creds or not creds.valid:

            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())

            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(GOOGLE_CREDENTIALS), SCOPES
                )

                creds = flow.run_local_server(
                    port=0,
                    prompt="consent"
                )

            TOKEN_FILE.write_text(
                creds.to_json(),
                encoding="utf-8"
            )

    return build(
        "blogger",
        "v3",
        credentials=creds,
        cache_discovery=False
    )


def get_blog_id(service):

    try:
        blog = service.blogs().getByUrl(
            url=BLOG_URL
        ).execute()

        return blog["id"]

    except HttpError as e:
        raise RuntimeError(
            f"Blogger API error while finding blog: {e}"
        ) from e


def publish_post(article: dict, draft: bool = False) -> dict:

    service = get_service()
    blog_id = get_blog_id(service)

    body = {
        "kind": "blogger#post",
        "title": article["title"],
        "content": article["html"],
        "labels": article.get("labels", [])
    }

    try:
        result = service.posts().insert(
            blogId=blog_id,
            body=body,
            isDraft=draft
        ).execute()

        return {
            "id": result.get("id"),
            "url": result.get("url"),
            "title": result.get("title"),
            "status": "Draft saved" if draft else "Published"
        }

    except HttpError as e:
        raise RuntimeError(
            f"Blogger publishing error: {e}"
        ) from e


def test_connection():

    service = get_service()

    try:
        blog = service.blogs().getByUrl(
            url=BLOG_URL
        ).execute()

        return {
            "name": blog.get("name"),
            "url": blog.get("url"),
            "id": blog.get("id")
        }

    except HttpError as e:
        raise RuntimeError(
            f"Blogger connection error: {e}"
        ) from e
