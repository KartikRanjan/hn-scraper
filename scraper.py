#!/usr/bin/env python3
"""
Hacker News Scraper
Scrapes top stories from Hacker News and saves to CSV/JSON.

Usage:
    python scraper.py                  # scrape front page, save to JSON
    python scraper.py --format csv     # save to CSV instead
    python scraper.py --pages 3        # scrape 3 pages
    python scraper.py --output stories # custom output filename
"""

import argparse
import csv
import json
import sys
import time
from datetime import datetime
from typing import NamedTuple

import requests
from bs4 import BeautifulSoup


# --- Data model ---
class Story(NamedTuple):
    """Represents a single HN story."""
    rank: int
    title: str
    url: str
    points: int
    author: str
    comments: int
    hn_url: str

    def to_dict(self) -> dict:
        return self._asdict()


# --- Config ---
BASE_URL = "https://news.ycombinator.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PythonScraper/1.0; learning project)"
}
REQUEST_TIMEOUT = 10  # seconds


# --- Core functions ---
def fetch_page(url: str) -> BeautifulSoup:
    """Fetch a page and return parsed HTML."""
    print(f"  Fetching {url}...")
    response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()  # raises HTTPError for 4xx/5xx
    return BeautifulSoup(response.text, "html.parser")


def parse_stories(soup: BeautifulSoup, start_rank: int = 1) -> list[Story]:
    """Parse HN stories from a BeautifulSoup object."""
    stories = []

    # Each story is in a <tr class="athing"> row
    story_rows = soup.select("tr.athing")

    for i, row in enumerate(story_rows):
        rank = start_rank + i

        # Title and URL are in the story row
        title_tag = row.select_one("span.titleline > a")
        if not title_tag:
            continue

        title = title_tag.get_text(strip=True)
        href = title_tag.get("href", "")

        # Handle relative URLs (Ask HN, Show HN, etc.)
        if href.startswith("item?id="):
            story_url = f"{BASE_URL}/{href}"
        else:
            story_url = href

        hn_url = f"{BASE_URL}/item?id={row['id']}"

        # Points, author, comments are in the next <tr>
        subtext_row = row.find_next_sibling("tr")
        if not subtext_row:
            continue

        subtext = subtext_row.select_one("td.subtext")
        if not subtext:
            continue

        # Points
        points_tag = subtext.select_one("span.score")
        points = int(points_tag.get_text().split()[0]) if points_tag else 0

        # Author
        author_tag = subtext.select_one("a.hnuser")
        author = author_tag.get_text(strip=True) if author_tag else "unknown"

        # Comments
        comment_links = subtext.select("a")
        comments = 0
        for link in comment_links:
            text = link.get_text(strip=True)
            if "comment" in text or "discuss" in text:
                # Extract number (handle "3 comments" or "discuss")
                parts = text.split()
                if parts and parts[0].isdigit():
                    comments = int(parts[0])
                break

        stories.append(Story(
            rank=rank,
            title=title,
            url=story_url,
            points=points,
            author=author,
            comments=comments,
            hn_url=hn_url,
        ))

    return stories


def scrape_hn(pages: int = 1) -> list[Story]:
    """Scrape multiple pages of Hacker News."""
    all_stories = []
    rank = 1

    for page in range(1, pages + 1):
        if page == 1:
            url = BASE_URL
        else:
            url = f"{BASE_URL}/news?p={page}"

        try:
            soup = fetch_page(url)
            stories = parse_stories(soup, start_rank=rank)
            all_stories.extend(stories)
            rank += len(stories)
            print(f"  Page {page}: found {len(stories)} stories")
        except requests.RequestException as e:
            print(f"  Error fetching page {page}: {e}", file=sys.stderr)
            continue

        # Be polite — don't hammer the server
        if page < pages:
            time.sleep(1)

    return all_stories


# --- Output functions ---
def save_json(stories: list[Story], filepath: str) -> None:
    """Save stories to a JSON file."""
    data = {
        "scraped_at": datetime.now().isoformat(),
        "count": len(stories),
        "stories": [s.to_dict() for s in stories],
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(stories)} stories to {filepath}")


def save_csv(stories: list[Story], filepath: str) -> None:
    """Save stories to a CSV file."""
    if not stories:
        print("No stories to save.")
        return

    fieldnames = list(Story._fields)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(s.to_dict() for s in stories)
    print(f"Saved {len(stories)} stories to {filepath}")


def print_stories(stories: list[Story]) -> None:
    """Pretty-print stories to terminal."""
    for s in stories:
        print(f"\n  #{s.rank}. {s.title}")
        print(f"      {s.points} pts | {s.author} | {s.comments} comments")
        print(f"      {s.url}")


# --- CLI ---
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape Hacker News top stories"
    )
    parser.add_argument(
        "--pages", "-p",
        type=int,
        default=1,
        help="Number of pages to scrape (default: 1)"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["json", "csv"],
        default="json",
        help="Output format (default: json)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Output filename (without extension)"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Don't print stories to terminal"
    )
    return parser.parse_args()


def main():
    args = parse_args()

    print(f"Scraping Hacker News ({args.pages} page{'s' if args.pages > 1 else ''})...")
    stories = scrape_hn(pages=args.pages)

    if not stories:
        print("No stories found!", file=sys.stderr)
        sys.exit(1)

    # Always print summary
    print(f"\nFound {len(stories)} stories total.\n")

    # Print to terminal unless quiet
    if not args.quiet:
        print_stories(stories)

    # Save to file
    output_name = args.output or "hn_stories"
    ext = args.format
    filepath = f"{output_name}.{ext}"

    if ext == "json":
        save_json(stories, filepath)
    elif ext == "csv":
        save_csv(stories, filepath)


if __name__ == "__main__":
    main()
