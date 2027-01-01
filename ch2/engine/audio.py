"""Звук серии по сюжету. python audio.py ep [story.json] -> episodes/ep/mix.wav (или short-mix.wav)
Читает реплики: m = тема с этого места ("off" = тишина), sfx = [звук, момент 0..1, громкость, сдвиг], big1 = самый сильный удар."""
import json,sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));ep=sys.argv[1];F=sys.argv[2] if len(sys.argv)>2 else "story.json";K=F[:-5];D=f"{H}/../episodes/{ep}"
S=json.load(open(f"{D}/{F}"));T=json.load(open(D+("/timing.json" if K=="story" else f"/{K}-timing.json")));B=S["beats"];TB=T["beats"];W=f"{D}/vo/{K}"
json.dump(dict(start=[b["t"] for b in TB],dur=[b["d"] for b in TB],total=T["total"]),open(W+"/plan.json","w"))
V=dict(chase=1.15,tension=1.0,sneaky=.85,comic=.85,sad=.8,warm=.9,wonder=.95,heist=.95,epic=1.2)
E=dict(sfx=[],score=[],silence=[],space=[],under=13)
MU={};cur=None;E["vgain"]=[]
for c,t,o in B: # тихие места говорим тише, беду громче: фильм дышит
    cur=o.get("m",cur);E["vgain"].append((-4.5 if o.get("sp",1)<1 else 0)+(-1.5 if cur in("sad","off","warm") else 0)+(1.5 if o.get("shake",0)>=1 else 0))
for i,(c,t,o) in enumerate(B):
    for x in o.get("sfx",[]):
        q=dict(s="lib:"+x[0],line=i,at=x[1],v=x[2],plus=x[3] if len(x)>3 else 0)
        if x[0] in("wind","rain","drone","hum","ticking","typing","bubbles","motor","rattle","tension"):q["dur"]=round(max(1.2,(TB[i]["e"]-TB[i]["t"])*(1-x[1])),2)
        if x[0].startswith("samsa_"):q["start"]=True
        E["sfx"].append(q)
    if "m" in o:
        if o["m"]=="off":E["score"].append(dict(m=None,line=i,plus=-o.get("pre",0)-.05))
        else:
            k=o["m"];a=o.get("mfrom",MU.get(k,0));E["score"].append({"m":k,"line":i,"plus":-.1 if i else 0,"from":a,"v":V.get(k,1),"fade":.15 if i else .01});MU[k]=(a+14)%28   # каждый раз с нового места темы
    if "big1" in o:E["biggest"]=dict(line=i,at=o["big1"],v=3.0,riser=False)
    if o.get("dark"):E["silence"].append(dict(line=i,at=.15,dur=round(o["dur"]*.8,2)))
    if o.get("bigend"):E["silence"].append(dict(line=i,at=1,plus=.15,dur=1.1))
# воздух за стеклом: внизу ветер, выше тише, в космосе только гул кабины
a=0
while a<len(B):
    z=lambda i:"wind" if B[i][2]["alt"][0]<14 and not(B[i][2].get("flash") or B[i][2].get("flash0")) else "hum";b=a
    while b+1<len(B) and z(b+1)==z(a) and TB[b+1]["e"]-TB[a]["t"]<24:b+=1
    E["sfx"].append(dict(s="lib:"+z(a),line=a,plus=-.1,at=0,v=.16 if z(a)=="wind" else .07,dur=round(TB[b]["e"]-TB[a]["t"]+.1,2)));a=b+1
E["space"]=[dict(line=0,to=3,r="hall")] if K=="story" else []
json.dump(E,open(W+"/episode.json","w"));out=D+("/mix.wav" if K=="story" else f"/{K}-mix.wav")
subprocess.run([sys.executable,H+"/mix.py",W+"/episode.json",W,W,out],check=True)
r=subprocess.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128","-f","null","-"],capture_output=True).stderr.decode().split("Summary")[1];print("разброс громкости LRA",r.split("LRA:")[1].split()[0],"| темы:",len({x["m"] for x in E["score"] if x["m"]}),"| тишин:",sum(x["m"] is None for x in E["score"]))
