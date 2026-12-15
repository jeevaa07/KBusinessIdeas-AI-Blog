import time
import logging
from datetime import datetime
from zoneinfo import ZoneInfo
import schedule
from ai_writer import generate_article
from blogger_client import publish_post
from storage import record_post
from config import POST_TIMES, TIMEZONE, ROOT

logging.basicConfig(
    filename=ROOT / "scheduler.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
TOPICS_FILE = ROOT / "topics.txt"
STATE_FILE = ROOT / "topic_index.txt"

def next_topic():
    topics = [x.strip() for x in TOPICS_FILE.read_text(encoding="utf-8").splitlines()
              if x.strip() and not x.strip().startswith("#")]
    if not topics:
        raise RuntimeError("Add article topics to topics.txt")
    try:
        index = int(STATE_FILE.read_text().strip())
    except Exception:
        index = 0
    topic = topics[index % len(topics)]
    STATE_FILE.write_text(str(index + 1), encoding="utf-8")
    return topic

def publish_daily():
    try:
        topic = next_topic()
        logging.info("Generating article for topic: %s", topic)
        article = generate_article(topic)
        result = publish_post(article, draft=False)
        record_post(article, result, topic)
        logging.info("Published: %s", result.get("url"))
        print(f"Published: {result.get('title')} - {result.get('url')}")
    except Exception:
        logging.exception("Scheduled publication failed")
        print("Publication failed. Check scheduler.log")

def main():
    tz = ZoneInfo(TIMEZONE)
    print(f"Scheduler running. Timezone: {TIMEZONE}. Daily times: {', '.join(POST_TIMES)}")
    for post_time in POST_TIMES:
        schedule.every().day.at(post_time).do(publish_daily)
    while True:
        # schedule uses the computer's local clock; set Windows timezone to India.
        schedule.run_pending()
        time.sleep(20)

if __name__ == "__main__":
    main()
