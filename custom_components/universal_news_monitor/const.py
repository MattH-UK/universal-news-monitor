"""Constants for Universal News Monitor."""
DOMAIN = "universal_news_monitor"
PLATFORMS = ["sensor"]

DEFAULT_SCAN_INTERVAL = 15
MIN_SCAN_INTERVAL = 5
MAX_SCAN_INTERVAL = 60
CONF_SCAN_INTERVAL = "scan_interval"
CONF_FEEDS = "feeds"

DEFAULT_FEEDS = [
    {
        "id": "bbc_uk",
        "name": "BBC UK",
        "url": "https://feeds.bbci.co.uk/news/uk/rss.xml",
    },
    {
        "id": "bbc_stoke_staffordshire",
        "name": "BBC Stoke & Staffordshire",
        "url": "https://feeds.bbci.co.uk/news/england/stoke_and_staffordshire/rss.xml",
    },
]

MAX_ARTICLES = 30
REQUEST_TIMEOUT = 20
