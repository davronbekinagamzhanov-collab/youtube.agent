"""Картины в общественном достоянии с Wikimedia Commons. Берёт только файлы с пометкой Public domain / CC0. Пишет ch3/art/*.jpg и SOURCES.json"""
import json,os,re,time,urllib.parse,urllib.request
os.makedirs("ch3/art",exist_ok=True)
UA={"User-Agent":"youtube-agent-art/1.0 (https://github.com/davronbekinagamzhanov-collab/youtube.agent)"}
W=json.load(open("ch3/art_list.json"));A="https://commons.wikimedia.org/w/api.php?";S=json.load(open("ch3/art/SOURCES.json")) if os.path.exists("ch3/art/SOURCES.json") else {}
def api(**p):
    p.update(format="json",action="query")
    for n in range(5):
        r=json.load(urllib.request.urlopen(urllib.request.Request(A+urllib.parse.urlencode(p),headers=UA),timeout=40))
        if r.get("query",{}).get("pages"):return r
        print("пусто",str(r)[:200]);time.sleep(4+4*n)
    return r
for k,q in W.items():
    if k in S:continue
    time.sleep(1.5)
    try:
        r=api(generator="search",gsrsearch=q+" filetype:bitmap",gsrnamespace=6,gsrlimit=8,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=1800)
        for p in sorted(r.get("query",{}).get("pages",{}).values(),key=lambda p:p["index"]):
            i=p["imageinfo"][0];m=i["extmetadata"];lic=m.get("LicenseShortName",{}).get("value","");t=p["title"]
            print(k,"|",t,"|",lic,i["width"],i["height"])
            if not re.search("public domain|cc0|pd",lic,re.I) or min(i["width"],i["height"])<700 or re.search("frame|detail|meme|parod",t,re.I):continue
            u=i.get("thumburl") or i["url"];open(f"ch3/art/{k}.jpg","wb").write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read());S[k]=dict(title=t,license=lic,page=i["descriptionurl"],artist=re.sub("<[^>]+>","",m.get("Artist",{}).get("value",""))[:120]);break
    except Exception as e:print("fail",k,e)
json.dump(S,open("ch3/art/SOURCES.json","w"),ensure_ascii=False,indent=1)
