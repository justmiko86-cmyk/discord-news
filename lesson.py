import json, os, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
TZ = ZoneInfo("Africa/Nairobi")

TOPICS = [
    "What is a pip in forex?", "What is leverage and why is it risky?", "What is a stop loss?",
    "What is a take profit order?", "What is the risk to reward ratio?", "How to read a candlestick",
    "Support and resistance explained", "What is a trend and how to spot it?",
    "What is a spread?", "Market, limit and stop orders", "What is a lot size?",
    "What is margin and a margin call?", "How the forex sessions work (Tokyo, London, New York)",
    "What is a bull market and a bear market?", "What is a stablecoin?", "What is a crypto wallet?",
    "Hot wallets vs cold wallets", "What is Bitcoin halving?", "What is market cap?",
    "What is liquidity?", "What is volatility?", "What is a moving average?", "What is RSI?",
    "What is MACD?", "What are Fibonacci retracements?", "What is a double top and double bottom?",
    "What is a head and shoulders pattern?", "What is a breakout and a fake breakout?",
    "How to build a trading journal", "Trading psychology: fear and greed",
    "Why you should never risk more than 1-2% per trade", "What is revenge trading?",
    "What is FOMO and how to beat it?", "How interest rates move currencies",
    "What is inflation and why traders care?", "What is NFP (Non-Farm Payrolls)?",
    "What is CPI?", "What does the FOMC do?", "What is DeFi?", "What are gas fees?",
    "How to spot crypto scams and rug pulls", "What is a demo account and why use it?",
    "What is a trading plan?", "Scalping vs day trading vs swing trading",
    "What is slippage?", "What is a pullback or retracement?", "Correlation between currency pairs",
    "What is DCA (dollar cost averaging)?", "What is Bitcoin dominance?", "Altcoins explained",
]

def get(url, data=None, headers=None):
    h = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
    h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=60).read()

def write_lesson(topic):
    prompt = (f"Write a short daily trading lesson for a Discord community of forex and crypto beginners.\n"
              f"Topic: {topic}\n"
              "Rules: simple words, friendly tone, under 900 characters. Use Discord markdown (bold words, short lines). "
              "Include one simple real-life example and end with a line starting with '💡 Key takeaway:'. "
              "Teach only. NEVER give buy/sell signals, price predictions or financial advice. "
              "Do not add a title. Do not add a risk disclaimer (it is added separately).")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    data = json.loads(get(url, json.dumps(body).encode(), {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}))
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()[:3500]

def pick_topic(today):
    return TOPICS[today.toordinal() % len(TOPICS)]

def build(topic, text):
    return {"embeds": [{"title": f"📚 Daily Lesson: {topic}", "description": text, "color": 0x9B59B6,
                        "footer": {"text": "Education only • Trading is risky • Not financial advice"}}]}

if __name__ == "__main__":
    topic = pick_topic(datetime.now(TZ).date())
    text = write_lesson(topic)
    get(os.environ["LESSON_WEBHOOK"], json.dumps(build(topic, text)).encode())
    print("Lesson posted:", topic)
