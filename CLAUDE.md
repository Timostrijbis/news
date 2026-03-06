# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Dutch news aggregator dashboard that fetches RSS feeds from NOS, NRC, NU.nl, and RTL Nieuws, displaying them in a 4-column dashboard layout with multiple topic pages and a video broadcasts page. Runs locally with Flask.

## Commands

```bash
pip install -r requirements.txt   # Install dependencies
python app.py                     # Start dev server at http://localhost:5000
```

## Architecture

- **app.py** — Single-file Flask app. Contains source configs (`SOURCES`), topic-specific RSS feeds (`TOPIC_FEEDS`), keyword filters (`TOPIC_KEYWORDS`), YouTube channel IDs (`YOUTUBE_CHANNELS`), and all routes.
- **templates/index.html** — Dashboard template for Home and topic pages (Midden-Oosten, Sport, Politiek). 4-column CSS Grid with sticky header, nav bar, and logo bar.
- **templates/broadcasts.html** — Uitzendingen page showing embedded YouTube videos from each news source in the same 4-column layout.
- **templates/article.html** — Article reader page. Uses `newspaper4k` to extract and display full article content locally instead of redirecting to the source.
- **static/style.css** — All styling. Sticky header (title + nav + logos), responsive grid, article page layout, video embeds.
- **static/logos/** — Source logo images referenced in `SOURCES` config.

## Routes

- `/` — Home: all news from general RSS feeds
- `/midden-oosten` — Middle East news (dedicated + keyword-filtered feeds)
- `/sport` — Sports news (dedicated sport feeds from NOS/NU.nl + keyword filtering)
- `/politiek` — Dutch politics (dedicated politiek/binnenland feeds + keyword filtering)
- `/uitzendingen` — Video broadcasts from YouTube channels of each source
- `/article?url=<url>` — Article reader: fetches and displays article content locally

## Adding a News Source

1. Add entry to `SOURCES` list in `app.py` with `name`, `color`, and `logo`
2. Add RSS feed URLs to `HOME_FEEDS` and each topic in `TOPIC_FEEDS`
3. Add YouTube channel ID to `YOUTUBE_CHANNELS`
4. Place logo file in `static/logos/`

## Key Details

- No database — articles fetched live from RSS feeds, cached in-memory for 5 minutes (`CACHE_TTL`)
- Topic pages use a two-layer approach: dedicated category RSS feeds + keyword filtering on general feeds
- Articles are deduped by link URL across multiple feeds per source
- Each feed pulls up to 30 articles (`MAX_ARTICLES`)
- Images extracted from `media_content` or `enclosures` in RSS entries
- Article page uses `newspaper4k` to extract full text, images, and metadata
- Broadcasts page embeds YouTube videos via iframe using YouTube RSS feeds
- Dashboard is responsive: 4 columns → 2 columns (≤1100px) → 1 column (≤600px)
- Header (title, nav, logos) is sticky — stays visible on scroll
- Title links back to homepage on all non-home pages
