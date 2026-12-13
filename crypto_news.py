import json, os, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

FEEDS = {
    "CoinDesk": ("🪙", "https://www.coindesk.com/arc/outboundfeeds/rss/"),
    "Cointelegraph": ("🪙", "https://cointelegraph.com/rss"),
    "FXStreet": ("💱", "https://www.fxstreet.com/rss/news"),
    "CNBC Markets": ("📈", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"),
    "MarketWatch": ("🌍", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
}
WINDOW_MIN = 32
MAX_PER_FEED = 3

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=30).read()

def fresh_items(name, xml_bytes, cutoff):
    out = []
    for it in ET.fromstring(xml_bytes).iter("item"):
        try:
            t = parsedate_to_datetime(it.findtext("pubDate"))
            if t.tzinfo is None:
                t = t.replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if t >= cutoff:
            out.append((t, name, it.findtext("title", "").strip(), it.findtext("link", "").strip()))
    return sorted(out)[-MAX_PER_FEED:]

def main():
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=WINDOW_MIN)
    items = []
    for name, (icon, url) in FEEDS.items():
        try:
            items += fresh_items(name, get(url), cutoff)
        except Exception as ex:
            print(name, "error:", ex)
    items.sort()
    for t, name, title, link in items:
        icon = FEEDS[name][0]
        embed = {"title": f"{icon} {title}"[:250], "url": link, "color": 0xF7931A,
                 "footer": {"text": f"{name} • Market News"}}
        get(os.environ["NEWS_WEBHOOK"], json.dumps({"embeds": [embed]}).encode())
    print("Posted", len(items), "stories")

if __name__ == "__main__":
    main()
