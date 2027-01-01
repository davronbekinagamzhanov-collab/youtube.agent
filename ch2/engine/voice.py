"""Голос серии: Kokoro (Apache-2.0), бесплатно, на процессоре. python voice.py ep -> episodes/ep/vo/*.wav + timing.json"""
import json,sys,os,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
ep=sys.argv[1];D=f"{os.path.dirname(os.path.abspath(__file__))}/../episodes/{ep}";S=json.load(open(D+"/story.json"));M=os.environ.get("KOKORO","/home/claude/vo")
k=Kokoro(M+"/kokoro.onnx",M+"/voices.bin");SR=24000;os.makedirs(D+"/vo",exist_ok=True);t=0.25;T=[];track=[np.zeros(int(.25*SR),np.float32)]
v=S["voice"]
SAY={"Samsa":"Sahmsa","LeBlanc":"Luh Blonk","Eustace":"Yoostiss"}
for i,(ch,text,o) in enumerate(S["beats"]):
    say=text
    for a,b in SAY.items(): say=say.replace(a,b)
    a,_=k.create(say,voice=v,speed=S["speed"],lang="en-us");e=np.abs(a);idx=np.where(e>.006)[0];a=a[max(0,idx[0]-480):idx[-1]+1200]
    n=int(.02*SR);a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
    gap=.28+o.get("gap",0)+(.45 if i+1<len(S["beats"]) and S["beats"][i+1][0] not in("","cold") else 0)
    d=len(a)/SR;T.append(dict(t=round(t,3),d=round(d,3),e=round(t+d+gap,3)));track+=[a.astype(np.float32),np.zeros(int(gap*SR),np.float32)];t+=d+gap
x=np.concatenate(track);sf.write(D+"/vo/voice.wav",x,SR);json.dump(dict(total=round(len(x)/SR,3),beats=T),open(D+"/timing.json","w"));print(len(T),"реплик",round(len(x)/SR/60,2),"мин")
