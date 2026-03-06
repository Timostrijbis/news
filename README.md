# Dutch News Dashboard

A local news aggregator that pulls RSS feeds from four major Dutch news sources and displays them in a clean 4-column dashboard.

![Flask](https://img.shields.io/badge/Flask-3.x-blue) ![Python](https://img.shields.io/badge/Python-3.10+-yellow)

## Sources

- **NOS** — Public broadcaster
- **NRC** — National newspaper
- **NU.nl** — Online news platform
- **De Volkskrant** — National newspaper

## Pages

| Page | Description |
|------|-------------|
| Home | All articles from all feeds |
| Oorlog Iran | Iran & Middle East news |
| Sport | Dutch and international sports |
| Politiek | Dutch and EU politics |
| Uitzendingen | YouTube video broadcasts |

Topic pages pull from all feeds and filter articles using keyword matching.

Clicking an article opens a built-in reader (powered by `newspaper4k`) instead of redirecting to the source.

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open [http://localhost:5000](http://localhost:5000).

## Adding a Source

1. Add an entry to `SOURCES` in `app.py` (name, color, logo path)
2. Add RSS feed URLs to `ALL_FEEDS`
3. Add a YouTube channel ID to `YOUTUBE_CHANNELS`
4. Place a logo image in `static/logos/`
