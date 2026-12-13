"""Разбор конкурентов в длинных видео нашей ниши (бесплатно, YouTube Data API + субтитры).
Ищет длинные (>4 мин) видео за 12 месяцев, считает залёт, длину, и берёт первые ~90 с
субтитров у топ-10 (хуки). Пишет scout/long-YYYY-MM-DD.md
"""
import json, os, re, statistics, sys, urllib.parse, urllib.request, urllib.error, datetime as dt

KEY = (os.environ.get("YT_API_KEY") or "").strip() or sys.exit("Нет YT_API_KEY")
API = "https://www.googleapis.com/youtube/v3/"
QUERIES = ["what if you were the last person on earth", "what if you", "last person on earth animated",
           "day by day survival animated", "what would happen if humans disappeared",
           "how long would you survive", "what if you were stranded", "animated survival story",
           "what happens day by day if", "what if earth"]


def get(path, **p):
    p["key"] = KEY
    with urllib.request.urlopen(API + path + "?" + urllib.parse.urlencode(p), timeout=30) as r:
        return json.load(r)


def iso(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return 0 if not m else int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0)


since = (dt.datetime.utcnow() - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
ids = set()
for q in QUERIES:
    for dur in ("medium", "long"):
        try:
            r = get("search", part="id", q=q, type="video", videoDuration=dur, order="viewCount",
                    publishedAfter=since, relevanceLanguage="en", maxResults=25)
            ids |= {it["id"]["videoId"] for it in r.get("items", [])}
        except urllib.error.HTTPError as e:
            print("fail", q, e.code)
idl = list(ids); vids = []
for i in range(0, len(idl), 50):
    vids += get("videos", part="snippet,statistics,contentDetails", id=",".join(idl[i:i + 50])).get("items", [])
cl = list({v["snippet"]["channelId"] for v in vids}); subs = {}
for i in range(0, len(cl), 50):
    for c in get("channels", part="statistics", id=",".join(cl[i:i + 50])).get("items", []):
        subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
rows = []
for v in vids:
    t = v["snippet"]["title"]
    if sum(c.isascii() for c in t) / max(len(t), 1) < 0.9:
        continue
    s = v["statistics"]; vw = int(s.get("viewCount", 0) or 0); sec = iso(v["contentDetails"]["duration"])
    if sec < 240 or vw < 200_000:
        continue
    sb = subs.get(v["snippet"]["channelId"], 0)
    rows.append(dict(id=v["id"], t=t, ch=v["snippet"]["channelTitle"], vw=vw, sb=sb, min=round(sec / 60, 1),
                     ratio=round(vw / max(sb, 1000), 2),
                     eng=round((int(s.get("likeCount", 0) or 0) + int(s.get("commentCount", 0) or 0)) / max(vw, 1) * 100, 2),
                     d=v["snippet"]["publishedAt"][:10]))
rows.sort(key=lambda r: r["vw"], reverse=True)

hooks = {}
try:
    from youtube_transcript_api import YouTubeTranscriptApi
    api = YouTubeTranscriptApi()
    for r in sorted(rows, key=lambda r: r["ratio"], reverse=True)[:12]:
        try:
            tr = api.fetch(r["id"], languages=["en"])
            hooks[r["id"]] = " ".join(x.text for x in tr if x.start < 90).replace("\n", " ")[:1200]
        except Exception as e:
            hooks[r["id"]] = f"(нет субтитров: {type(e).__name__})"
except Exception as e:
    print("transcripts unavailable", e)

out = f"scout/long-{dt.date.today().isoformat()}.md"
os.makedirs("scout", exist_ok=True)
with open(out, "w") as f:
    mins = [r["min"] for r in rows[:30]]
    f.write(f"# Длинные видео ниши (12 мес)\nВидео: {len(rows)}. Медиана длины топ-30: {statistics.median(mins) if mins else 0} мин\n\n")
    f.write("| Просм. | Подп. | Залёт | Мин | Вовл.% | Дата | Канал | Название |\n|---|---|---|---|---|---|---|---|\n")
    for r in rows[:40]:
        f.write(f"| {r['vw']:,} | {r['sb']:,} | {r['ratio']}x | {r['min']} | {r['eng']} | {r['d']} | {r['ch'][:22]} | [{r['t'][:70].replace('|','/')}](https://youtu.be/{r['id']}) |\n")
    f.write("\n## Хуки (первые 90 с) — топ по залёту\n")
    for i, h in hooks.items():
        r = next(x for x in rows if x["id"] == i)
        f.write(f"\n### {r['t']} — {r['vw']:,} / {r['sb']:,} подп. / {r['min']} мин\n{h}\n")
print(open(out).read())
