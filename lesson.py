import json, os, time, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

MODELS = ["gemini-flash-latest", "gemini-flash-lite-latest"]
TZ = ZoneInfo("Africa/Nairobi")

TOPICS = [
    "What is a pip in forex?",
    "What is leverage and why is it risky?",
    "What is a stop loss?",
    "What is a take profit order?",
    "What is the risk to reward ratio?",
    "How to read a candlestick",
    "Support and resistance explained",
    "What is a trend and how to spot it?",
    "What is a spread?",
    "Market, limit and stop orders",
    "What is a lot size?",
    "What is margin and a margin call?",
    "How the forex sessions work (Tokyo, London, New York)",
    "What is a bull market and a bear market?",
    "What is a stablecoin?",
    "What is a crypto wallet?",
    "Hot wallets vs cold wallets",
    "What is Bitcoin halving?",
    "What is market cap?",
    "What is liquidity?",
    "What is volatility?",
    "What is a moving average?",
    "What is RSI?",
    "What is MACD?",
    "What are Fibonacci retracements?",
    "What is a double top and double bottom?",
    "What is a head and shoulders pattern?",
    "What is a breakout and a fake breakout?",
    "How to build a trading journal",
    "Trading psychology: fear and greed",
    "Why you should never risk more than 1-2% per trade",
    "What is revenge trading?",
    "What is FOMO and how to beat it?",
    "How interest rates move currencies",
    "What is inflation and why traders care?",
    "What is NFP (Non-Farm Payrolls)?",
    "What is CPI?",
    "What does the FOMC do?",
    "What is DeFi?",
    "What are gas fees?",
    "How to spot crypto scams and rug pulls",
    "What is a demo account and why use it?",
    "What is a trading plan?",
    "Scalping vs day trading vs swing trading",
    "What is slippage?",
    "What is a pullback or retracement?",
    "Correlation between currency pairs",
    "What is DCA (dollar cost averaging)?",
    "What is Bitcoin dominance?",
    "Altcoins explained",
    "Why about 7 in 10 retail traders lose money (regulator data)",
    "Why being right 60% of the time can still lose you money",
    "45% win rate with 2:1 beats 65% win rate with 1:2: the math",
    "Cut your losses early, let your winners run",
    "Loss aversion: why losses hurt more than gains feel good",
    "The number one mistake: trading without a stop loss",
    "Leverage example: how a small move can wipe an account",
    "Why regulators cap leverage for beginners",
    "The 1% rule: how to size every trade",
    "Why costs matter: spreads, fees and overtrading",
    "Why you should practice on a demo account first",
    "How to review your trading journal each week",
    "Investment scams: the biggest money-loser in crypto",
    "Fake trading platforms that show fake profits",
    "Why 'guaranteed returns' is always a red flag",
    "Scammers who start on social media: how to spot them",
    "Never mix online friendships or romance with investing",
    "How to check if a broker is regulated",
    "Signal sellers and 'get rich' courses: the red flags",
    "AI deepfakes in investment scams: how to stay safe",
    "Never send crypto to someone who promises profits",
    "What to do if you've been scammed: report it fast",
    "Why most day traders lose and what to do instead",
    "How to build a slow, boring, repeatable trading routine",
    "What is a candlestick wick and body?",
    "What is a doji candle?",
    "What is an engulfing pattern?",
    "What is a hammer and shooting star?",
    "What are triangle patterns?",
    "What is a flag and pennant?",
    "What is a cup and handle?",
    "What is a trendline and how to draw it?",
    "What is a channel?",
    "What is the Bollinger Bands indicator?",
    "What is the stochastic oscillator?",
    "What is ATR (Average True Range)?",
    "What is volume and why it matters?",
    "What is VWAP?",
    "What is the Ichimoku cloud?",
    "What is a pivot point?",
    "What is a golden cross and death cross?",
    "What is divergence in RSI?",
    "What is a higher timeframe bias?",
    "What is multi-timeframe analysis?",
    "What is price action trading?",
    "What is supply and demand trading?",
    "What is market structure?",
    "What is a swing high and swing low?",
    "What is a liquidity sweep?",
    "What is an order block?",
    "What is a fair value gap?",
    "What is a range-bound market?",
    "What is consolidation?",
    "What is a gap in the market?",
    "What is position sizing?",
    "How to calculate your lot size",
    "What is drawdown?",
    "What is a win rate?",
    "What is expectancy in trading?",
    "What is a risk of ruin?",
    "What is hedging?",
    "What is diversification?",
    "What is a trailing stop?",
    "What is break-even and moving your stop?",
    "What is overtrading?",
    "How to avoid emotional trading",
    "What is a trading checklist?",
    "What is backtesting?",
    "What is forward testing?",
    "How to review your trades weekly",
    "What is trading burnout?",
    "Why patience pays in trading",
    "What is discipline in trading?",
    "What is a prop firm?",
    "What is a broker and how to choose one?",
    "ECN vs market maker brokers",
    "What is a swap or rollover fee?",
    "What is a major, minor and exotic pair?",
    "What is the US Dollar Index (DXY)?",
    "What is a safe haven asset?",
    "Why gold moves with the dollar",
    "What is oil and its link to currencies?",
    "What is a central bank?",
    "What is quantitative easing?",
    "What is GDP and why traders watch it?",
    "What is unemployment data?",
    "What is retail sales data?",
    "What is PMI?",
    "What is PPI?",
    "What is a rate hike vs a rate cut?",
    "What is hawkish vs dovish?",
    "What is a trade war and how does it affect markets?",
    "What is risk-on vs risk-off?",
    "What is the carry trade?",
    "What is a currency peg?",
    "What is a blockchain?",
    "What is a smart contract?",
    "What is Ethereum?",
    "What is proof of work vs proof of stake?",
    "What is mining?",
    "What is staking?",
    "What is a layer 2?",
    "What is an NFT?",
    "What is a DEX vs a CEX?",
    "What is a seed phrase and why never share it?",
    "What is two-factor authentication?",
    "What is a crypto airdrop?",
    "What is tokenomics?",
    "What is a token burn?",
    "What is a memecoin and its risks?",
    "What is a pump and dump?",
    "What is a crypto whale?",
    "What is an ETF?",
    "What is spot vs futures trading?",
    "What is a perpetual contract?",
    "What is a funding rate?",
    "What is liquidation in crypto futures?",
    "What is open interest?",
    "What is the crypto fear and greed idea?",
    "What is a bear trap and bull trap?",
    "What is KYC?",
    "How to stay safe from phishing",
    "How to start with a small account",
]

def get(url, data=None, headers=None, timeout=30):
    h = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
    h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout).read()

def write_lesson(topic):
    prompt = (f"Write a short daily trading lesson for a Discord community of forex and crypto beginners.\n"
              f"Topic: {topic}\n"
              "Rules: simple words, friendly tone, under 900 characters. Use Discord markdown (bold words, short lines). "
              "Include one simple real-life example and end with a line starting with '💡 Key takeaway:'. "
              "Teach only. NEVER give buy/sell signals, price predictions or financial advice. "
              "Do not add a title. Do not add a risk disclaimer (it is added separately).")
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    for attempt in range(2):
        for model in MODELS:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                data = json.loads(get(url, body, {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}))
                text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                if text:
                    print("written by", model)
                    return text[:3500]
            except Exception as ex:
                print(model, "failed:", repr(ex)[:150])
        time.sleep(15)
    raise SystemExit("All AI models busy")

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
