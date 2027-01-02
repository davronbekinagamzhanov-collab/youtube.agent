"""OpenGameArt: берёт звук только если на странице лицензия CC0 и нет других. python tools/oga_fetch.py страница [шаблон имени] ..."""
import sys,re,os,html,urllib.request,urllib.parse
UA={"User-Agent":"youtube-agent/1.0 (github.com/davronbekinagamzhanov-collab/youtube.agent)"};O="/tmp/oga";os.makedirs(O,exist_ok=True)
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
for a in sys.argv[1:]:
    slug,pat=(a.split("=")+[""])[:2]
    try:t=g("https://opengameart.org/content/"+slug).decode("utf8","ignore")
    except Exception as e:print("нет страницы",slug,e);continue
    L=set(re.findall(r"license-name'?\"?>([^<]+)<",t)) or set(re.findall(r"License\(s\):.{0,400}?(CC0|CC-BY[^<]*|GPL[^<]*|OGA-BY[^<]*)<",t,re.S))
    print(slug,"лицензии:",L)
    if L!={"CC0"}:print("  пропуск");continue
    for u in sorted(set(re.findall(r'href="(https?://opengameart\.org/sites/default/files/[^"]+\.(?:wav|ogg|mp3|flac))"',t))):
        n=urllib.parse.unquote(u.split("/")[-1])
        if pat and not re.search(pat,n,re.I):continue
        open(f"{O}/{slug}__{re.sub('[^A-Za-z0-9.]','_',n)}","wb").write(g(html.unescape(u)));print("  взял",n)
