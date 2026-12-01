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


def llm_settings() -> tuple[str, str | None, str]:
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
    model = os.getenv("LLM_MODEL", "llama3.2").strip()
    if not model:
        raise ValueError("LLM_MODEL must be set to a model name.")
    return base_url, os.getenv("LLM_API_KEY"), model
