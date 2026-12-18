
import os
import time
import logging
import argparse
import html

from zoneinfo import ZoneInfo

import schedule

from ai_writer import generate_article
from image_generator import (
    generate_featured_image,
    upload_image_to_github
)
from blogger_client import publish_post
from storage import record_post, is_duplicate_topic
from config import POST_TIMES, TIMEZONE, ROOT


logging.basicConfig(
    filename=ROOT / "scheduler.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

TOPICS_FILE = ROOT / "topics.txt"
STATE_FILE = ROOT / "topic_index.txt"


def next_topic():

    topics = [
        x.strip()
        for x in TOPICS_FILE.read_text(encoding="utf-8").splitlines()
        if x.strip() and not x.strip().startswith("#")
    ]

    if not topics:
        raise RuntimeError("Add article topics to topics.txt")

    try:
        index = int(
            STATE_FILE.read_text(encoding="utf-8").strip()
        )
    except Exception:
        index = 0

    # Find next topic that has not already been recorded
    for offset in range(len(topics)):
        topic = topics[(index + offset) % len(topics)]

        if not is_duplicate_topic(topic):
            next_index = (index + offset + 1) % len(topics)

            STATE_FILE.write_text(
                str(next_index),
                encoding="utf-8"
            )

            return topic

    raise RuntimeError(
        "All topics have already been used. Add new topics to topics.txt."
    )


def add_featured_image(article, topic):

    image_path = generate_featured_image(topic)

    if not image_path:
        logging.info("Image skipped for topic: %s", topic)
        return article

    image_url = upload_image_to_github(image_path)

    title = html.escape(
        str(article.get("title", topic)),
        quote=True
    )

    image_html = (
        f'<div class="featured-image">'
        f'<img src="{image_url}" '
        f'alt="{title}" '
        f'width="1200" height="675" '
        f'style="width:100%;height:auto;" />'
        f'</div>'
    )

    article["html"] = (
        image_html + article.get("html", "")
    )

    logging.info("Featured image uploaded: %s", image_url)

    return article


def publish_daily():

    try:
        topic = next_topic()

        logging.info(
            "Generating article for topic: %s",
            topic
        )

        article = generate_article(topic)

        try:
            article = add_featured_image(article, topic)

        except Exception:
            logging.exception(
                "Image generation failed. Publishing without image."
            )

        draft_mode = (
            os.getenv("BLOGGER_DRAFT", "true").lower() == "true"
        )

        result = publish_post(
            article,
            draft=draft_mode
        )

        record_post(article, result, topic)

        logging.info(
            "%s: %s",
            result.get("status"),
            result.get("url")
        )

        print(
            f"{result.get('status')}: "
            f"{result.get('title')} - {result.get('url')}"
        )

    except Exception:
        logging.exception("Scheduled publication failed")
        print("Publication failed. Check scheduler.log")
        raise


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--once",
        action="store_true",
        help="Generate and publish one article, then exit."
    )

    args = parser.parse_args()

    if args.once:
        print("Running one article generation...")
        publish_daily()
        return

    ZoneInfo(TIMEZONE)

    print(
        f"Scheduler running. Timezone: {TIMEZONE}. "
        f"Daily times: {', '.join(POST_TIMES)}"
    )

    for post_time in POST_TIMES:
        schedule.every().day.at(post_time).do(publish_daily)

    while True:
        schedule.run_pending()
        time.sleep(20)


if __name__ == "__main__":
    main()
