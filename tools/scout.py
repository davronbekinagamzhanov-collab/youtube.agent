"""Бесплатный Разведчик (замена vidIQ): YouTube Data API v3.
Ищет залетевшие Shorts по ключевым запросам за последние N дней,
считает «залёт» = просмотры / подписчики канала, пишет отчёт scout/YYYY-MM-DD.md.
Квота: ~100 ед. за поиск. 12 запросов ≈ 1 300 ед. из 10 000 бесплатных в день.
Запуск: YT_API_KEY=... python tools/scout.py
"""
import json, os, re, urllib.error, sys, urllib.parse, urllib.request, datetime as dt

KEY = (os.environ.get("YT_API_KEY") or "").strip()
if not KEY:
    sys.exit("Нет YT_API_KEY (добавь в GitHub Secrets)")
DAYS = int(os.environ.get("SCOUT_DAYS", "30"))
QUERIES = [
    "what if", "what if shorts", "what would happen if", "what if you",
    "what if earth", "what if the sun", "what if humans", "how would survive",
    "science facts shorts", "what if for 5 seconds", "physics what if", "space what if",
]
API = "https://www.googleapis.com/youtube/v3/"


def get(path, **p):
    p["key"] = KEY
    with urllib.request.urlopen(API + path + "?" + urllib.parse.urlencode(p), timeout=30) as r:
        return json.load(r)


since = (dt.datetime.utcnow() - dt.timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
ids = {}
for q in QUERIES:
    try:
        r = get("search", part="snippet", q=q, type="video", videoDuration="short",
                order="viewCount", publishedAfter=since, relevanceLanguage="en",
                regionCode="US", maxResults=50)
    except urllib.error.HTTPError as e:
        print("search fail", q, e.code, e.read().decode()[:300]); continue
    for it in r.get("items", []):
        ids[it["id"]["videoId"]] = q

vids = []
idl = list(ids)
for i in range(0, len(idl), 50):
    r = get("videos", part="snippet,statistics,contentDetails", id=",".join(idl[i:i + 50]))
    vids += r.get("items", [])

chs = {}
cl = list({v["snippet"]["channelId"] for v in vids})
for i in range(0, len(cl), 50):
    r = get("channels", part="statistics", id=",".join(cl[i:i + 50]))
    for c in r.get("items", []):
        chs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)

rows = []
for v in vids:
    s = v["statistics"]; views = int(s.get("viewCount", 0)); subs = chs.get(v["snippet"]["channelId"], 0)
    likes = int(s.get("likeCount", 0) or 0); com = int(s.get("commentCount", 0) or 0)
    t = v["snippet"]["title"]; tl = t.lower()
    if views < 100_000:
        continue
    # только наш формат: вопрос/наука, английский, без рекламы и клипов
    if not re.search(r"what if|what happens|what would|happen if|could you|would you|survive|why |how (do|does|would|long|much|many)|science|explained|if you", tl):
        continue
    if re.search(r"comment|official|music video|lyrics|#fyp|giveaway|link in bio", tl):
        continue
    ascii_share = sum(c.isascii() for c in t) / max(len(t), 1)
    if ascii_share < 0.9 or re.search(r"hindi|india|kyun|hai\b", tl):
        continue
    rows.append({
        "title": v["snippet"]["title"], "id": v["id"], "channel": v["snippet"]["channelTitle"],
        "views": views, "subs": subs, "ratio": round(views / max(subs, 1000), 1),
        "eng": round((likes + com) / max(views, 1) * 100, 2),
        "date": v["snippet"]["publishedAt"][:10], "q": ids[v["id"]],
    })
rows.sort(key=lambda r: r["ratio"], reverse=True)
top = rows[:40]

today = dt.date.today().isoformat()
os.makedirs("scout", exist_ok=True)
with open(f"scout/{today}.md", "w") as f:
    f.write(f"# Разведка {today} (последние {DAYS} дней, Shorts, США)\n\n")
    f.write("Залёт = просмотры ÷ подписчики. Чем выше, тем сильнее тема сама по себе.\n\n")
    f.write("| # | Залёт | Просмотры | Подписчики | Вовлеч.% | Дата | Название |\n|---|---|---|---|---|---|---|\n")
    for n, r in enumerate(top, 1):
        t = r["title"].replace("|", "/")[:90]
        f.write(f"| {n} | {r['ratio']}x | {r['views']:,} | {r['subs']:,} | {r['eng']} | {r['date']} | [{t}](https://youtube.com/shorts/{r['id']}) |\n")
json.dump(top, open(f"scout/{today}.json", "w"), ensure_ascii=False, indent=1)
print(f"Разведка: {len(vids)} видео проверено, {len(top)} в отчёте -> scout/{today}.md")
