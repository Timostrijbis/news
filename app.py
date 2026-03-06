import time
from urllib.parse import unquote
from flask import Flask, render_template, request
import feedparser
from newspaper import Article

app = Flask(__name__)

# Base source definitions (used for home + as fallback for keyword filtering)
SOURCES = [
    {"name": "NOS", "color": "#f57f17", "logo": "logos/nos-new.png"},
    {"name": "NRC", "color": "#1a237e", "logo": "logos/nrc-new.png"},
    {"name": "NU.nl", "color": "#e53935", "logo": "logos/nunl-new.png"},
    {"name": "De Volkskrant", "color": "#1e88e5", "logo": "logos/volkskrant.png"},
]

# All RSS feeds per source (used for every page; topic pages filter by keywords)
ALL_FEEDS = {
    "NOS": [
        "https://feeds.nos.nl/nosnieuwsalgemeen",
        "https://feeds.nos.nl/nosnieuwsbinnenland",
        "https://feeds.nos.nl/nosnieuwsbuitenland",
        "https://feeds.nos.nl/nosnieuwspolitiek",
        "https://feeds.nos.nl/nosnieuwseconomie",
        "https://feeds.nos.nl/nosnieuwscultuurenmedia",
        "https://feeds.nos.nl/nosnieuwstech",
        "https://feeds.nos.nl/nosnieuwskoningshuis",
        "https://feeds.nos.nl/nosnieuwsopmerkelijk",
        "https://feeds.nos.nl/nossportalgemeen",
        "https://feeds.nos.nl/nosvoetbal",
        "https://feeds.nos.nl/nossportwielrennen",
        "https://feeds.nos.nl/nossportformule1",
        "https://feeds.nos.nl/nossporttennis",
        "https://feeds.nos.nl/nossportschaatsen",
    ],
    "NRC": [
        "https://www.nrc.nl/rss/",
        "https://www.nrc.nl/sectie/politiek/rss/",
        "https://www.nrc.nl/sectie/binnenland/rss/",
        "https://www.nrc.nl/sectie/buitenland/rss/",
        "https://www.nrc.nl/sectie/sport/rss/",
        "https://www.nrc.nl/sectie/economie/rss/",
        "https://www.nrc.nl/sectie/wetenschap/rss/",
        "https://www.nrc.nl/sectie/boeken/rss/",
        "https://www.nrc.nl/sectie/leven-en-gezondheid/rss/",
        "https://www.nrc.nl/sectie/klimaat/rss/",
        "https://www.nrc.nl/sectie/recht/rss/",
        "https://www.nrc.nl/sectie/carriere/rss/",
    ],
    "NU.nl": [
        "https://www.nu.nl/rss/algemeen",
        "https://www.nu.nl/rss/Sport",
        "https://www.nu.nl/rss/Politiek",
        "https://www.nu.nl/rss/Binnenland",
        "https://www.nu.nl/rss/Buitenland",
        "https://www.nu.nl/rss/economie",
        "https://www.nu.nl/rss/tech",
        "https://www.nu.nl/rss/ondernemen",
        "https://www.nu.nl/rss/gezondheid",
        "https://www.nu.nl/rss/opmerkelijk",
        "https://www.nu.nl/rss/wetenschap",
    ],
    "De Volkskrant": [
        "https://www.volkskrant.nl/voorpagina/rss.xml",
        "https://www.volkskrant.nl/nieuws-achtergrond/rss.xml",
        "https://www.volkskrant.nl/columns-opinie/rss.xml",
        "https://www.volkskrant.nl/economie/rss.xml",
        "https://www.volkskrant.nl/sport/rss.xml",
        "https://www.volkskrant.nl/cultuur-media/rss.xml",
        "https://www.volkskrant.nl/wetenschap/rss.xml",
        "https://www.volkskrant.nl/mensen/rss.xml",
    ],
}

# Keywords used to filter articles from general/non-topic-specific feeds
TOPIC_KEYWORDS = {
    "iran": [
        "iran", "iraans", "iraanse", "iraniër", "teheran", "tehran",
        "khamenei", "pezeshkian", "raisi",
        "irgc", "revolutionaire garde", "quds", "pasdaran",
        "perzische golf", "straat van hormuz",
        "isfahan", "tabriz", "shiraz", "qom", "bandar abbas",
    ],
    "sport": [
        "voetbal", "eredivisie", "champions league", "europa league",
        "conference league", "ajax", "feyenoord", "psv", "az", "fc utrecht",
        "fc twente", "vitesse", "heerenveen", "willem ii",
        "formule 1", "f1", "verstappen", "red bull racing",
        "olympisch", "olympische", "olympiade",
        "wielrennen", "wielrenner", "tour de france", "giro", "vuelta", "klassieker",
        "tennis", "wimbledon", "roland garros", "australian open", "us open",
        "schaatsen", "schaatser", "zwemmen", "zwemmer", "atletiek",
        "sport", "sportief", "wedstrijd", "competitie",
        "kampioen", "kampioenschap", "finale", "halve finale", "kwartfinale",
        "uefa", "fifa", "knvb", "noc", "wk", "ek",
        "elftal", "oranje", "bondscoach", "koeman",
        "goal", "goals", "doelpunt", "transfer", "transfermarkt",
        "hockey", "rugby", "basketbal", "handbal", "volleybal",
        "boksen", "judo", "darts", "snooker", "golf",
        "podcast", "studio sport", "nos sport",
    ],
    "politiek": [
        "politiek", "politieke", "tweede kamer", "eerste kamer", "kamerleden",
        "kabinet", "coalitie", "oppositie", "regeerakkoord", "formatie",
        "minister", "ministers", "staatssecretaris", "premier", "minister-president",
        "wilders", "timmermans", "yesilgöz", "omtzigt", "van der plas",
        "pvv", "vvd", "nsc", "bbb", "groenlinks", "pvda", "gl-pvda",
        "d66", "cda", "sp", "partij voor de dieren", "volt", "ja21", "denk", "forum",
        "verkiezing", "verkiezingen", "stemmen", "peiling",
        "debat", "kamerdebat", "vragenuur",
        "motie", "amendement", "wetsvoorstel", "wetgeving",
        "parlement", "parlementair", "den haag", "binnenhof", "prinsjesdag",
        "begroting", "rijksbegroting", "belastingplan",
        "europese unie", "eu", "brussel", "europees parlement",
        "gemeente", "gemeenteraad", "provinciale staten",
        "podcast", "nieuwsuur", "op1", "buitenhof",
    ],
}

PAGES = [
    {"slug": "", "label": "Home"},
    {"slug": "iran", "label": "Oorlog Iran"},
    {"slug": "sport", "label": "Sport"},
    {"slug": "politiek", "label": "Politiek"},
    {"slug": "uitzendingen", "label": "Uitzendingen"},
]

# YouTube channel IDs for video broadcasts
YOUTUBE_CHANNELS = {
    "NOS": "UCoakeH4bmdUYtptWdmoUrRQ",
    "De Volkskrant": "UCNBIlnY4_s5zeO78A3L9AWg",
    "NU.nl": "UCCw1aOc9x3sEjrUzT-qmMGw",
    "NRC": "UCNyU0CN2s1-0zwT381-EU0g",
}

# Simple in-memory cache: {url: (timestamp, articles)}
_cache = {}
CACHE_TTL = 300  # 5 minutes
MAX_ARTICLES = 30


def parse_feed(url):
    now = time.time()
    if url in _cache and now - _cache[url][0] < CACHE_TTL:
        return _cache[url][1]

    feed = feedparser.parse(url)
    articles = []
    for entry in feed.entries[:MAX_ARTICLES]:
        image = None
        if hasattr(entry, "media_content") and entry.media_content:
            image = entry.media_content[0].get("url")
        elif hasattr(entry, "enclosures") and entry.enclosures:
            enc = entry.enclosures[0]
            if enc.get("type", "").startswith("image"):
                image = enc.get("href")

        articles.append({
            "title": entry.get("title", ""),
            "summary": entry.get("summary", ""),
            "link": entry.get("link", ""),
            "published": entry.get("published", ""),
            "image": image,
        })

    _cache[url] = (now, articles)
    return articles


def filter_articles(articles, keywords):
    import re
    patterns = [re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE) for kw in keywords]
    filtered = []
    seen_links = set()
    for article in articles:
        if article["link"] in seen_links:
            continue
        text = article["title"] + " " + article["summary"]
        if any(p.search(text) for p in patterns):
            filtered.append(article)
            seen_links.add(article["link"])
    return filtered


def dedupe_articles(articles):
    seen = set()
    result = []
    for article in articles:
        if article["link"] not in seen:
            seen.add(article["link"])
            result.append(article)
    return result


def build_columns(topic=None):
    keywords = TOPIC_KEYWORDS[topic] if topic else None

    columns = []
    for source in SOURCES:
        name = source["name"]
        urls = ALL_FEEDS.get(name, [])
        all_articles = []
        for url in urls:
            all_articles.extend(parse_feed(url))
        all_articles = dedupe_articles(all_articles)
        if keywords:
            all_articles = filter_articles(all_articles, keywords)
        columns.append({
            "name": name,
            "color": source["color"],
            "logo": source["logo"],
            "articles": all_articles[:MAX_ARTICLES],
        })
    return columns


@app.route("/")
def index():
    return render_template("index.html", columns=build_columns(), pages=PAGES, active_page="")


@app.route("/uitzendingen")
def broadcasts():
    import re
    columns = []
    for source in SOURCES:
        name = source["name"]
        channel_id = YOUTUBE_CHANNELS.get(name)
        if not channel_id:
            continue
        yt_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        now = time.time()
        if yt_url in _cache and now - _cache[yt_url][0] < CACHE_TTL:
            videos = _cache[yt_url][1]
        else:
            feed = feedparser.parse(yt_url)
            videos = []
            for entry in feed.entries[:15]:
                video_id = entry.get("yt_videoid", "")
                if not video_id:
                    m = re.search(r"v=([^&]+)", entry.get("link", ""))
                    if m:
                        video_id = m.group(1)
                videos.append({
                    "title": entry.get("title", ""),
                    "video_id": video_id,
                    "published": entry.get("published", ""),
                    "thumbnail": f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg" if video_id else None,
                })
            _cache[yt_url] = (now, videos)
        columns.append({
            "name": name,
            "color": source["color"],
            "logo": source["logo"],
            "videos": videos,
        })
    return render_template("broadcasts.html", columns=columns, pages=PAGES, active_page="uitzendingen")


@app.route("/article")
def article_page():
    url = request.args.get("url", "")
    if not url:
        return "Geen artikel opgegeven", 400
    try:
        a = Article(url, language="nl")
        a.download()
        a.parse()
        return render_template(
            "article.html",
            title=a.title,
            image=a.top_image,
            text=a.text,
            authors=a.authors,
            published=a.publish_date,
            source_url=url,
            pages=PAGES,
        )
    except Exception:
        return render_template(
            "article.html",
            title="Artikel kon niet worden geladen",
            image=None,
            text="Het artikel kon niet worden opgehaald. Probeer het origineel te bekijken.",
            authors=[],
            published=None,
            source_url=url,
            pages=PAGES,
        )


@app.route("/<topic>")
def topic_page(topic):
    if topic not in TOPIC_KEYWORDS:
        return "Pagina niet gevonden", 404
    return render_template("index.html", columns=build_columns(topic), pages=PAGES, active_page=topic)


# Exclude dedicated routes from the catch-all
app.url_map.strict_slashes = False


if __name__ == "__main__":
    app.run(debug=True, port=5000)
