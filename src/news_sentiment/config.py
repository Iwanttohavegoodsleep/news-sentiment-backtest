import os

DEFAULT_FEEDS = (
    "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "https://cointelegraph.com/rss",
    "https://www.cnbc.com/id/100003114/device/rss/rss.html",
)


def database_url() -> str:
    return os.environ["DATABASE_URL"]


def rss_feeds() -> tuple[str, ...]:
    configured = os.getenv("RSS_FEEDS", "")
    return (
        tuple(url.strip() for url in configured.split(",") if url.strip())
        or DEFAULT_FEEDS
    )
