
import json
from pathlib import Path
from datetime import datetime
from config import ROOT

LOG_FILE = ROOT / "published_posts.json"


def read_log():
    if not LOG_FILE.exists():
        return []

    try:
        return json.loads(
            LOG_FILE.read_text(encoding="utf-8")
        )
    except Exception:
        return []


def normalize_topic(topic):
    return " ".join(str(topic).lower().strip().split())


def is_duplicate_topic(topic):
    rows = read_log()
    current_topic = normalize_topic(topic)

    for row in rows:
        old_topic = normalize_topic(row.get("topic", ""))

        if old_topic == current_topic:
            return True

    return False


def record_post(article, result, topic):
    rows = read_log()

    rows.insert(0, {
        "published_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "topic": topic,
        "title": result.get("title", article.get("title")),
        "url": result.get("url"),
        "status": result.get("status")
    })

    LOG_FILE.write_text(
        json.dumps(rows, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
