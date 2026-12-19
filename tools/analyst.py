"""Аналитик канала (бесплатно, YouTube Data API, публичные данные).
Просмотры, лайки, комментарии каждого видео + все тексты комментариев зрителей.
Пишет weeks/stats-YYYY-MM-DD.md — воскресный мозг читает его перед сценариями.
"""
import json, os, sys, urllib.parse, urllib.request, datetime as dt
KEY = (os.environ.get("YT_API_KEY") or "").strip() or sys.exit("Нет YT_API_KEY")
CH = "UCaRfoqQl1L-xg8sAgCLEg4w"
API = "https://www.googleapis.com/youtube/v3/"
def get(p, **q):
    q["key"] = KEY
    with urllib.request.urlopen(API + p + "?" + urllib.parse.urlencode(q), timeout=30) as r:
        return json.load(r)
up = "UU" + CH[2:]
ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId=up, maxResults=50).get("items", [])]
vids = get("videos", part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", []) if ids else []
rows = []
for v in vids:
    s = v["statistics"]; comments = []
    try:
        for t in get("commentThreads", part="snippet", videoId=v["id"], maxResults=50, order="relevance").get("items", []):
            c = t["snippet"]["topLevelComment"]["snippet"]
            comments.append((c.get("likeCount", 0), c["textOriginal"].replace("\n", " ")[:200], c.get("authorChannelId", {}).get("value") == CH))
    except Exception:
        pass
    vw = int(s.get("viewCount", 0)); lk = int(s.get("likeCount", 0))
    rows.append(dict(t=v["snippet"]["title"], d=v["snippet"]["publishedAt"][:10], v=vw, l=lk, c=int(s.get("commentCount", 0)),
                     lr=round(lk / max(vw, 1) * 100, 1), id=v["id"], comments=comments))
rows.sort(key=lambda r: r["d"], reverse=True)
out = f"weeks/stats-{dt.date.today().isoformat()}.md"; os.makedirs("weeks", exist_ok=True)
with open(out, "w") as f:
    tv = sum(r["v"] for r in rows)
    f.write(f"# Статистика канала — {dt.date.today()}\nВсего видео: {len(rows)} · просмотров: {tv:,}\n\n| Дата | Просм. | Лайки | Лайк% | Комм. | Видео |\n|---|---|---|---|---|---|\n")
    for r in rows:
        f.write(f"| {r['d']} | {r['v']:,} | {r['l']} | {r['lr']} | {r['c']} | [{r['t'][:60]}](https://youtube.com/shorts/{r['id']}) |\n")
    f.write("\n## Комментарии зрителей (идеи и запросы — брать в темы!)\n")
    for r in rows:
        viewers = [c for c in r["comments"] if not c[2]]
        if viewers:
            f.write(f"\n**{r['t'][:60]}**\n")
            for lk, txt, _ in viewers:
                f.write(f"- ({lk}👍) {txt}\n")
    f.write("\n## Без ответа канала\n")
    for r in rows:
        if any(not c[2] for c in r["comments"]) and not any(c[2] for c in r["comments"]):
            f.write(f"- {r['t'][:60]}\n")
    # Цели по лайкам: bible/like_goals.json = [{"match": "часть названия", "goal": 500, "part2": "ep020"}]
    try:
        goals = json.load(open("bible/like_goals.json"))
    except Exception:
        goals = []
    if goals:
        f.write("\n## Цели по лайкам (выпускать Part 2 только при ✅)\n")
        for g in goals:
            r = next((r for r in rows if g["match"].lower() in r["t"].lower()), None)
            if not r:
                f.write(f"- ⌛ «{g['match']}» — видео ещё не вышло\n"); continue
            ok = r["l"] >= g["goal"]
            f.write(f"- {'✅ ЦЕЛЬ ВЗЯТА → ставим ' + g.get('part2','Part 2') if ok else '⏳ ждём'} · {r['t'][:50]} · {r['l']}/{g['goal']} лайков\n")
print(open(out).read())
