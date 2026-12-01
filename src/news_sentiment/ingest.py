import argparse
import sys
from http.client import HTTPException

from sqlalchemy.orm import Session

from news_sentiment.config import rss_feeds
from news_sentiment.db import get_engine
from news_sentiment.rss import fetch_feed, insert_new_items, parse_feed


def main() -> int:
    argparse.ArgumentParser(
        description="Fetch RSS feeds and store matching news items."
    ).parse_args()
    fetched = inserted = failed = 0
    with Session(get_engine()) as session:
        for url in rss_feeds():
            try:
                count, items = parse_feed(fetch_feed(url), url)
            except (OSError, HTTPException, ValueError) as error:
                print(f"{url}: {error}", file=sys.stderr)
                failed += 1
                continue
            fetched += count
            inserted += insert_new_items(session, items)
            session.commit()

    print(f"Fetched {fetched} / inserted {inserted} / skipped {fetched - inserted}")
    return int(bool(failed))
