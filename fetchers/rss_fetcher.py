import concurrent.futures
import time
from datetime import datetime, timedelta, timezone
from typing import List, Tuple

import feedparser
from bs4 import BeautifulSoup
from tqdm import tqdm

from core.db import save_items

def parse_date(entry) -> datetime | None:
    """Parses the publication date of an RSS entry."""
    date_struct = getattr(entry, "published_parsed", None) or getattr(
        entry, "updated_parsed", None
    )
    if date_struct:
        return datetime.fromtimestamp(time.mktime(date_struct), tz=timezone.utc)
    return None

def fetch_feed(feed: dict, cutoff_time: datetime) -> List[dict]:
    """Fetches a single RSS feed and filters for recent articles."""
    entries = []
    try:
        parsed = feedparser.parse(
            feed["url"], agent="Mozilla/5.0 (compatible; InspireCLI/1.0)"
        )
        for entry in parsed.entries:
            pub_date = parse_date(entry)
            if not pub_date or pub_date <= cutoff_time:
                continue

            summary_html = getattr(entry, "summary", "")
            if summary_html:
                soup = BeautifulSoup(str(summary_html), "html.parser")
                clean_summary = soup.get_text()[:800]
            else:
                clean_summary = ""

            entries.append(
                {
                    "title": entry.title,
                    "link": entry.link,
                    "published_at": pub_date.isoformat(),
                    "summary": clean_summary.replace("\n", " ").strip(),
                    "source_name": getattr(parsed.feed, "title", feed["name"]),
                }
            )
    except Exception:
        pass
    return entries

def fetch_rss_feeds(feeds: List[dict], days: int) -> Tuple[int, int, int]:
    """
    Fetches all RSS feeds in parallel and saves them to the database.
    Returns (inserted_count, success_feed_count, fail_feed_count).
    """
    cutoff_time = datetime.now(timezone.utc) - timedelta(days=days)
    all_entries = []
    success_count = 0
    fail_count = 0

    print(f"Fetching {len(feeds)} RSS feeds (last {days}d)...")

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        future_to_feed = {
            executor.submit(fetch_feed, feed, cutoff_time): feed for feed in feeds
        }
        results = list(
            tqdm(
                concurrent.futures.as_completed(future_to_feed),
                total=len(feeds),
                unit="feed",
                desc="RSS Fetch",
            )
        )

    for future in results:
        try:
            entries = future.result()
            if entries:
                all_entries.extend(entries)
                success_count += 1
            else:
                fail_count += 1
        except Exception:
            fail_count += 1

    # Deduplicate by link
    unique_entries = {e["link"]: e for e in all_entries}.values()
    
    # Save to SQLite
    inserted_count = save_items(list(unique_entries), source_type="rss")

    print(f"Done: {inserted_count} new articles inserted ({success_count} feeds OK, {fail_count} failed/empty).")
    return inserted_count, success_count, fail_count
