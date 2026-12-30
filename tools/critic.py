"""Агент «Критик»: не пускает слабый или шаблонный сценарий в рендер. critic.py epNNN
Проверяет хук, темп, факты, места, повторы прошлых серий (правило YouTube про шаблонный контент)."""
import json, sys, re, glob, difflib
ep = sys.argv[1]; E = json.load(open(f"episodes/{ep}.json")); L = [l["text"] for l in E["lines"]]; bad, warn = [], []
words = lambda s: re.findall(r"[a-z']+", s.lower()); n = sum(len(words(x)) for x in L)
if len(words(L[0])) > 12: bad.append(f"хук длинный: {len(words(L[0]))} слов, нужно до 12")
if re.match(r"\W*(hi|hello|hey|welcome|today|in this video)\b", L[0].lower()): bad.append("начало с приветствия или вступления")
if not 45 <= n <= 110: bad.append(f"слов {n}, нужно 45–110 (около 20–40 секунд)")
if not E.get("sources"): bad.append("нет источника факта")
if re.search(r"\bpart\s*\d", E["title"].lower()): bad.append("«Part» в названии: у нас такие ролики проваливаются")
P = E.get("places", []); 
if len(set(P)) < 3: bad.append("нужно минимум 3 разных места (поле places)")
if len(P) != len(L): bad.append(f"places должно быть по одному на реплику: {len(P)} из {len(L)}")
if not E.get("gag"): bad.append("нет шутки серии (поле gag)")
if not E.get("twist"): bad.append("нет поворота (поле twist)")
if not re.match(r"\W*(what if|how )", E["title"].lower()): bad.append("название должно начинаться с What if или How: ниша одна")
if len(E.get("chain", [])) < 4: bad.append("chain: минимум 4 проблемы, каждая рождается из прошлого решения")
if re.search(r"\b(marvel|roblox|gta|minecraft|fortnite|disney|pixar|spider-?man|batman|goku|naruto|religio\w*|sex\w*|suicid\w*|president)\b", " ".join(L + [E["title"]]).lower()): bad.append("чужой бренд или запретная тема")
prev = [f for f in sorted(glob.glob("episodes/ep*.json")) if ep not in f]
for f in prev:
    O = json.load(open(f)); 
    if "lines" not in O or not O["lines"] or "text" not in O["lines"][0]: continue
    r = difflib.SequenceMatcher(None, " ".join(L).lower(), " ".join(x.get("text", "") for x in O["lines"]).lower(), autojunk=False).ratio()
    if r > .55: bad.append(f"слишком похоже на {f[9:14]} ({r:.0%})")
show = [json.load(open(f)) for f in prev if f[9:14] >= "ep034" and '"engine": "show"' in open(f).read()][-2:]
W = lambda t: set(re.findall(r"[a-z]{4,}", t.lower())) - {"what", "were", "would"}
if any(W(o["title"]) & W(E["title"]) for o in show): bad.append("тот же предмет, что в одном из двух прошлых роликов: нужна новая тема")
if n and sum(len(words(x)) for x in L) / len(L) > 11: warn.append("реплики длинноваты")
if not any("?" in x for x in L): warn.append("нет ни одного вопроса")
for x in warn: print("совет:", x)
for x in bad: print("СТОП:", x)
print("критик:", "НЕ ПУСКАЮ" if bad else "пускаю", ep); sys.exit(bool(bad))
