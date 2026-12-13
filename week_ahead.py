import json, os, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Africa/Nairobi")
FEEDS = ["https://nfs.faireconomy.media/ff_calendar_thisweek.json",
         "https://nfs.faireconomy.media/ff_calendar_nextweek.json"]

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=30).read()

def load():
    seen, out = set(), []
    for url in FEEDS:
        try:
            for e in json.loads(get(url)):
                key = (e["date"], e["title"], e["country"])
                if key not in seen:
                    seen.add(key)
                    e["_t"] = datetime.fromisoformat(e["date"]).astimezone(TZ)
                    out.append(e)
        except Exception as ex:
            print("feed error:", url, ex)
    return sorted(out, key=lambda e: e["_t"])

def build(events, now):
    end = now + timedelta(days=7)
    days = {}
    for e in events:
        if e.get("impact") == "High" and now <= e["_t"] < end:
            days.setdefault(e["_t"].date(), []).append(e)
    fields = []
    for d, evs in sorted(days.items()):
        lines = [f"🔴 **{e['_t'].strftime('%H:%M')}** · {e['country']} · {e['title']}" for e in evs]
        fields.append({"name": d.strftime("📆 %A, %d %b"), "value": "\n".join(lines)[:1000]})
    desc = ("The biggest 🔴 high impact events coming this week (Kenya time). "
            "Expect volatility around these times and plan your risk.")
    if not fields:
        desc = "No high impact news found for the coming week. Trade safe! ✅"
    return {"embeds": [{"title": "🗓️ Week Ahead: High Impact News", "description": desc,
                        "color": 0x3498DB, "fields": fields[:25],
                        "footer": {"text": "Times are EAT • Not financial advice"}}]}

if __name__ == "__main__":
    payload = build(load(), datetime.now(TZ))
    get(os.environ["DISCORD_WEBHOOK"], json.dumps(payload).encode())
    print("Week ahead posted:", len(payload["embeds"][0]["fields"]), "days")
