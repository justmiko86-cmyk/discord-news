import json, os, urllib.request

COINS = {"BTC-USD": ("₿ Bitcoin", 1.5), "ETH-USD": ("Ξ Ethereum", 2.0)}
TEST = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=30).read()

def moves(candles):
    p_now, p_15, p_30 = candles[0][4], candles[3][4], candles[6][4]
    return p_now, (p_now - p_15) / p_15 * 100, (p_15 - p_30) / p_30 * 100

def check(name, limit, candles):
    price, now_pct, before_pct = moves(candles)
    big = abs(now_pct) >= limit and abs(before_pct) < limit
    return price, now_pct, big

def embed(name, price, pct, test=False):
    up = pct >= 0
    title = f"{'🚀' if up else '🔻'} {name} {'pumping' if up else 'dumping'}: {pct:+.2f}% in 15 min"
    if test:
        title = f"🧪 Test: {name} moved {pct:+.2f}% in 15 min"
    return {"title": title, "description": f"Price now: **${price:,.2f}**\nExpect volatility. Manage your risk.",
            "color": 0x2ECC71 if up else 0xE74C3C, "footer": {"text": "Price alert • Not financial advice"}}

def main():
    embeds = []
    for pid, (name, limit) in COINS.items():
        try:
            candles = json.loads(get(f"https://api.exchange.coinbase.com/products/{pid}/candles?granularity=300"))
            price, pct, big = check(name, limit, candles)
            print(name, f"{pct:+.2f}%", "ALERT" if big else "quiet")
            if big or TEST:
                embeds.append(embed(name, price, pct, test=TEST and not big))
        except Exception as ex:
            print(name, "error:", ex)
    if embeds:
        get(os.environ["NEWS_WEBHOOK"], json.dumps({"embeds": embeds}).encode())
    print("Alerts posted:", len(embeds))

if __name__ == "__main__":
    main()
