#!/usr/bin/env python3
"""Критик канала «You and Samsa»: не пускает слабое и опасное для монетизации. python ch2/tools/critic.py p001  -> 0 пускаю, 1 нет"""
import json,sys,os,re,glob,difflib
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../episodes");ep=sys.argv[1];S=json.load(open(f"{R}/{ep}/story.json"));M=json.load(open(f"{R}/{ep}/meta.json"));B=S["beats"];bad=[];warn=[]
txt=" ".join(b[1] for b in B);w=len(re.findall(r"[\w']+",txt));low=txt.lower()
if not 1300<=w<=2300:bad.append(f"слов {w}, нужно 1300–2300 (8–13 минут: реклама в середине видео с 8-й минуты)")
f=B[0][1].lower()
if not re.search(r"\byou\b",f):bad.append("первая фраза не про зрителя (you)")
if len(B[0][1].split())>16:bad.append("первая фраза длиннее 16 слов")
if re.search(r"welcome|hey guys|in this video|today we",low):bad.append("вступление «привет, сегодня мы…» запрещено")
ch=[b[0] for b in B if b[0] and b[0]!="cold"]
if not 6<=len(ch)<=14:bad.append(f"глав {len(ch)}, нужно 6–14")
for k in("title","hook","question","clue","twist","description","tags","pinned","sources","thumb_text","set","short"):
    if not M.get(k):bad.append("нет поля "+k)
if "Samsa" not in txt:bad.append("в истории нет Самсы")
if len(M["title"])>70:bad.append("название длиннее 70 знаков")
if len(M.get("sources",[]))<6:bad.append("источников меньше 6")
if any(not u[1].startswith("https://") for u in M["sources"]):bad.append("источник без https")
if M.get("made_for_kids"):bad.append("канал не детский")
if M.get("realistic_ai"):warn.append("реалистичная сцена: при загрузке нужна метка об ИИ")
BAN=r"\b(suicide|kill yourself|trump|biden|putin|allah|jesus|nude|sexy|cocaine|heroin|casino|bet now|disney|marvel|pokemon|minecraft|roblox|fortnite|spider-?man|mickey)\b"
x=re.findall(BAN,low+" "+M["title"].lower()+" "+M["description"].lower())
if x:bad.append(f"запрещённые темы или чужие бренды: {set(x)}")
if re.search(r"[—–]",txt):warn.append("длинные тире в речи: голос читает их плохо")
lens=[len(b[1].split()) for b in B]
if max(lens)>46:warn.append(f"есть реплика на {max(lens)} слов, разбить")
sh=f"{R}/{ep}/short.json"
if not os.path.exists(sh):bad.append("нет отдельной истории для Short (short.json)")
else:
    sw=len(re.findall(r"[\w']+"," ".join(b[1] for b in json.load(open(sh))["beats"])))
    if sw>90:bad.append(f"Short: {sw} слов, можно до 90")
mus=[b[2]["m"] for b in B if b[2].get("m")]
if len({x for x in mus if x!="off"})<4:bad.append("музыкальных тем меньше четырёх")
if mus.count("off")<3:bad.append("настоящих тишин меньше трёх")
if not any("big1" in b[2] for b in B):bad.append("нет одного самого сильного удара (big1)")
if not B[0][2].get("shake"):warn.append("первый кадр спокойный: беда должна уже идти")
cams=[(b[2].get("cams") or [b[2].get("cam")])[0] for b in B];rep=max(cams.count(c) for c in set(cams))
if rep>len(B)*.16:warn.append(f"один ракурс {rep} раз")
if sum(c==d for c,d in zip(cams,cams[1:]))>3:warn.append("одинаковые ракурсы подряд")
for p in sorted(glob.glob(R+"/*/story.json")):
    q=os.path.basename(os.path.dirname(p))
    if q>=ep:continue
    o=json.load(open(p));om=json.load(open(f"{R}/{q}/meta.json"))
    if om.get("set")==M["set"]:bad.append(f"та же сцена, что в {q}: YouTube не платит за шаблон")
    t2=" ".join(b[1] for b in o["beats"]);s=difflib.SequenceMatcher(None,txt[:4000],t2[:4000]).ratio()
    if s>.45:bad.append(f"текст похож на {q} ({s:.2f})")
    g=lambda t:{" ".join(t.split()[i:i+6]) for i in range(len(t.split())-5)};c=g(low)&g(t2.lower())
    if len(c)>4:bad.append(f"повторяет фразы из {q}: {list(c)[:3]}")
    if difflib.SequenceMatcher(None,M["twist"].lower(),om["twist"].lower()).ratio()>.7:bad.append(f"развязка как в {q}")
print(f"{ep}: слов {w}, глав {len(ch)}, реплик {len(B)}, источников {len(M['sources'])}");[print("НЕЛЬЗЯ",b) for b in bad];[print("смотреть",b) for b in warn];print("ИТОГ:","не пускаю" if bad else "пускаю");sys.exit(bool(bad))
