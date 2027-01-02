"""Мониторинг ниш 2: берёт id из research/ids.json (собраны обычным поиском, квоту search не тратим),
дописывает видео и каналы, а для молодых каналов смотрит ВСЕ их ролики: успех повторяется или был один раз?"""
from concurrent.futures import ThreadPoolExecutor
import json,os,re,statistics as st,sys,urllib.parse,urllib.request,datetime as dt
OUT=os.environ.get("OUT","niches2")
KEY=(os.environ.get("YT_API_KEY") or "").strip() or sys.exit("нет ключа");calls=0
def get(path,**p):
    global calls;calls+=1;p["key"]=KEY
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/"+path+"?"+urllib.parse.urlencode(p),timeout=30) as r:return json.load(r)
def sec(x):
    m=re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",x or "");return sum(int(a or 0)*b for a,b in zip(m.groups(),(86400,3600,60,1))) if m else 0
now=dt.datetime.now(dt.timezone.utc);age=lambda s:(now-dt.datetime.fromisoformat(s.replace("Z","+00:00"))).days
ids=json.load(open("research/ids.json"));allid=list(dict.fromkeys(i for k in ids for g in ids[k] for i in g["ids"]))
V={};C={}
def vids(l):
    l=[x for x in l if x not in V]
    with ThreadPoolExecutor(8) as e:parts=list(e.map(lambda i:get("videos",part="snippet,statistics,contentDetails",id=",".join(l[i:i+50])).get("items",[]),range(0,len(l),50)))
    for p in parts:
        for v in p:
            s=v["snippet"];V[v["id"]]=dict(id=v["id"],t=s["title"],cid=s["channelId"],ch=s["channelTitle"],lang=s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "",age=age(s["publishedAt"]),v=int(v["statistics"].get("viewCount",0)),l=int(v["statistics"].get("likeCount",0)),d=sec(v["contentDetails"].get("duration")))
vids(allid)
c=list({v["cid"] for v in V.values()})
with ThreadPoolExecutor(8) as e:parts=list(e.map(lambda i:get("channels",part="snippet,statistics,contentDetails",id=",".join(c[i:i+50])).get("items",[]),range(0,len(c),50)))
for p in parts:
    for x in p:
        C[x["id"]]=dict(ch=x["snippet"]["title"],country=x["snippet"].get("country",""),age=age(x["snippet"]["publishedAt"]),sub=int(x["statistics"].get("subscriberCount",0) or 0),n=int(x["statistics"].get("videoCount",0)),views=int(x["statistics"].get("viewCount",0)),up=x["contentDetails"]["relatedPlaylists"].get("uploads"))
en=lambda v:(v["lang"] or "en").startswith("en") and sum(a.isascii() for a in v["t"])/max(1,len(v["t"]))>.9
# канал "молодой": создан < 15 месяцев назад ИЛИ старый, но не больше 60 роликов
young=[k for k,x in C.items() if x["up"] and x["n"]>=4 and (x["age"]<450 and x["n"]<=300)]
Y0=set(young);young=[k for k in young if C[k]["views"]/max(1,C[k]["n"])>=6000]  # остальным считать нечего: среднее и так мало
print("молодых",len(Y0),"смотрим",len(young),flush=True)
U={}
def ups(k):
    try:return k,[i["contentDetails"]["videoId"] for i in get("playlistItems",part="contentDetails",playlistId=C[k]["up"],maxResults=50).get("items",[])]
    except Exception:return k,[]
with ThreadPoolExecutor(8) as e:U=dict(e.map(ups,young))
vids([i for l in U.values() for i in l])
for k,l in U.items():
    L=[V[i] for i in l if i in V and V[i]["age"]>=7 and V[i]["d"]>=200]
    S=[V[i] for i in l if i in V and V[i]["age"]>=7 and V[i]["d"]<200]
    C[k].update(ln=len(L),lmed=int(st.median([x["v"] for x in L])) if L else 0,lmin=min([x["v"] for x in L],default=0),l10=round(100*sum(x["v"]>=1e4 for x in L)/max(1,len(L))),sn=len(S),smed=int(st.median([x["v"] for x in S])) if S else 0,ltop=[(x["v"],x["t"][:70],x["id"]) for x in sorted(L,key=lambda x:-x["v"])[:4]])
out=[]
for k,gs in ids.items():
    if k=="err":continue
    T={i for g in gs if g["s"]==3 for i in g["ids"]};O={i for g in gs if g["s"]==0 for i in g["ids"]};Z={i for g in gs if g["s"]=="sh" for i in g["ids"]}
    F=lambda s:[V[i] for i in s if i in V and en(V[i]) and V[i]["age"]>=7 and C.get(V[i]["cid"])]
    T,O,Z=F(T),F(O),F(Z);zs=[v for v in Z if C[v["cid"]]["sub"]<50000];sm=[v for v in O if C[v["cid"]]["sub"]<50000]
    yc={v["cid"] for v in T+O if v["cid"] in U and C[v["cid"]].get("ln",0)>=4}
    y0={v["cid"] for v in T+O if v["cid"] in Y0}
    good=sorted([x for x in yc if C[x]["lmed"]>=10000],key=lambda x:-C[x]["lmed"])
    out.append(dict(zn=len(zs),zmed=int(st.median([v["v"] for v in zs])) if zs else 0,z100=round(100*sum(v["v"]>=1e5 for v in zs)/max(1,len(zs))),z1m=round(100*sum(v["v"]>=1e6 for v in zs)/max(1,len(zs))),ztop=[(v["v"],v["t"][:80],v["ch"],v["id"]) for v in sorted(zs,key=lambda v:-v["v"])[:6]],n=k,q=[g["q"] for g in gs][::3],top=len(T),m1=sum(v["v"]>=1e6 for v in T),small=len(sm),smed=int(st.median([v["v"] for v in sm])) if sm else 0,s10=round(100*sum(v["v"]>=1e4 for v in sm)/max(1,len(sm))),s100=round(100*sum(v["v"]>=1e5 for v in sm)/max(1,len(sm))),young=len(y0),good=len(good),chs=[dict(C[x],id=x) for x in good[:10]]))
out.sort(key=lambda x:-x["good"]);json.dump(out,open("research/"+OUT+".json","w"),ensure_ascii=False,indent=1)
with open("research/"+OUT+".md","w") as f:
    f.write(f"# Мониторинг ниш 2 ({now.date()}), длинные 4-20 мин, английский\nвидео {len(V)}, каналов {len(C)}, вызовов API {calls}\n\n| ниша | ≥1млн (топ) | малые: медиана | малые ≥10к % | ≥100к % | молодых каналов (4+ длинных) | из них медиана ≥10к | Shorts малых: медиана | Shorts ≥100к % | ≥1млн % |\n|---|---|---|---|---|---|---|---|---|---|\n")
    for o in out:f.write(f"| {o['n']} | {o['m1']}/{o['top']} | {o['smed']:,} ({o['small']}) | {o['s10']} | {o['s100']} | {o['young']} | {o['good']} | {o['zmed']:,} ({o['zn']}) | {o['z100']} | {o['z1m']} |\n")
    for o in out:
        f.write(f"\n## {o['n']}\n")
        for c in o["chs"][:7]:f.write(f"- **{c['ch']}** {c['country']} {c['age']} дн, {c['n']} рол., {c['sub']:,} подп., {c['views']:,} всего; длинных {c['ln']}, медиана {c['lmed']:,}, худший {c['lmin']:,}, ≥10к {c['l10']}%; https://youtube.com/channel/{c['id']}\n"+"".join(f"  - {v:,} {t} {i}\n" for v,t,i in c["ltop"][:3]))
