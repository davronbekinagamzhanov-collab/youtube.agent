import json,re,base64,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
N=json.load(open(__import__("os").environ.get("Q","research/queries.json")))
def post(q,a):
    b=dict(context=dict(client=dict(clientName="WEB",clientVersion="2.20261215.01.00",hl="en",gl="US")),query=q,params=base64.b64encode(bytes(a)).decode())
    r=urllib.request.Request("https://www.youtube.com/youtubei/v1/search?prettyPrint=false",json.dumps(b).encode(),{"content-type":"application/json","user-agent":"Mozilla/5.0"})
    for k in range(3):
        try:return urllib.request.urlopen(r,timeout=30).read().decode()
        except Exception as e:time.sleep(3);err=e
    print("fail",q,err);return ""
def job(j):
    k,q,s,a=j;t=post(q,a);time.sleep(.5)
    i=re.findall(r'shorts-shelf-item-([\w-]{11})',t) if s=="sh" else re.findall(r'"videoRenderer":\{"videoId":"([\w-]{11})"',t)
    return k,dict(q=q,s=s,ids=list(dict.fromkeys(i)))
J=[(k,q,s,a) for k in N for q in N[k] for s,a in((3,[8,3,18,6,8,4,16,1,24,3]),(3,[8,3,18,6,8,5,16,1,24,3]),(0,[18,6,8,5,16,1,24,3]),("sh",[18,2,16,9]),("sh",[18,4,8,5,16,9]))]
R={}
with ThreadPoolExecutor(3) as e:
    for k,g in e.map(job,J):R.setdefault(k,[]).append(g)
json.dump(R,open("research/ids.json","w"));print("всего",sum(len(g["ids"]) for l in R.values() for g in l),"пустых",sum(not g["ids"] for l in R.values() for g in l),"из",len(J))
