"""Сравнение ниш по реальным данным YouTube (бесплатно, YouTube Data API).
Для каждой ниши: Shorts за последние 60 дней (США, англ.), топ по просмотрам.
Считаем: медиана просмотров, сколько видео >= 1M, сколько залётов у маленьких
каналов (< 100k подписчиков и >= 500k просмотров), вовлечённость.
Пишет scout/niches-YYYY-MM-DD.md
"""
import json, os, statistics, sys, urllib.error, urllib.parse, urllib.request, datetime as dt

KEY = (os.environ.get("YT_API_KEY") or "").strip()
if not KEY:
    sys.exit("Нет YT_API_KEY")
API = "https://www.googleapis.com/youtube/v3/"
NICHES = {
    "3D сравнение размеров": ["size comparison 3d", "biggest in the world comparison"],
    "Рейтинги (ranked)": ["ranked by", "most dangerous ranked"],
    "What if — история от 2-го лица": ["what if you", "what happens if you"],
    "Как это устроено (3D)": ["how it works animation", "inside engine animation"],
    "Сборка / трансформация": ["satisfying build animation", "building a car animation"],
    "Выживание": ["how to survive", "would you survive"],
    "История анимацией": ["history animated", "what life was like"],
    "Мультяшные истории": ["animated story", "funny animation story"],
    "Тело человека": ["what happens to your body", "inside human body animation"],
    "Деньги / богатство": ["how rich is", "how much money"],
}


def get(path, **p):
    p["key"] = KEY
    with urllib.request.urlopen(API + path + "?" + urllib.parse.urlencode(p), timeout=30) as r:
        return json.load(r)


since = (dt.datetime.utcnow() - dt.timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
report = []
for name, qs in NICHES.items():
    ids = set()
    for q in qs:
        try:
            r = get("search", part="id", q=q, type="video", videoDuration="short", order="viewCount",
                    publishedAfter=since, relevanceLanguage="en", regionCode="US", maxResults=50)
            ids |= {it["id"]["videoId"] for it in r.get("items", [])}
        except urllib.error.HTTPError as e:
            print("fail", q, e.code, e.read().decode()[:200])
    idl = list(ids); vids = []
    for i in range(0, len(idl), 50):
        vids += get("videos", part="snippet,statistics", id=",".join(idl[i:i + 50])).get("items", [])
    cl = list({v["snippet"]["channelId"] for v in vids}); subs = {}
    for i in range(0, len(cl), 50):
        for c in get("channels", part="statistics", id=",".join(cl[i:i + 50])).get("items", []):
            subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
    views = []; small = []; eng = []; best = []
    for v in vids:
        s = v["statistics"]; vw = int(s.get("viewCount", 0) or 0)
        t = v["snippet"]["title"]
        if sum(c.isascii() for c in t) / max(len(t), 1) < 0.9:
            continue
        sb = subs.get(v["snippet"]["channelId"], 0)
        views.append(vw)
        eng.append((int(s.get("likeCount", 0) or 0) + int(s.get("commentCount", 0) or 0)) / max(vw, 1) * 100)
        if sb < 100_000 and vw >= 500_000:
            small.append((vw, sb, t, v["id"]))
        best.append((vw, sb, t, v["id"]))
    best.sort(reverse=True); small.sort(reverse=True)
    report.append({
        "niche": name, "n": len(views),
        "median": int(statistics.median(views)) if views else 0,
        "m1": sum(x >= 1_000_000 for x in views),
        "small": len(small), "eng": round(statistics.median(eng), 2) if eng else 0,
        "top": best[:3], "smalltop": small[:3],
    })

report.sort(key=lambda r: (r["small"], r["median"]), reverse=True)
os.makedirs("scout", exist_ok=True)
out = f"scout/niches-{dt.date.today().isoformat()}.md"
with open(out, "w") as f:
    f.write("# Сравнение ниш (Shorts, 60 дней, США)\n\n")
    f.write("| Ниша | Видео | Медиана просмотров | ≥1M | Залёты маленьких каналов | Вовлеч.% |\n|---|---|---|---|---|---|\n")
    for r in report:
        f.write(f"| {r['niche']} | {r['n']} | {r['median']:,} | {r['m1']} | {r['small']} | {r['eng']} |\n")
    for r in report:
        f.write(f"\n## {r['niche']}\nЗалёты маленьких каналов:\n")
        for vw, sb, t, i in r["smalltop"]:
            f.write(f"- {vw:,} просм. / {sb:,} подп. — [{t[:80]}](https://youtube.com/shorts/{i})\n")
print(open(out).read())
