"""Ниши НЕ мультяшные (02.01.2027): сравнить честно. Длинные 4-20 мин и Shorts, 120 дней, каналы до 100 тыс.
Честность: берём две выдачи на запрос, по просмотрам и ПО СВЕЖЕСТИ (date). Вторая показывает обычную судьбу ролика, а не только победителей.
Пишет ch3/niches-ДАТА.md и .json"""
import json,os,statistics as st,sys,urllib.parse,urllib.request,datetime as dt
KEY=(os.environ.get("YT_API_KEY") or "").strip()
if not KEY: sys.exit("Нет YT_API_KEY")
N={"Живые картины и портреты (история говорит)":["talking historical painting","queen henry viii talking portrait history","medieval painting animated funny"],
"Странные факты истории":["weird history facts","strange medieval law"],
"День обычного человека в прошлом":["life in medieval times as a peasant","what life was like in ancient rome"],
"Великие кражи и обманы":["greatest heist story","con man sold true story"],
"Катастрофы и ошибки инженеров":["engineering disaster explained","worst design mistake history"],
"Истории вещей (кто придумал)":["weird origin of everyday things","why do we history of"],
"Карты и страны":["weird border explained","geography map explained"],
"Бизнес-истории":["how company went bankrupt story","rise and fall of brand"],
"Тайны океана и мест":["abandoned place mystery","deep sea mystery explained"],
"Психология поведения":["psychology of people who","why your brain does"],
"Искусство: что скрыто в картине":["hidden details in famous painting","painting explained dark secret"],
"Мифы и легенды":["greek mythology story","dark folklore story"]}
def get(path,**p):
    p["key"]=KEY
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/"+path+"?"+urllib.parse.urlencode(p),timeout=30) as r:return json.load(r)
now=dt.datetime.now(dt.timezone.utc);F=lambda d:(now-dt.timedelta(days=d)).strftime("%Y-%m-%dT%H:%M:%SZ")
def sec(x):
    import re;m=re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",x);return sum(int(a or 0)*b for a,b in zip(m.groups(),(86400,3600,60,1)))
out=[]
for name,qs in N.items():
    for kind,dur in(("long","medium"),("short","short")):
        R={}
        for o in("viewCount","date"):
            ids=[]
            for q in(qs if o=="viewCount" else qs[:1]):
                try:r=get("search",part="id",q=q,type="video",videoDuration=dur,order=o,publishedAfter=F(120),publishedBefore=F(8),relevanceLanguage="en",regionCode="US",maxResults=50);ids+=[i["id"]["videoId"] for i in r.get("items",[])]
                except Exception as e:print("fail",q,o,getattr(e,"code",e))
            ids=list(dict.fromkeys(ids));V=[]
            for i in range(0,len(ids),50):V+=get("videos",part="snippet,statistics,contentDetails",id=",".join(ids[i:i+50])).get("items",[])
            C={};c=list({v["snippet"]["channelId"] for v in V})
            for i in range(0,len(c),50):
                for x in get("channels",part="snippet,statistics",id=",".join(c[i:i+50])).get("items",[]):C[x["id"]]=x
            L=[]
            for v in V:
                t=v["snippet"]["title"];ch=C.get(v["snippet"]["channelId"])
                if not ch or sum(a.isascii() for a in t)/max(1,len(t))<.9:continue
                d=sec(v["contentDetails"]["duration"]);sb=int(ch["statistics"].get("subscriberCount",0) or 0)
                if sb>100000 or (kind=="short" and d>180) or not str(v["snippet"].get("defaultAudioLanguage","en")).startswith("en"):continue
                L.append(dict(id=v["id"],t=t,ch=ch["snippet"]["title"],cid=ch["id"],sub=sb,n=int(ch["statistics"].get("videoCount",0)),born=ch["snippet"]["publishedAt"][:10],v=int(v["statistics"].get("viewCount",0) or 0),d=d,c=int(v["statistics"].get("commentCount",0) or 0)))
            R[o]=sorted(L,key=lambda x:-x["v"])
        y=F(365)[:10];T,D=R["viewCount"],R["date"];yg=[x for x in T if x["born"]>=y];md=lambda l:int(st.median([x["v"] for x in l])) if l else 0
        out.append(dict(niche=name,kind=kind,top_n=len(T),top_med=md(T),m100=sum(x["v"]>=1e5 for x in T),m1=sum(x["v"]>=1e6 for x in T),young=len(yg),young100=len({x["cid"] for x in yg if x["v"]>=1e5}),date_n=len(D),date_med=md(D),date10k=round(100*sum(x["v"]>=1e4 for x in D)/max(1,len(D))),top=T[:12]))
os.makedirs("ch3",exist_ok=True);day=now.date().isoformat();json.dump(out,open(f"ch3/niches-{day}.json","w"),ensure_ascii=False,indent=1)
with open(f"ch3/niches-{day}.md","w") as f:
    f.write("# Не мультяшные ниши ("+day+")\n\nКаналы до 100 тыс., 120 дней, старше недели. «Обычный» = выдача по дате, там видна судьба рядового ролика.\n")
    for k in("long","short"):
        f.write(f"\n## {k}\n| Ниша | Победители: медиана | ≥100 тыс. | ≥1 млн | Молодых каналов с 100 тыс.+ | Обычный ролик: медиана | Обычных ≥10 тыс., % |\n|---|---|---|---|---|---|---|\n")
        for r in sorted([r for r in out if r["kind"]==k],key=lambda r:-r["young100"]):f.write(f"| {r['niche']} | {r['top_med']:,} ({r['top_n']}) | {r['m100']} | {r['m1']} | {r['young100']} | {r['date_med']:,} ({r['date_n']}) | {r['date10k']} |\n")
    for r in out:
        f.write(f"\n### {r['niche']} / {r['kind']}\n"+"".join(f"- {x['v']:,} / {x['sub']:,} подп. / {x['n']} роликов / {x['d']} с / с {x['born']}: [{x['t'][:80]}](https://youtu.be/{x['id']}) {x['ch']}\n" for x in r["top"][:7]))
print(open(f"ch3/niches-{day}.md").read())
