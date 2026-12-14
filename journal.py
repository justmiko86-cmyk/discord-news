import json, os, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Africa/Nairobi")

DAILY = [
    "Post the trade where you most needed a stop loss this week. What would you change?",
    "Name the exact moment today when you felt the urge to break your rules. What did you do?",
    "Describe your best decision today in one sentence. Why was it good?",
    "What was the last trade you took out of FOMO? What did it cost you?",
    "Write the one rule you broke most this month. How will you stop breaking it?",
    "Share a chart you wish you had skipped. What warning sign did you ignore?",
    "How much did you risk on your last trade, as a % of your account? Was it your plan?",
    "Which emotion was strongest during your last loss? What did you do right after it?",
    "Post one trade you took with a clear plan. What made the plan clear?",
    "What is the one thing you would tell yourself from six months ago?",
    "Which pair or coin do you keep losing on? Why do you keep trading it?",
    "Did you trade within 5 minutes of big news this week? What happened?",
    "Write your risk-to-reward on your last 3 trades. Is it above 1:1?",
    "What was your longest wait for a setup this week? Was it worth it?",
    "Share the moment you moved or removed a stop loss. What made you do it?",
    "What would a calm trader do differently with your last losing trade?",
    "Name one thing you did today that your future self will thank you for.",
    "Which trade this month taught you the most? What exactly did it teach you?",
    "How many trades did you take today? Were they all from your plan?",
    "Post your biggest win this month and the exact reason it worked.",
    "What time of day do you trade worst? What will you do about it?",
    "Which mistake keeps repeating in your journal? Write it plainly.",
    "What did you do after your last win? Did it change how you traded?",
    "Share one risk you took today you would not repeat.",
    "What is the one setup you trust most? Post how you spot it.",
    "How did you feel before your last trade? Calm, rushed, bored, scared?",
    "What would you cut from your trading routine to focus better?",
    "Describe the last time you walked away from the screen on purpose. Did it help?",
    "What is your plan for the next time you take a big loss?",
    "Which of your habits helped your trading this week? Name it and keep it.",
    "Post a trade where patience paid off. How long did you wait?",
    "What is one number you will track next week to measure discipline?",
    "Describe how you decide your position size. Is it written down?",
    "What have you stopped doing that made your trading better?",
    "What is the first thing you do when a trade goes against you?",
    "Share one thing you learned from someone else's trade in this server.",
    "What would make you take a break from trading this week?",
    "What is your biggest fear when you click buy or sell?",
    "Write down the plan for your next trade before you take it. Post it here.",
    "What is one small win from this week that nobody knows about?",
]

FRIDAY = [
    "🗓️ Weekly review: What is your biggest lesson this week, and what will you change on Monday?",
    "🗓️ Weekly review: Which trade this week would you replay, and what would you do differently?",
    "🗓️ Weekly review: Did you follow your plan this week? Rate yourself 1 to 10 and say why.",
    "🗓️ Weekly review: What was your best habit this week and your worst? Name both.",
    "🗓️ Weekly review: How did your risk per trade compare to your plan this week?",
    "🗓️ Weekly review: What mistake cost you most this week, and how will you stop repeating it?",
    "🗓️ Weekly review: Share one win and one loss from this week. What do they have in common?",
    "🗓️ Weekly review: Which emotion drove your worst decision this week?",
    "🗓️ Weekly review: What is your one goal for next week? Make it about process, not profit.",
    "🗓️ Weekly review: Did you review your journal this week? What pattern did you spot?",
    "🗓️ Weekly review: What will you do next week when you hit a losing streak?",
    "🗓️ Weekly review: What are you proud of this week, even if you lost money?",
]

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "Mozilla/5.0",
                                                          "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=30).read()

def pick(today):
    if today.weekday() == 4:
        return "📓 Friday Weekly Review", FRIDAY[(today.toordinal() // 7) % len(FRIDAY)]
    return "📓 Trade Journal Time", DAILY[today.toordinal() % len(DAILY)]

def build(title, prompt):
    return {"embeds": [{"title": title,
                        "description": f"**{prompt}**\n\nReply below and keep your journal going. 💪",
                        "color": 0x1ABC9C,
                        "footer": {"text": "Journaling builds discipline • Not financial advice"}}]}

if __name__ == "__main__":
    title, prompt = pick(datetime.now(TZ).date())
    get(os.environ["JOURNAL_WEBHOOK"], json.dumps(build(title, prompt)).encode())
    print("Journal prompt posted:", title)
