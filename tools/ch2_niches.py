"""Агент «Нишевик» канала 2: какие ниши ДЛИННЫХ видео открыты для маленьких каналов. Бесплатно, YouTube Data API, без токенов Claude.
Считает не просмотры гигантов, а шанс маленького канала: берём видео 4-20 минут за 120 дней, каналы до 100 тыс. подписчиков.
python tools/ch2_niches.py -> ch2/reports/niches-ДАТА.md и .json"""
import json, os, re, sys, statistics as st, urllib.parse, urllib.request, datetime as dt
KEY = (os.environ.get("YT_API_KEY") or "").strip() or sys.exit("Нет YT_API_KEY")
def get(path, **p):
    p["key"] = KEY
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(p), timeout=30) as r: return json.load(r)
N = {
 "Сколько ты протянешь (survival by numbers)": ["how long would you survive at every", "how long would you last in every", "could you survive animated science"],
 "What if YOU, история от 2-го лица": ["what if you were animated story", "what if you could for 10 years"],
 "Как устроено / инженерия": ["how it works animation engineering explained", "insane engineering of animated"],
 "История анимацией": ["animated history documentary explained", "what was daily life like in history animated"],
 "Космос": ["space documentary animated what would happen", "what would happen if you fell into planet"],
 "Деньги и бизнес": ["how company makes money explained animated", "animated money story"],
 "Тело человека": ["what happens to your body hour by hour", "what happens inside your body animated"],
 "Масштаб и сравнения": ["every level of explained comparison", "what is at every depth height"],
}
now = dt.datetime.now(dt.timezone.utc); iso = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")
def sec(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or ""); return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
out = []
for name, qs in N.items():
    ids = []
    for q in qs:
        for order in ("relevance", "viewCount"):
            r = get("search", part="id", q=q, type="video", videoDuration="medium", order=order, relevanceLanguage="en", publishedAfter=iso(now - dt.timedelta(days=120)), maxResults=50)
            ids += [i["id"]["videoId"] for i in r.get("items", [])]
    ids = list(dict.fromkeys(ids)); V = []
    for i in range(0, len(ids), 50): V += get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50])).get("items", [])
    ch = list({v["snippet"]["channelId"] for v in V}); C = {}
    for i in range(0, len(ch), 50):
        for c in get("channels", part="snippet,statistics", id=",".join(ch[i:i+50])).get("items", []): C[c["id"]] = c
    rows = []
    for v in V:
        c = C.get(v["snippet"]["channelId"]); lang = (v["snippet"].get("defaultAudioLanguage") or "en")[:2]
        if not c or lang != "en": continue
        rows.append(dict(id=v["id"], t=v["snippet"]["title"], v=int(v["statistics"].get("viewCount", 0)), s=int(c["statistics"].get("subscriberCount", 0)), ch=c["snippet"]["title"], born=c["snippet"]["publishedAt"][:10], min=round(sec(v["contentDetails"]["duration"]) / 60, 1), d=v["snippet"]["publishedAt"][:10]))
    small = [r for r in rows if r["s"] < 100000 and (now - dt.datetime.fromisoformat(r["d"] + "T00:00:00+00:00")).days >= 7]
    young = [r for r in small if (now - dt.datetime.fromisoformat(r["born"] + "T00:00:00+00:00")).days < 365]
    hit = lambda R, k: sum(r["v"] >= k for r in R)
    out.append(dict(name=name, n=len(rows), small=len(small), med=st.median([r["v"] for r in small]) if small else 0, p100=round(100 * hit(small, 100000) / max(1, len(small))), m1=hit(small, 1000000), young=len(young), young100=hit(young, 100000), top=sorted(small, key=lambda r: -r["v"])[:8]))
out.sort(key=lambda x: (-x["p100"], -x["med"])); day = str(now.date()); os.makedirs("ch2/reports", exist_ok=True)
json.dump(out, open(f"ch2/reports/niches-{day}.json", "w"), ensure_ascii=False, indent=1)
L = [f"# Ниши длинных видео: шанс маленького канала ({day})", "", "Видео 4–20 минут, 120 дней, английский, каналы до 100 тыс. подписчиков, старше недели. Поиск YouTube показывает скорее удачные видео, поэтому сравнивать ниши между собой, а не считать это обещанием.", "", "| Ниша | Видео малых каналов | Медиана | Набрали 100 тыс. | ≥1 млн | Каналам меньше года: 100 тыс.+ |", "|---|---|---|---|---|---|"]
L += [f"| {o['name']} | {o['small']} | {o['med']:,.0f} | {o['p100']}% | {o['m1']} | {o['young100']} из {o['young']} |" for o in out]
for o in out: L += ["", "## " + o["name"]] + [f"- {r['v']:,} / {r['s']:,} подп. / {r['min']} мин / канал с {r['born']}: [{r['t'][:90]}](https://youtu.be/{r['id']}) — {r['ch']}" for r in o["top"]]
open(f"ch2/reports/niches-{day}.md", "w").write("\n".join(L) + "\n"); print("\n".join(L[:16]))
