"""Старые фильмы из archive.org, только с отметкой Public Domain. python ch4/fetch_film.py find | sheet ID ..."""
import json,sys,os,subprocess,urllib.request,urllib.parse
def J(u):
    for _ in range(4):
        try:return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"ch4"}),timeout=60))
        except Exception as e:print(e)
    return {}
O="ch4/films";os.makedirs(O,exist_ok=True)
def one(i):
    m=J(f"https://archive.org/metadata/{i}");d=m.get("metadata",{});f=[x for x in m.get("files",[]) if x["name"].lower().endswith(".mp4")]
    f.sort(key=lambda x:-int(x.get("size",0)));return dict(id=i,title=d.get("title"),year=d.get("date") or d.get("year"),lic=d.get("licenseurl"),rights=d.get("rights"),coll=d.get("collection"),sponsor=d.get("sponsor"),creator=d.get("creator"),desc=str(d.get("description"))[:300],mp4=[(x["name"],x.get("size"),x.get("width"),x.get("height"),x.get("length")) for x in f[:3]])
if sys.argv[1]=="find":
    R={}
    for q in ["shy guy","are you popular","feeling left out","habit patterns","the snob 1958","act your age","how to say no","the outsider 1951","mr b natural","control your emotions","understand your emotions","self-conscious guy","the other fellow's feelings","facing reality","don't be afraid","overcoming fear","social courtesy","how friendly are you","office etiquette","the procrastinator","telephone courtesy","age of turmoil","the lonely night","friendship begins at home","the bully 1951","other people's property","overcoming worry","developing friendships","personality and emotions","the show-off 1954"]:
        u="https://archive.org/advancedsearch.php?"+urllib.parse.urlencode([("q",f'title:({q}) AND collection:(prelinger) AND mediatype:movies'),("rows",3),("output","json")]+[("fl[]",x) for x in("identifier","title","year","downloads")])
        for x in J(u).get("response",{}).get("docs",[]):R.setdefault(x["identifier"],x)
    L=[one(i) for i in R];json.dump(L,open(O+"/list.json","w"),indent=1)
elif sys.argv[1]=="frames": # frames ID 90-100 138-146 : полные кадры раз в секунду
    i=sys.argv[2];m=one(i);f=sorted([x for x in m['mp4'] if str(x[2])!='320'] or m['mp4'],key=lambda x:int(x[1]))[0];t='/tmp/x.mp4';subprocess.run(['curl','-sL','--retry','3','-o',t,f'https://archive.org/download/{i}/'+urllib.parse.quote(f[0])]);os.makedirs(f'{O}/{i}',exist_ok=True)
    for r in sys.argv[3:]:
        a,b=map(int,r.split('-'));subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(a),'-i',t,'-t',str(b-a),'-vf','fps=1','-q:v','2','-start_number',str(a),f'{O}/{i}/%04d.jpg'])
else:
    from concurrent.futures import ThreadPoolExecutor
    def go(i): # скачать самый лёгкий mp4, потом быстро вырезать 60 кадров
        m=one(i);f=sorted(m["mp4"],key=lambda x:int(x[1]))[0];t=f"/tmp/{i}.mp4"
        r=subprocess.run(["curl","-sL","--retry","3","--max-time","900","-o",t,f"https://archive.org/download/{i}/"+urllib.parse.quote(f[0])]);L=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",t],capture_output=True,text=True).stdout or 0);print(i,r.returncode,os.path.getsize(t),L,flush=True)
        if L:subprocess.run(["ffmpeg","-y","-loglevel","error","-i",t,"-vf",f"fps={60/L:.5f},scale=320:-2,tile=10x6","-frames:v","1","-q:v","4",f"{O}/{i}.jpg"]);json.dump(m,open(f"{O}/{i}.json","w"),indent=1)
    list(ThreadPoolExecutor(6).map(go,sys.argv[2:]))
