"""Агент «Учитель»: сам делает выводы из статистики канала. Токены Claude не тратит.
Читает свежий weeks/stats-*.md, пишет bible/LEARN.md: какие темы усиливать, какие убрать."""
import glob, re, statistics as st, datetime as dt
f = sorted(glob.glob("weeks/stats-*.md"))[-1]
day = dt.date.fromisoformat(re.search(r"\d{4}-\d\d-\d\d", f)[0])
TOPICS = {"космос и планеты": r"earth|moon|sun|space|star|planet|venus|black hole|galax|saturn",
          "физика и силы природы": r"gravity|friction|magnet|speed|light|sound|time stop|time stopped|electric|accelerat",
          "тело человека": r"skeleton|bone|heart|body|shrink|blood",
          "выживание": r"stuck|lost|ice|survive|smoke|elevator|forest",
          "деньги и находки": r"\$|gold|win|diamond|meteorite|sell|money"}
rows = []
for l in open(f, encoding="utf-8"):
    m = re.match(r"\| (\d{4}-\d\d-\d\d) \| ([\d,]+) \| (\d+) \|.*?\[(.+?)\]\(", l)
    if m: rows.append((dt.date.fromisoformat(m[1]), int(m[2].replace(",", "")), int(m[3]), m[4]))
ripe = [r for r in rows if (day - r[0]).days >= 2]   # младше 2 дней судить рано
med = st.median(r[1] for r in ripe)
out = [f"# Что работает на нашем канале (сам обновляется, данные {day})", "",
       f"Роликов старше 2 дней: {len(ripe)}. Обычный ролик (медиана): {med:.0f} просмотров.", "",
       "| Тема | Роликов | Медиана | Решение |", "|---|---|---|---|"]
used = set(); res = []
for name, rx in TOPICS.items():
    v = [r[1] for r in ripe if r[3] not in used and re.search(rx, r[3].lower())]
    used |= {r[3] for r in ripe if re.search(rx, r[3].lower())}
    if v:
        m = st.median(v)
        d = "мало данных, пробовать" if len(v) < 3 else "УСИЛИТЬ" if m >= 1.3 * med else "УБРАТЬ" if m <= .5 * med else "оставить"
        res.append((m, f"| {name} | {len(v)} | {m:.0f} | {d} |"))
out += [r for _, r in sorted(res, reverse=True)]
part = [r[1] for r in ripe if "part" in r[3].lower()]; rest = [r[1] for r in ripe if "part" not in r[3].lower()]
if part: out += ["", f"«Part» в названии: медиана {st.median(part):.0f}, без него {st.median(rest):.0f}."]
out += ["", "## Лучшие 5 (делать похожее, но не копию)"] + [f"- {r[1]}: {r[3]}" for r in sorted(ripe, key=lambda r: -r[1])[:5]]
out += ["", "## Слабые 5 (так больше не делать)"] + [f"- {r[1]}: {r[3]}" for r in sorted(ripe, key=lambda r: r[1])[:5]]
open("bible/LEARN.md", "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))
