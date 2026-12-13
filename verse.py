import json, os, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Africa/Nairobi")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")

REFS = [
    "Psalm 23:1-4", "Philippians 4:13", "Proverbs 3:5-6", "Jeremiah 29:11", "Isaiah 41:10",
    "Joshua 1:9", "Romans 8:28", "Matthew 6:33", "Psalm 46:1", "Proverbs 16:3", "Isaiah 40:31",
    "Psalm 37:4-5", "2 Timothy 1:7", "Romans 12:2", "Galatians 6:9", "Psalm 121:1-2",
    "Matthew 11:28", "John 14:27", "Psalm 27:1", "Proverbs 22:29", "Colossians 3:23",
    "James 1:5", "1 Corinthians 16:13", "Hebrews 11:1", "Psalm 118:24", "Proverbs 10:4",
    "Ecclesiastes 3:1", "Philippians 4:6-7", "Isaiah 26:3", "Psalm 91:1-2", "Romans 15:13",
    "Lamentations 3:22-23", "Psalm 34:8", "Proverbs 11:25", "Luke 6:38", "Micah 6:8",
    "Psalm 56:3", "Deuteronomy 31:6", "Proverbs 18:10", "1 Peter 5:7", "Psalm 119:105",
    "Proverbs 4:23", "2 Corinthians 5:7", "Nahum 1:7", "Psalm 30:5", "Proverbs 19:21",
]

def get(url, data=None, headers=None):
    h = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
    h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=30).read()

def fetch_verse(ref):
    d = json.loads(get("https://bible-api.com/" + urllib.parse.quote(ref) + "?translation=kjv"))
    return d["reference"], d["text"].strip()

def reflection(ref, text):
    try:
        prompt = (f"Verse: {ref} - {text}\nWrite ONE short, warm sentence (max 25 words) applying this verse "
                  "to a trader's daily life: patience, discipline, trusting the process. No quotes, no emoji.")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
        d = json.loads(get(url, body, {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}))
        return d["candidates"][0]["content"]["parts"][0]["text"].strip()[:300]
    except Exception as ex:
        print("reflection skipped:", ex)
        return ""

def build(ref, text, note):
    desc = f"*{text}*"
    if note:
        desc += f"\n\n💭 {note}"
    return {"embeds": [{"title": f"📖 Verse of the Day: {ref}", "description": desc[:3500],
                        "color": 0xF1C40F, "footer": {"text": "King James Version • Have a blessed day 🙏"}}]}

if __name__ == "__main__":
    ref = REFS[datetime.now(TZ).date().toordinal() % len(REFS)]
    ref, text = fetch_verse(ref)
    payload = build(ref, text, reflection(ref, text))
    get(os.environ["BIBLE_WEBHOOK"], json.dumps(payload).encode())
    print("Verse posted:", ref)
