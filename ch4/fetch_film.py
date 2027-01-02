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
else:
    for i in sys.argv[2:]:
        m=one(i);n,_,_,_,ln=m["mp4"][0];u=f"https://archive.org/download/{i}/"+urllib.parse.quote(n);L=float(ln or 600) if ":" not in str(ln) else 600
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",u,"-vf",f"fps={60/L:.5f},scale=320:-1,tile=10x6","-frames:v","1","-q:v","5",f"{O}/{i}.jpg"]);json.dump(m,open(f"{O}/{i}.json","w"),indent=1);print(i,m["title"],m["lic"])
