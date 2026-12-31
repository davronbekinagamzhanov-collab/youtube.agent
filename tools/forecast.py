"""Агент «Прогноз»: примерная оценка сценария ДО съёмки. forecast.py epNNN
Две вещи отдельно: вилка просмотров по нашим прошлым роликам этой темы и баллы за сходство с приёмами лидеров ниши."""
import json, sys, re, glob, statistics as st
ep = sys.argv[1]; E = json.load(open(f"episodes/{ep}.json")); L = [l["text"] for l in E["lines"]]; title = E["title"].lower()
STOP = set("what if the a an of to in on you your were was had how long would is it its and for s every day one two time times got get gets happens happen happened body minute second seconds turned off noon stood never stopped they their this that there year years old".split()); W = lambda s: {w for w in re.findall(r"[a-z]{3,}", s.lower())} - STOP
own = [(int(m[1].replace(",", "")), m[2]) for l in open(sorted(glob.glob("weeks/stats-*.md"))[-1]) for m in [re.match(r"\| \d{4}-\d\d-\d\d \| ([\d,]+) \|.*?\[(.+?)\]\(", l)] if m]
same = [v for v, t in own if re.search(r"^\W*what if|gravity|friction|speed", t.lower()) and "part" not in t.lower()]
q = st.quantiles(same, n=4)
S = {}
for f in glob.glob("scout/20*.json"):
    for r in json.load(open(f)):
        if isinstance(r, dict) and "ratio" in r: S[r["id"]] = r
near = sorted(((len(W(title) & W(r["title"])), r["ratio"], r) for r in S.values()), key=lambda x: (-x[0], -x[1])); near = [r for n, _, r in near if n][:3]
T = " ".join(L).lower()
try: FR = json.load(open(f"scout/fresh/{ep}.json"))
except FileNotFoundError: FR = {}
P = [("в названии герой и безумный поступок (или What if)", 10, bool(re.match(r"\W*(what if|how |why |he |she |they |my friend )", title))),
     ("один понятный предмет, название до 9 слов", 10, len(re.findall(r"\w+", title)) <= 9),
     ("спрос есть, но тему не заездили (сторож fresh.py)", 20, FR.get("verdict") in ("свободно", "спрос есть") if FR else bool(near) and near[0]["ratio"] >= 100),
     ("цепочка: 4 или больше проблем подряд", 10, len(E.get("chain", [])) >= 4),
     ("в тексте есть числа для сравнения", 10, bool(re.search(r"\d|hundred|thousand|million|billion|miles|degrees|times", T))),
     ("неожиданный финал и 3 поворота", 15, bool(E.get("twist")) and (ep < "ep052" or len(E.get("twists", [])) >= 3)),
     ("цель, соперник и ложная победа", 10, ep < "ep052" or all(E.get("story", {}).get(k) for k in ("goal", "rival", "fake_win"))),
     ("шутка, которую захочется написать в комментарии", 10, bool(E.get("gag"))),
     ("проверенный факт", 5, bool(E.get("sources")))]
s = sum(p for _, p, ok in P if ok)
print(f"{ep}: {E['title']}\nБаллы: {s} из 100")
for n, p, ok in P: print("  +" if ok else "  –", n, f"({p})")
print(f"Наши похожие ролики: {len(same)}, обычно {q[0]:.0f}–{q[2]:.0f} просмотров, лучший {max(same)}")
print("Похожие залёты:", "; ".join(f"{r['title'][:50]} ({r['views']:,})" for r in near) or "нет")
print("Решение:", "СНИМАТЬ" if s >= 80 else "ДОРАБОТАТЬ" if s >= 60 else "НЕ СНИМАТЬ")
