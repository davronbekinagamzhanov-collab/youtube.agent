"""Агент «Инструменты и мемы». Токены Claude не тратит.
1) ищет на GitHub новые бесплатные инструменты для видео (с открытой лицензией, живые) -> scout/tools.md
2) смотрит, что сейчас популярно в США среди коротких видео -> scout/trends.md
Ничего сам не устанавливает: только список, решает Claude."""
import json, os, re, urllib.request, urllib.parse, datetime as dt, collections
def get(u, h={}):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "omarwhy", **h}), timeout=30))
G = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]} if os.environ.get("GITHUB_TOKEN") else {}
since = (dt.date.today() - dt.timedelta(days=120)).isoformat(); alive = (dt.date.today() - dt.timedelta(days=30)).isoformat()
Q = {"3D и анимация": "blender python", "персонажи и губы": "lip sync", "голос": "text-to-speech", "звук и эффекты": "sound effects", "видео из кода": "video generation code", "скиллы для Claude": "claude skill video"}
FREE = {"MIT", "Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "CC0-1.0", "MPL-2.0", "GPL-3.0", "Unlicense"}
out = [f"# Бесплатные инструменты с GitHub ({dt.date.today()})", "Только живые проекты с открытой лицензией. ★ новый: создан за 120 дней.", ""]
for n, q in Q.items():
    out.append(f"## {n}"); k = 0
    for extra in (f"created:>{since} stars:>60", "stars:>800"):
        try: r = get("https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": f"{q} {extra} pushed:>{alive}", "sort": "stars", "per_page": 8}), G)["items"]
        except Exception as e: out.append(f"- поиск не сработал: {e}"); continue
        for x in r:
            l = (x.get("license") or {}).get("spdx_id")
            if l in FREE and k < 8: k += 1; out.append(f"- {'★ ' if x['created_at'][:10] > since else ''}[{x['full_name']}]({x['html_url']}) · {x['stargazers_count']:,} звёзд · {l} · {(x['description'] or '')[:130]}")
    if not k: out.append("- ничего подходящего")
    out.append("")
open("scout/tools.md", "w").write("\n".join(out)); print("\n".join(out)[:3500])
K = os.environ.get("YT_API_KEY", "").strip()
if K:
    wk = (dt.datetime.utcnow() - dt.timedelta(days=10)).strftime("%Y-%m-%dT%H:%M:%SZ"); ids = {}
    for q in ("meme shorts", "3d animation meme", "funny animation shorts", "new trend meme explained"):
        for it in get("https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode({"part": "snippet", "q": q, "type": "video", "videoDuration": "short", "order": "viewCount", "publishedAfter": wk, "regionCode": "US", "relevanceLanguage": "en", "maxResults": 25, "key": K}))["items"]: ids[it["id"]["videoId"]] = 1
    V = []; I = list(ids)
    for i in range(0, len(I), 50): V += get("https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode({"part": "snippet,statistics,contentDetails", "id": ",".join(I[i:i+50]), "key": K}))["items"]
    def sec(d): m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d); return sum(int(m[i] or 0) * k for i, k in ((1, 3600), (2, 60), (3, 1))) if m else 9999
    S = [v for v in V if sec(v["contentDetails"]["duration"]) <= 180]
    tags = collections.Counter(t.lower() for v in S for t in set(re.findall(r"#\w+", v["snippet"]["title"] + " " + v["snippet"].get("description", "")))); 
    o = [f"# Мемы и смешная анимация за 10 дней, США ({dt.date.today()})", "Берём приём или шутку своими словами. Чужие звуки, лица, герои и бренды не берём.", "", "Частые теги: " + ", ".join(f"{t} ({c})" for t, c in tags.most_common(25) if c > 1), ""]
    o += [f"- {int(v['statistics'].get('viewCount', 0)):,}: {v['snippet']['title'][:90]} ({v['snippet']['channelTitle']})" for v in sorted(S, key=lambda v: -int(v["statistics"].get("viewCount", 0)))[:25]]
    open("scout/trends.md", "w").write("\n".join(o)); print("\n".join(o)[:3000])
