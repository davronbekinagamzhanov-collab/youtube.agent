"""Агент «Хуки и тренды»: берёт залетевшие Shorts из scout/*.json, находит, какие начала и фразы сейчас работают
и что появилось нового по сравнению с прошлой разведкой. Пишет bible/HOOKS.md. Токены Claude не тратит."""
import glob, json, re, collections, statistics as st
F = [f for f in sorted(glob.glob("scout/20*.json"))]
now = json.load(open(F[-1])); old = json.load(open(F[-2])) if len(F) > 1 else []
PAT = {"What if you / your …": r"\bwhat if you", "… for N seconds / minutes": r"for \d+ (second|minute|hour|day)", "… disappeared / vanished": r"disappear|vanish|gone",
       "… stopped / turned off": r"stopped|turned off|stops", "How would … survive": r"surviv", "Why …": r"^\W*why\b", "How … (long / much / fast)": r"how (long|much|many|fast|big|deep)",
       "Every time / every day …": r"every (time|day|second)", "In this town / world …": r"in (this|a) (town|world|city)", "Last … / Only …": r"\b(last|only) (person|human|one)"}
W = set("the a an of to in on for and or is are was be it its if you your what how why would happen happens with this that from at by as i my we shorts short not can could do does did about facts science".split())
def grams(rows):
    c = collections.defaultdict(list)
    for r in rows:
        t = re.findall(r"[a-z]+", re.sub(r"#\w+", "", r["title"].lower()))
        for n in (2, 3):
            for g in {tuple(t[i:i+n]) for i in range(len(t)-n+1)}:
                if sum(w not in W for w in g) >= (n + 1) // 2: c[" ".join(g)].append(r)
    return {k: v for k, v in c.items() if len({x["channel"] for x in v}) >= 2}
clean = lambda s: re.sub(r"\s*#\w+", "", s).replace("|", "/").strip()
out = [f"# Хуки и тренды (сам обновляется, разведка {F[-1][6:16]})", "", "«Залёт» = просмотры ÷ подписчики. Берём ПРИЁМ, а не чужой ролик, героев или бренды.", "",
       "| Начало | Роликов | Медиана просмотров | Залёт (медиана) | Лучший пример |", "|---|---|---|---|---|"]
R = []
for n, rx in PAT.items():
    v = [r for r in now if re.search(rx, r["title"].lower())]
    if v: b = max(v, key=lambda r: r["ratio"]); R.append((st.median(r["ratio"] for r in v), f"| {n} | {len(v)} | {st.median(r['views'] for r in v):,.0f} | {st.median(r['ratio'] for r in v):.0f}x | {clean(b['title'])[:70]} |"))
out += [x for _, x in sorted(R, reverse=True)]
g, o = grams(now), grams(old)
new = sorted((k for k in g if k not in o), key=lambda k: (-len(k.split()), -len(g[k])))
keep = []
for k in new:
    if not any(k in x or len(set(k.split()) & set(x.split())) >= 2 for x in keep): keep.append(k)
new = keep[:10]
out += ["", "## Новые фразы, которых не было в прошлой разведке (минимум у 2 каналов)"] + ([f"- «{k}»: {len(g[k])} роликов, пример: {clean(g[k][0]['title'])[:70]}" for k in new] or ["- ничего нового"])
out += ["", "## 10 самых сильных залётов"] + [f"- {r['ratio']:.0f}x, {r['views']:,} просмотров: {clean(r['title'])[:80]}" for r in sorted(now, key=lambda r: -r["ratio"])[:10]]
open("bible/HOOKS.md", "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))
