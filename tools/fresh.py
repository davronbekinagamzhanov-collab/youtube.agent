"""Сторож тем: python tools/fresh.py ep052 [ep053 ...]. Ищет на YouTube похожие Shorts за 60 дней, пишет scout/fresh/epNNN.json.
Тему, которую уже сняли многие, не снимаем: копии стоят около 1000 просмотров (проверено 31.12.2026: иглу, мяч для гольфа, квадратные колёса, корабль с шариками)."""
import json, os, re, sys, urllib.parse, urllib.request, datetime as dt, statistics as st
KEY = (os.environ.get("YT_API_KEY") or "").strip()
def get(path, **p):
    p["key"] = KEY
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(p), timeout=30) as r: return json.load(r)
STOP = set("what if the a an of to in on you your were was had how why is it its and for that he his put into with never ever shorts short this from one all".split())
stem = lambda w: re.sub(r"(ing|ed|es|s)$", "", w)
W = lambda s: {stem(w) for w in re.findall(r"[a-z]{3,}", s.lower())} - STOP
os.makedirs("scout/fresh", exist_ok=True); now = dt.datetime.now(dt.timezone.utc)
for ep in sys.argv[1:]:
    E = json.load(open(f"episodes/{ep}.json")); q = E.get("search") or re.sub(r"[^\w\s']", "", E["title"]); ids = []
    r = get("search", part="snippet", q=q, type="video", videoDuration="short", order="relevance", relevanceLanguage="en", publishedAfter=(now - dt.timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%SZ"), maxResults=50)
    ids = [i["id"]["videoId"] for i in r.get("items", [])]; V = get("videos", part="snippet,statistics", id=",".join(ids)).get("items", []) if ids else []
    key = W(E.get("search") or E["title"]); need = max(2, round(len(key) * .6)); obj = E.get("object")   # object: ["ocean|sea","phone"] = слова, без которых это другая история
    hit = (lambda t: all(re.search(o, t.lower()) for o in obj)) if obj else (lambda t: len(W(t) & key) >= need)
    same = sorted(({"title": v["snippet"]["title"], "views": int(v["statistics"].get("viewCount", 0)), "id": v["id"], "date": v["snippet"]["publishedAt"][:10]} for v in V if hit(v["snippet"]["title"])), key=lambda x: -x["views"])
    idea = [int(v["statistics"].get("viewCount", 0)) for v in V if len(W(v["snippet"]["title"] + " " + v["snippet"]["description"][:200]) & key) >= max(2, round(len(key) * .5))]   # сама идея, без нашего сюжета
    views = [x["views"] for x in same]; low = sum(v < 5000 for v in views)
    verdict = "свободно" if len(same) < 6 else "спрос есть" if views[0] >= 100000 and len(same) < 15 else "заезжено"
    json.dump({"date": str(now.date()), "title": E["title"], "search": q, "same": len(same), "median": st.median(views) if views else 0, "verdict": verdict, "idea": len(idea), "idea_median": st.median(idea) if idea else 0, "top": same[:8]}, open(f"scout/fresh/{ep}.json", "w"), ensure_ascii=False, indent=1)
    print(ep, verdict, "| сама идея:", len(idea), "| похожих за 60 дней:", len(same), "| середина:", st.median(views) if views else 0, "| лучший:", same[0]["title"][:60] + f" {views[0]:,}" if same else "нет")
