# episode + voice -> timeline.hpp, captions.ass, audio plan
import json,sys,wave,numpy as np,subprocess,os
ep,aud,out=sys.argv[1],sys.argv[2],sys.argv[3]
E=json.load(open(ep));T=json.load(open(f"{aud}/timings.json"));W=json.load(open(f"{aud}/words.json"))
FPS=30;gap=E.get("pause",{});base=E.get("gap",4)/30
t=E.get("lead",.12);S=[]
for i,d in enumerate(T):
    S.append(round(t,3)); t+=d+float(gap.get(str(i),base))
tail=E.get("tail",.5);total=t+tail;NF=int(total*FPS)
env=np.zeros(NF)
for i,d in enumerate(T):
    raw=subprocess.check_output(["ffmpeg","-loglevel","error","-i",f"{aud}/{i}.wav","-ac","1","-ar","16000","-f","f32le","-"])
    a=np.frombuffer(raw,np.float32);n=16000//FPS
    r=np.array([np.sqrt((a[k*n:(k+1)*n]**2).mean()) for k in range(len(a)//n)]);r=r/(np.percentile(r,95)+1e-6)
    for k,v in enumerate(r):
        f=int(S[i]*FPS)+k
        if f<NF: env[f]=min(1,max(0,(v-.12)*1.05))**.8
os.makedirs(out,exist_ok=True)
ar=lambda x:",".join(f"{v:.3f}f" for v in x)
open(f"{out}/timeline.hpp","w").write(f"""#pragma once
constexpr int FPS={FPS},NL={len(T)},NF={NF};
constexpr float START[]={{{ar(S)}}},DUR[]={{{ar(T)}}};
constexpr int WHO[]={{{",".join("1" if l["who"]=="omar" else "0" for l in E["lines"])}}};
constexpr float ENV[]={{{ar(env)}}};
""")
# captions: short phrases, the spoken word lights up
def ts(x): x=max(0,x);return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
ev=[];col={"mustafa":"&H002BD4FF&","omar":"&H002BD4FF&"}
for i,l in enumerate(E["lines"]):
    true=l["text"].split();w=W[i]
    if len(w)!=len(true): # fall back to even timing by length, text always from the script
        n=[len(x)+2 for x in true];c=np.cumsum([0]+n)/sum(n)*T[i];w=[[x,c[k],c[k+1]] for k,x in enumerate(true)]
    w=[[true[k],w[k][1],w[k][2]] for k in range(len(true))]
    ph=[];cur=[]
    for x in w:
        cur.append(x)
        if len(cur)==3 or x[0][-1] in ".!?,": ph.append(cur);cur=[]
    if cur: ph.append(cur)
    for a,p in enumerate(ph):
        end=min(ph[a+1][0][1] if a+1<len(ph) else T[i]+.08,p[-1][2]+.35)
        for k,x in enumerate(p):
            e=p[k+1][1] if k+1<len(p) else end
            s=x[1] if k else p[0][1]
            if e<=s: continue
            txt=" ".join((f"{{\\c{col[l['who']]}}}{y[0].upper()}{{\\r}}" if q==k else y[0].upper()) for q,y in enumerate(p))
            pop="{\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}" if k==0 else ""
            ev.append(f"Dialogue: 0,{ts(S[i]+s)},{ts(S[i]+e)},C,,0,0,0,,{pop}{txt}")
for o in E.get("overlays",[]):
    s=S[o["line"]]+o.get("at",0)*T[o["line"]];e=S[o["line"]]+o.get("to",1)*T[o["line"]]+o.get("hold",0)
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},{o.get('style','B')},,0,0,0,,{{\\pos({o['x']},{o['y']})\\fad(80,80)\\fscx60\\fscy60\\t(0,130,\\fscx106\\fscy106)\\t(130,200,\\fscx100\\fscy100)}}{o['text']}")
open(f"{out}/captions.ass","w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Poppins,66,&H00FFFFFF,&H00FFFFFF,&H00180F14,&H90000000,-1,0,0,0,100,100,0,0,1,4,2,2,90,90,470,1
Style: B,Poppins,60,&H00FFFFFF,&H00FFFFFF,&H00180F14,&H80000000,-1,0,0,0,100,100,1,0,1,4,2,5,40,40,40,1

Style: N,Poppins,150,&H002BD4FF,&H00FFFFFF,&H00180F14,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(ev)+"\n")
json.dump({"start":S,"dur":T,"total":total,"nf":NF},open(f"{out}/plan.json","w"))
print("frames",NF,"sec",round(total,1))
