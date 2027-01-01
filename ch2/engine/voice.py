"""Голос серии: Kokoro (Apache-2.0), бесплатно, на процессоре.
python voice.py ep [story.json] -> episodes/ep/vo/<имя>/N.wav + timing (timing.json или short-timing.json)
Реплика = [глава, текст, настройки]. Текст пустой: немой кадр длиной dur. sp = скорость, pre/gap = тишина до и после."""
import json,sys,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
ep=sys.argv[1];F=sys.argv[2] if len(sys.argv)>2 else "story.json";K=F[:-5]
D=f"{os.path.dirname(os.path.abspath(__file__))}/../episodes/{ep}";S=json.load(open(f"{D}/{F}"));M=os.environ.get("KOKORO","/home/claude/vo")
k=Kokoro(M+"/kokoro.onnx",M+"/voices.bin");SR=24000;W=f"{D}/vo/{K}";os.makedirs(W,exist_ok=True);t=S.get("lead",.2);T=[]
SAY={"Samsa":"Sahmsa","LeBlanc":"Luh Blonk","Eustace":"Yoostiss"}
for i,(ch,text,o) in enumerate(S["beats"]):
    t+=o.get("pre",0)
    if text:
        say=text
        for a,b in SAY.items(): say=say.replace(a,b)
        a,_=k.create(say,voice=S["voice"],speed=S["speed"]*o.get("sp",1),lang="en-us");e=np.abs(a);ix=np.where(e>.006)[0];a=a[max(0,ix[0]-480):ix[-1]+1200]
        n=int(.02*SR);a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n);d=len(a)/SR
    else: d=o["dur"];a=np.zeros(int(d*SR),np.float32)
    sf.write(f"{W}/{i}.wav",a.astype(np.float32),SR);gap=.24+o.get("gap",0)
    T.append(dict(t=round(t,3),d=round(d,3),e=round(t+d+gap,3)));t+=d+gap
json.dump(dict(total=round(t,3),beats=T),open(D+("/timing.json" if K=="story" else f"/{K}-timing.json"),"w"));print(len(T),"реплик",round(t/60,2),"мин")
