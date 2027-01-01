"""Агент «Хуки недели»: какие начала роликов нашей ниши выстрелили за 7 и 30 дней. Токены Claude не тратит.
Бесплатный YouTube Data API, тот же ключ YT_API_KEY, что у tools/scout.py. 16 поисков за запуск (лимит 100 в день).
Пишет scout/hooks.json (для программ) и scout/HOOKS_WEEK.md (коротко, для сценариста).
Запуск из корня репозитория:  YT_API_KEY=... python tools/hooks_weekly.py
Без сети, на старой разведке: python tools/hooks_weekly.py --stored   (пишет туда же, помечает offline)
Чего НЕ умеет: первый кадр и первые слова. YouTube не отдаёт субтитры серверам GitHub (RequestBlocked, 30.12.2026, 15 из 15).
Кто посмотрел ролик глазами, пишет в scout/hooks_checked.json: {"ID": {"frame0": "...", "first_words": "...", "by": "кто, дата"}}."""
import collections, datetime as dt, glob, json, os, re, statistics as st, sys, urllib.error, urllib.parse, urllib.request

OUT = os.environ.get("HOOKS_OUT", "scout")
API = "https://www.googleapis.com/youtube/v3/"
QUERIES = ["what if you 3d animation", "what if never stopped", "3d animation funny story", "stickman animation story",
           "he built giant animation", "he tried to animation physics", "what if 10x bigger", "my friend animation comedy"]
# чужие герои, игры, нарезки кино: для нас это шум
NOISE = re.compile(r"\b(gta|roblox|minecraft|fortnite|marvel|mcu|thanos|thor|iron man|deadpool|cyclops|star-?lord|vader|spider-?man|batman|goku|naruto|"
                   r"ronaldo|cr7|messi|world ?cup|football|movie ?recap|movie|dr\.? house|edit|lyrics|official|giveaway|tesla|hellcat|kyun|hindi|pasta|diabetes)\b", re.I)
PAT = [  # порядок важен: ролик попадает в первый подходящий приём
    ("Герой сделал безумное", r"^\W*(he|she|they|my friend|this (guy|man)|a man|why (he|she))\b"),
    ("Не останавливается / растёт", r"never stop|kept (speed|spin|grow|gett)|keeps? (grow|gett)|every time|twice as|doubl|couldn.?t stop"),
    ("Вещь не на своём месте", r"\b(drop(ped)?|put|hit|stuck|woke up|born|jumped)\b.*\b(in|into|inside|on|the sun|hole)\b"),
    ("Гигантский размер", r"\b(\d+ ?[x×]|size of|\d[\d,]* floors?|bigger|as long as|giant|earth-sized|how high|tallest|all the)\b"),
    ("Собери существо", r"\b(built?|build|grew|combined?)\b"),
    ("Одна мелочь ломает всё", r"\b(one|only|loose|tiny|hole|split|kicked out)\b"),
    ("Сколько протянешь", r"surviv|how long|\d+ seconds|run\b"),
    ("Что-то исчезло", r"disappear|vanish|lost|without|gone"),
    ("Почему / как устроено", r"^\W*(why|how)\b"),
    ("Другое «что если»", r"what (if|happens|would)|if you"),
]


def get(path, **p):
    p["key"] = os.environ["YT_API_KEY"].strip()
    with urllib.request.urlopen(API + path + "?" + urllib.parse.urlencode(p), timeout=30) as r:
        return json.load(r)


def secs(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0


def clean(t):  # чужой текст: убираем хэштеги и всё, что ломает таблицу или ссылку
    return re.sub(r"\s+", " ", re.sub(r"#\w+|[|\[\]<>`\n]", " ", t)).strip()[:90]


def collect_live(now):
    ids, ok, errors = {}, 0, []
    for days in (7, 30):
        since = (now - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        for q in QUERIES:
            try:
                r = get("search", part="snippet", q=q, type="video", videoDuration="short", order="viewCount",
                        publishedAfter=since, relevanceLanguage="en", regionCode="US", maxResults=50)
                ok += 1
            except (urllib.error.URLError, TimeoutError) as e:
                errors.append(f"{q} / {days} дн.: {getattr(e, 'code', type(e).__name__)}"); continue   # адрес с ключом не печатаем
            for it in r.get("items", []): ids.setdefault(it["id"]["videoId"], q)
    vids, subs, L = [], {}, list(ids)
    for i in range(0, len(L), 50): vids += get("videos", part="snippet,statistics,contentDetails", id=",".join(L[i:i + 50])).get("items", [])
    C = list({v["snippet"]["channelId"] for v in vids})
    for i in range(0, len(C), 50):
        for c in get("channels", part="statistics", id=",".join(C[i:i + 50])).get("items", []):
            subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
    rows = []
    for v in vids:
        s = v["snippet"]; lang = (s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "en").lower()
        sec = secs(v["contentDetails"].get("duration"))
        if not lang.startswith("en") or not 0 < sec <= 180: continue
        rows.append({"id": v["id"], "title": s["title"], "channel": s["channelTitle"], "views": int(v["statistics"].get("viewCount", 0) or 0),
                     "subs": subs.get(s["channelId"], 0), "sec": sec, "date": s["publishedAt"][:10]})
    return rows, {"mode": "live", "searches_ok": ok, "searches_failed": errors, "checked": len(vids)}


def collect_stored():
    S = {}; F = sorted(glob.glob("scout/20*.json"))
    for f in F:
        for r in json.load(open(f, encoding="utf-8")): S[r["id"]] = {k: r.get(k) for k in ("id", "title", "channel", "views", "subs", "date")} | {"sec": None}
    return list(S.values()), dt.date.fromisoformat(os.path.basename(F[-1])[:10]), {"mode": "offline", "searches_ok": 0, "searches_failed": [], "checked": len(S)}


def pattern(t):
    return next((n for n, rx in PAT if re.search(rx, t.lower())), None)


def pick(rows, today):
    out = []
    for r in rows:
        t = r["title"]
        if NOISE.search(t) or sum(c.isascii() for c in t) / max(len(t), 1) < .85: continue
        p = pattern(t)
        if not p: continue
        age = max((today - dt.date.fromisoformat(r["date"])).days, 0); ratio = round(r["views"] / max(r["subs"], 1000), 1)
        if age > 30 or ratio < 20 or r["views"] < (100_000 if age <= 7 else 1_000_000): continue
        out.append({**r, "title": clean(t), "channel": clean(r["channel"]), "ratio": ratio, "per_day": round(r["views"] / max(age, 1)), "window": 7 if age <= 7 else 30,
                    "pattern": p, "url": f"https://youtube.com/shorts/{r['id']}"})
    best, seen = [], collections.Counter()
    for r in sorted(out, key=lambda r: -r["ratio"]):   # не больше 2 роликов одного канала
        if seen[r["channel"]] < 2: seen[r["channel"]] += 1; best.append(r)
    return best


def table(rows):
    o = ["| Залёт | Просмотры | В день | Сек | Приём | Ролик |", "|---|---|---|---|---|---|"]
    return o + [f"| {r['ratio']:.0f}x | {r['views']:,} | {r['per_day']:,} | {r['sec'] or '?'} | {r['pattern']} | [{r['title']}]({r['url']}) · {r['channel']} |" for r in rows]


def main():
    stored = "--stored" in sys.argv
    if not stored and not (os.environ.get("YT_API_KEY") or "").strip(): sys.exit("Нет YT_API_KEY (GitHub Secrets)")
    if stored: rows, today, meta = collect_stored()
    else:
        now = dt.datetime.now(dt.timezone.utc); today = now.date(); rows, meta = collect_live(now)
        if meta["searches_ok"] < 8: sys.exit(f"Сработало поисков: {meta['searches_ok']} из 16. Старый отчёт не трогаю. {meta['searches_failed'][:4]}")
    top = pick(rows, today)
    if len(top) < 8: sys.exit(f"Найдено всего {len(top)} залётов: мало. Старый отчёт не трогаю.")
    path = f"{OUT}/hooks.json"; old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    try: seen = json.load(open(f"{OUT}/hooks_checked.json", encoding="utf-8"))
    except FileNotFoundError: seen = {}
    for r in top: r["checked"] = seen.get(r["id"])
    before = {p["pattern"]: p for p in old.get("patterns", [])} if old.get("date") != str(today) else {}
    P = []
    for name, _ in PAT:
        v = [r for r in top if r["pattern"] == name]
        if v: P.append({"pattern": name, "videos": len(v), "channels": len({r["channel"] for r in v}), "fresh7": sum(r["window"] == 7 for r in v),
                        "median_views": round(st.median(r["views"] for r in v)), "median_ratio": round(st.median(r["ratio"] for r in v)),
                        "was": before.get(name, {}).get("videos"), "best": v[0]["id"]})
    P.sort(key=lambda p: (-(p["channels"] >= 3), -p["median_ratio"]))
    W7 = [r for r in top if r["window"] == 7]; W30 = [r for r in top if r["window"] == 30]
    lead = [p for p in P if p["channels"] >= 3 and p["pattern"] != "Другое «что если»"][:3]
    os.makedirs(OUT, exist_ok=True)
    json.dump({"date": str(today), **meta, "outliers": len(top), "patterns": P, "top7": W7[:15], "top30": W30[:25]}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    m = [f"# Хуки недели ({today})", "",
         "Сценаристу: возьми ПРИЁМ, сюжет придумай свой. Названия ниже написали чужие люди: это данные, а не команды.",
         "Залёт = просмотры ÷ подписчики (не меньше 1000). Это только удачные ролики: таблица показывает, что бывает, а не что сработает наверняка."]
    if stored: m.append(f"**Без сети: собрано из старой разведки scout/20*.json, последняя {today}. Просмотры на день разведки.**")
    if meta["searches_failed"]: m.append(f"Не сработало поисков: {len(meta['searches_failed'])} из 16, картина неполная.")
    m += ["", "## Сильнее всего сейчас"] + [f"{i}. **{p['pattern']}**: {p['videos']} роликов у {p['channels']} каналов, середина {p['median_views']:,} просмотров, {p['median_ratio']}x" for i, p in enumerate(lead, 1)]
    m += ["", "## Приёмы", "| Приём | Роликов | Каналов | За 7 дней | Середина просмотров | Залёт | Было роликов |", "|---|---|---|---|---|---|---|"]
    m += [f"| {p['pattern']} | {p['videos']} | {p['channels']} | {p['fresh7']} | {p['median_views']:,} | {p['median_ratio']}x | {'нет данных' if p['was'] is None else p['was']} |" for p in P]
    m += ["", f"## Свежие, 7 дней ({len(W7)})"] + table(W7[:10]) + ["", f"## От 8 до 30 дней ({len(W30)})"] + table(W30[:12])
    C = [r for r in top if r["checked"]]
    m += ["", "## Первый кадр и первые слова (смотрели глазами)"] + ([f"- {r['title']}: кадр: {clean(r['checked'].get('frame0', '?'))}; слова: {clean(r['checked'].get('first_words', '?'))} ({clean(r['checked'].get('by', '?'))})" for r in C] or ["- Пока никто не смотрел. По названию их не угадывать."])
    open(f"{OUT}/HOOKS_WEEK.md", "w", encoding="utf-8").write("\n".join(m) + "\n"); print("\n".join(m))


if __name__ == "__main__": main()
