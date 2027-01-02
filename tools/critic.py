"""Агент «Критик»: не пускает слабый или шаблонный сценарий в рендер. critic.py epNNN
Проверяет хук, темп, факты, места, повторы прошлых серий (правило YouTube про шаблонный контент)."""
import json, sys, re, glob, difflib
ep = sys.argv[1]; E = json.load(open(f"episodes/{ep}.json")); L = [l["text"] for l in E["lines"]]; bad, warn = [], []
words = lambda s: re.findall(r"[a-z']+", s.lower()); n = sum(len(words(x)) for x in L)
if len(words(L[0])) > 12: bad.append(f"хук длинный: {len(words(L[0]))} слов, нужно до 12")
if re.match(r"\W*(hi|hello|hey|welcome|today|in this video)\b", L[0].lower()): bad.append("начало с приветствия или вступления")
if not 45 <= n <= 170: bad.append(f"слов {n}, нужно 45–170 (около 20–65 секунд)")
if not E.get("sources"): bad.append("нет источника факта")
if re.search(r"\bpart\s*\d", E["title"].lower()): bad.append("«Part» в названии: у нас такие ролики проваливаются")
P = E.get("places", []); 
if len(set(P)) < 3: bad.append("нужно минимум 3 разных места (поле places)")
if len(P) != len(L): bad.append(f"places должно быть по одному на реплику: {len(P)} из {len(L)}")
if not E.get("gag"): bad.append("нет шутки серии (поле gag)")
if not E.get("twist"): bad.append("нет поворота (поле twist)")
if not re.match(r"\W*(what if|how |why |he |she |they |my friend |mustafa |omar )", E["title"].lower()): bad.append("название: герой и его безумный поступок (He Drained the Ocean to Find His Phone), либо What if / Why")
if ep >= "ep052" and not E.get("object"): bad.append("object: слова-предметы для сторожа тем, например [\"ocean|sea\",\"phone\"]")
if len(E.get("chain", [])) < 4: bad.append("chain: минимум 4 проблемы, каждая рождается из прошлого решения")
if re.search(r"\b(marvel|roblox|gta|minecraft|fortnite|disney|pixar|spider-?man|batman|goku|naruto|religio\w*|sex\w*|suicid\w*|president)\b", " ".join(L + [E["title"]]).lower()): bad.append("чужой бренд или запретная тема")
ST = E.get("story", {})   # с 31.12.2026: история, а не урок
for k, why in {"goal": "чего герой хочет и что поставил на кон", "rival": "кто мешает или смеётся", "fake_win": "момент, когда кажется, что всё получилось", "fall": "как всё рушится", "biggest": "самое большое зрелище, ближе к концу", "callback": "чем последняя сцена возвращает к первой"}.items():
    if ep >= "ep052" and not ST.get(k): bad.append(f"story.{k}: нет ({why})")
if ep >= "ep052" and len(E.get("twists", [])) < 3: bad.append("twists: нужно 3 поворота подряд, каждый удивляет")
if ep >= "ep052" and len(E.get("sfx", [])) < len(L): bad.append(f"звуков {len(E.get('sfx', []))}: нужно хотя бы по одному на реплику, на само действие")
B0 = (E.get("board") or [{}])[0].get("show", "")   # 01.01.2027: в ep052 герой появился только на третьей секунде
if ep >= "ep052" and not re.search(r"мустаф|омар|геро|лиц[оа]|рук[аи]", B0.lower()): bad.append("board[0]: в нулевом кадре нет героя. Кто это делает, видно сразу: лицо или руки и поступок вместе")
if ep >= "ep053": # 01.01.2027, «каша»: зритель должен понять кадр за секунду без звука
    BB=E.get("board", [])
    if len(BB) != len(L): bad.append(f"board: по одному кадру на реплику, есть {len(BB)} из {len(L)}")
    for i, b in enumerate(BB):
        n1=len(re.findall(r"\w+", b.get("one", "")))
        if not 1 <= n1 <= 6: bad.append(f"board[{i}].one: одна мысль кадра, 1–6 слов («корабли легли»)")
        if len(b.get("show", "")) > 260: bad.append(f"board[{i}].show длинный ({len(b['show'])}): в кадре слишком много, оставь одно действие")
if ep >= "ep055":
    H = E.get("hook", {})
    for k, why in {"context": "о чём ролик, с первых слов", "lean": "деталь, из-за которой хочется дальше", "snap": "слово, которое ломает ожидание, до 4-й секунды"}.items():
        if not H.get(k): bad.append(f"hook.{k}: нет ({why})")
    if not E.get("question"): bad.append("question: один главный вопрос зрителя, ответ только в последней трети")
    if len(E.get("rehooks", [])) < 3: bad.append("rehooks: минимум 3 места (номера реплик), где вопрос становится острее")
if ep >= "ep055": # 01.01.2027: bible/STORY.md, история с чувством, а не урок
    if n > 90: bad.append(f"слов {n}: не больше 90, покажи вместо того, чтобы говорить")
    if any(len(words(x)) > 12 for x in L): bad.append("есть реплика длиннее 12 слов")
    FE = E.get("feel", {})
    for k, why in {"mute": "что понятно без звука, одной фразой", "care": "кого жалко или за кого страшно", "mad_act": "безумный поступок в нулевом кадре", "clue": "улика, которую видно в первые 5 секунд", "silence": "где музыка замолкает", "last_image": "последний кадр, придуманный первым", "danger": "какая беда приходит"}.items():
        if not FE.get(k): bad.append(f"feel.{k}: нет ({why})")
    GR = E.get("growth", {})
    for k, why in {"fork": "спор на выбор из двух для комментариев", "rewatch": "улика, которую заметят со второго раза", "share": "кому это отправят и почему", "next": "ниточка в следующую серию", "line": "фраза, которую повторят"}.items():
        if not GR.get(k): bad.append(f"growth.{k}: нет ({why})")
    if GR.get("fork") and not ("?" in GR["fork"] and " or " in GR["fork"].lower()): bad.append("growth.fork: нужен вопрос с выбором, например «Omar: hero or thief?»")
    if GR.get("line") and len(words(GR["line"])) > 7: bad.append("growth.line: до 7 слов")
    if re.search(r"subscrib|hit (the )?like|like (this|and)", " ".join(L).lower()): bad.append("просьба подписаться голосом: убрать")
    for f in sorted(glob.glob("episodes/ep*.json")):
        if "ep055" <= f[9:14] < ep and FE.get("danger") and json.load(open(f)).get("feel", {}).get("danger") == FE["danger"]: bad.append(f"та же беда, что в {f[9:14]}: YouTube не платит за одинаковые истории")
    cut = int(len(L) * .66)
    if any(re.search(r"\d|hundred|thousand|million|percent", x.lower()) for x in L[:cut]): bad.append("цифра до последней трети: это урок. Сначала история")
    if not any(o["s"] == "lib:why_ask" for o in E.get("sfx", [])) or not any(o["s"] == "lib:why_answer" for o in E.get("sfx", [])): bad.append("нет звуковой подписи канала: lib:why_ask в начале и lib:why_answer на разгадке")
snd = json.load(open("cinema/lib/snd/index.json"))
for o in E.get("sfx", []):
    if o["s"].startswith("lib:") and o["s"][4:] not in snd: bad.append(f"нет такого звука: {o['s']}")
    if not 0 <= o["line"] < len(L): bad.append(f"звук на несуществующей реплике: {o}")
if re.search(r"^\W*(how .* (work|works|made)|the science|the truth|everything about)", E["title"].lower()): bad.append("название-урок: такие у лидеров собирают в 30–100 раз меньше")
try:
    F = json.load(open(f"scout/fresh/{ep}.json"))
    if F["verdict"] == "заезжено": bad.append(f"тему уже сняли многие: {F['same']} похожих, середина {F['median']:.0f} просмотров")
    elif F.get("idea", 0) >= 12: warn.append(f"саму идею снимали многие ({F['idea']} шт., середина {F['idea_median']:.0f}): держись на своём сюжете, в первом кадре герой и его цель")
except FileNotFoundError:
    if ep >= "ep052": warn.append(f"запусти сторожа тем: fresh.yml, eps={ep}")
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
