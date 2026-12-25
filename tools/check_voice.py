"""Проверка голоса: то ли сказано, что в сценарии. Плохая реплика -> стоп, ролик не собирается."""
import json, sys, re, difflib
ep = sys.argv[1]; E = json.load(open(f"episodes/{ep}.json")); d = f"video/public/audio/{ep}"
W = json.load(open(f"{d}/words.json")); T = json.load(open(f"{d}/timings.json")); bad = 0
n = lambda s: re.sub(r"[^a-z ]", "", s.lower())
for i, l in enumerate(E["lines"]):
    said = " ".join(w[0] for w in W[i]); r = difflib.SequenceMatcher(None, n(l["text"]), n(said)).ratio()
    k = len(l["text"].split()); pace = T[i] / k
    flag = (r < .55 and k > 2) or pace > 1.5 or pace < .12
    bad += flag
    print("ПЛОХО" if flag else "ok", i, round(r, 2), f"{T[i]}s", "|", l["text"], "|", said)
sys.exit(1 if bad else 0)
