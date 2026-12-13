import json, os, sys, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

FEED = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
TZ = ZoneInfo("Africa/Nairobi")
SHOW = {"High", "Medium"}
ICON = {"High": "🔴", "Medium": "🟠", "Low": "🟡"}
PING = "@everyone"

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=30).read()

def send(payload):
    payload["allowed_mentions"] = {"parse": ["everyone"]}
    get(os.environ["DISCORD_WEBHOOK"], json.dumps(payload).encode())

def snapshot():
    out = []
    try:
        d = json.loads(get("https://api.coingecko.com/api/v3/simple/price"
            "?ids=bitcoin,ethereum&vs_currencies=usd&include_24hr_change=true"))
        for name, key in (("₿ Bitcoin", "bitcoin"), ("Ξ Ethereum", "ethereum")):
            p, c = d[key]["usd"], d[key]["usd_24h_change"]
            arrow = "🟢▲" if c >= 0 else "🔴▼"
            out.append(f"**{name}**: ${p:,.0f}  {arrow} {abs(c):.2f}%")
    except Exception as ex:
        print("price error:", ex)
    return "\n".join(out)

def load_events():
    out = []
    for e in json.loads(get(FEED)):
        e["_t"] = datetime.fromisoformat(e["date"]).astimezone(TZ)
        out.append(e)
    return sorted(out, key=lambda e: e["_t"])

def daily(events):
    today = datetime.now(TZ).date()
    rows = [e for e in events if e.get("impact") in SHOW and e["_t"].date() == today]
    title = f"📅 Market News: {today.strftime('%A, %d %B %Y')} (EAT)"
    if not rows:
        desc = "No high or medium impact news today. Trade safe! ✅"
    else:
        desc = "\n".join(
            f"{ICON[e['impact']]} **{e['_t'].strftime('%H:%M')}** · {e['country']} · {e['title']}\n"
            f"   Forecast: {e.get('forecast') or '-'} | Previous: {e.get('previous') or '-'}"
            for e in rows)[:4000]
    embed = {"title": title, "description": desc, "color": 0x2ECC71,
             "footer": {"text": "🔴 High impact  🟠 Medium impact"}}
    snap = snapshot()
    if snap:
        embed["fields"] = [{"name": "📊 Market Snapshot", "value": snap}]
    send({"embeds": [embed]})
    print("Daily posted:", len(rows), "events")

def alert(events):
    now = datetime.now(TZ)
    lo, hi = now + timedelta(minutes=10), now + timedelta(minutes=25)
    due = [e for e in events if e.get("impact") == "High" and lo <= e["_t"] < hi]
    for e in due:
        mins = round((e["_t"] - now).total_seconds() / 60)
        send({"content": PING, "embeds": [{
            "title": f"🚨 HIGH IMPACT NEWS in ~{mins} min",
            "description": f"**{e['country']} · {e['title']}**\n"
                           f"🕒 {e['_t'].strftime('%H:%M')} EAT\n"
                           f"Forecast: {e.get('forecast') or '-'} | Previous: {e.get('previous') or '-'}\n\n"
                           "⚠️ Expect high volatility. Manage your risk.",
            "color": 0xE74C3C}]})
    print("Alerts sent:", len(due))

events = load_events()
alert(events) if len(sys.argv) > 1 and sys.argv[1] == "alert" else daily(events)
