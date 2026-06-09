# hn-scraper

A Python web scraper that fetches the latest stories from [Hacker News](https://news.ycombinator.com) and saves them to JSON or CSV.

Built as a learning project covering core Python fundamentals: HTTP requests, HTML parsing, CLI argument handling, file I/O, and clean code structure.

## Features

- Scrapes the front page (or multiple pages) of Hacker News
- Extracts title, URL, points, author, comment count, and HN discussion link
- Outputs to **JSON** (with metadata) or **CSV**
- Pretty-prints stories to the terminal
- Polite scraping with user-agent headers and rate limiting between pages
- Clean error handling for network failures

## Setup

```bash
# Clone the repo
git clone https://github.com/KartikRanjan/hn-scraper.git
cd hn-scraper

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate
uv pip install requests beautifulsoup4
```

## Usage

```bash
# Basic — scrape front page, save as JSON
python scraper.py

# Save as CSV instead
python scraper.py --format csv

# Scrape 3 pages
python scraper.py --pages 3

# Custom output filename
python scraper.py --output my_stories

# Quiet mode — save without printing to terminal
python scraper.py --quiet
```

## Example Output

```
Scraping Hacker News (1 page)...
  Fetching https://news.ycombinator.com...
  Page 1: found 30 stories

Found 30 stories total.

  #1. Show HN: My cool project
      512 pts | username | 128 comments
      https://example.com

  #2. Why Python is Great for Beginners
      203 pts | anotheruser | 45 comments
      https://example.com
```

## Project Structure

```
hn-scraper/
├── scraper.py       # Main scraper script
├── README.md        # This file
└── .gitignore       # Ignores venv and output files
```

## What I Learned

This project covers these Python fundamentals:

- **HTTP requests** — fetching web pages with `requests`
- **HTML parsing** — extracting data with `BeautifulSoup` CSS selectors
- **CLI arguments** — building a flexible interface with `argparse`
- **File I/O** — writing structured data to JSON and CSV
- **Type hints & NamedTuples** — clean, typed data models
- **Error handling** — graceful failures for network issues
- **Docstrings & code structure** — writing readable, maintainable code

## Tech Stack

- Python 3.11+
- [requests](https://docs.python-requests.com/) — HTTP client
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) — HTML parser

## License

MIT
