import json, os, re, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

FEEDS = {
    "Cointelegraph": ("🪙", "https://cointelegraph.com/rss"),
    "Decrypt": ("🪙", "https://decrypt.co/feed"),
    "ForexLive": ("💱", "https://www.forexlive.com/feed/news"),
    "CNBC Markets": ("📈", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"),
    "MarketWatch": ("🌍", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
}
WINDOW_MIN = 32
MAX_PER_FEED = 3

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=30).read()

MEDIA = "{http://search.yahoo.com/mrss/}"
IMG = re.compile(r'<img[^>]+src=["\']([^"\']+)', re.I)

def find_image(it):
    for tag in ("content", "thumbnail"):
        for m in it.iter(MEDIA + tag):
            u = m.get("url", "")
            if u.startswith("http") and (m.get("medium", "image") == "image" or tag == "thumbnail"):
                return u
    enc = it.find("enclosure")
    if enc is not None and (enc.get("type", "").startswith("image") or
                            re.search(r"\.(jpe?g|png|webp)", enc.get("url", ""), re.I)):
        return enc.get("url")
    html = (it.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or
            it.findtext("description") or "")
    m = IMG.search(html)
    return m.group(1) if m and m.group(1).startswith("http") else None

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
            out.append((t, name, it.findtext("title", "").strip(),
                        it.findtext("link", "").strip(), find_image(it)))
    return sorted(out)[-MAX_PER_FEED:]

def main():
    window = 180 if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch" else WINDOW_MIN
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=window)
    items = []
    for name, (icon, url) in FEEDS.items():
        try:
            items += fresh_items(name, get(url), cutoff)
        except Exception as ex:
            print(name, "error:", ex)
    items.sort()
    for t, name, title, link, img in items:
        icon = FEEDS[name][0]
        embed = {"title": f"{icon} {title}"[:250], "url": link, "color": 0xF7931A,
                 "footer": {"text": f"{name} • Market News"}}
        if img:
            embed["image"] = {"url": img}
        get(os.environ["NEWS_WEBHOOK"], json.dumps({"embeds": [embed]}).encode())
    print("Posted", len(items), "stories")

if __name__ == "__main__":
    main()
