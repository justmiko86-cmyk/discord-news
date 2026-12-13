import json, os, time, urllib.request

URL = ("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd"
       "&order=market_cap_desc&per_page=100&page=1&price_change_percentage=24h")

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept": "application/json", "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=30).read()

def fetch_coins():
    for attempt in range(4):
        try:
            return json.loads(get(URL))
        except Exception as ex:
            print("attempt", attempt + 1, "failed:", ex)
            time.sleep(20)
    raise SystemExit("CoinGecko unavailable")

def price(p):
    return f"${p:,.2f}" if p >= 1 else f"${p:.4f}" if p >= 0.01 else f"${p:.6f}"

def line(i, c):
    return f"`{i}.` **{c['symbol'].upper()}** · {price(c['current_price'])} · {c['price_change_percentage_24h']:+.2f}%"

def build(coins):
    coins = [c for c in coins if c.get("price_change_percentage_24h") is not None]
    coins.sort(key=lambda c: c["price_change_percentage_24h"], reverse=True)
    up, down = coins[:5], coins[::-1][:5]
    return {"embeds": [{
        "title": "🔥 Daily Top Movers (Top 100 Crypto, 24h)",
        "color": 0xE67E22,
        "fields": [
            {"name": "🟢 Top 5 Gainers", "value": "\n".join(line(i + 1, c) for i, c in enumerate(up))},
            {"name": "🔴 Top 5 Losers", "value": "\n".join(line(i + 1, c) for i, c in enumerate(down))},
        ],
        "footer": {"text": "Data: CoinGecko • Not financial advice"}}]}

if __name__ == "__main__":
    payload = build(fetch_coins())
    get(os.environ["NEWS_WEBHOOK"], json.dumps(payload).encode())
    print("Top movers posted")
