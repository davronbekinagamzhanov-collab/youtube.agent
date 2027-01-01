"""Звук серии: голос + звуки (CC0) + своя музыка (синтез, авторских прав нет) + воздух. python audio.py ep [t0 t1 out.wav]"""
import json,sys,os,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__));ep=sys.argv[1];D=f"{H}/../episodes/{ep}";S=json.load(open(D+"/story.json"));T=json.load(open(D+"/timing.json"));SR=48000;N=int(T["total"]*SR);rng=np.random.default_rng(5)
def load(p):
    r=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True);return np.frombuffer(r.stdout,np.float32).copy()
bp=lambda x,a,b:sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x);lp=lambda x,a:sosfilt(butter(2,a,"low",fs=SR,output="sos"),x);hp=lambda x,a:sosfilt(butter(2,a,"high",fs=SR,output="sos"),x)
voice=load(D+"/vo/voice.wav")[:N];voice=np.pad(voice,(0,N-len(voice)));voice=hp(voice,70)
# эффекты
fx=np.zeros((N,2),np.float32);lib=H+"/../../cinema/lib/snd/";prev=0
LV=dict(typing=.35,heart=.55,wind=.35,gust=.45,drone=.4,hum=.3,applause=.4,bubbles=.5,shimmer=.4,airrush=.45,rattle=.45,boom=.8,ding2=.6,wrong=.5,scratch=.5)
for i,(c,txt,o) in enumerate(S["beats"]):
    b=T["beats"][i];s=T["beats"][i-1]["e"]-.12 if i else 0
    for k,n in enumerate(o.get("sfx",[])):
        a=load(lib+n+".ogg");
        if not len(a):print("нет звука",n);continue
        a/=max(1e-6,np.abs(a).max());a=a[:int(4.5*SR)];f=min(len(a),int(.25*SR));a[-f:]*=np.linspace(1,0,f);t=s+k*.55+(.1 if n!="ding2" else 0)
        if o.get("pop"):t=s+1.13+k*.05
        if txt=="Ding." :t=b["t"]
        j=int(t*SR);m=min(len(a),N-j);pan=rng.uniform(-.35,.35);g=LV.get(n,.6)*.34;fx[j:j+m,0]+=a[:m]*g*(1-pan);fx[j:j+m,1]+=a[:m]*g*(1+pan)
# воздух снаружи: чем выше, тем тише и ниже; в космосе только гул кабины
n=rng.standard_normal(N).astype(np.float32);air=np.zeros(N,np.float32)
for i,(c,txt,o) in enumerate(S["beats"]):
    b=T["beats"][i];s=int((T["beats"][i-1]["e"]-.12 if i else 0)*SR);e=int(min(T["total"],b["e"]-.12)*SR);air[s:e]=np.exp(-o["alt"][0]/9)*.9+.06
air=lp(air,1.5);amb=bp(n,180,900)*air*.05+lp(n,110)*.05*(.4+.6*np.sin(np.arange(N)/SR*.7)**2)
# музыка: тёплые аккорды, щипок и бас, настроение по главам
BPM=88;st=60/BPM/2;CH={"cold":("C",1.0),"CLOUDS":("C",1.),"THE COUNTDOWN":("Am",.9),"THE CHEAT":("C",1.),"THE SEAL":("F",1.),"THE LINE":("Am",.75),"THE BLACK SKY":("F",.9),"SPACE":("C",.75),"THE REAL KILLER":("Am",.8),"FORTY ONE DAYS":("F",1.),"THE TOP":("C",.95)}
PR={"C":[[48,55,64,67,71],[45,52,60,64,67],[41,53,57,60,64],[43,50,59,62,65]],"Am":[[45,52,57,60,64],[41,48,57,60,64],[38,50,57,62,65],[40,52,56,59,64]],"F":[[41,53,57,60,67],[43,50,59,62,67],[45,52,60,64,67],[48,55,60,64,67]]}
hz=lambda m:440*2**((m-69)/12);mus=np.zeros((N+SR*6,2),np.float32)
def pluck(f,d=.9,b=1.):
    t=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*t)*np.exp(-t*5)+.35*np.sin(2*np.pi*f*3.98*t)*np.exp(-t*16)*b+.12*np.sin(2*np.pi*f*9.9*t)*np.exp(-t*40)).astype(np.float32)
def pad(f,d):
    t=np.arange(int(d*SR))/SR;e=np.minimum(1,t/.9)*np.minimum(1,(d-t)/1.1);return (sum(np.sin(2*np.pi*f*k*(1+w)*t+p)/k**1.7 for k,w,p in[(1,.0012,0),(1,-.0013,1),(2,.0009,2),(3,-.0007,.5)])*e*.28).astype(np.float32)
chap=[];cur="cold"
for i,(c,_,o) in enumerate(S["beats"]):
    if c:cur=c
    chap.append((T["beats"][i-1]["e"] if i else 0,cur,o))
def who(t):
    r=chap[0]
    for c in chap:
        if c[0]<=t+.01:r=c
    return r
bar=st*8;k=0;t=0.;PAT=[0,2,3,4,3,2,4,3]
while t<T["total"]-2:
    _,ch,o=who(t);key,e=CH[ch];cs=PR[key][k%4]
    quiet=ch in("THE LINE","SPACE")
    for m in cs[1:4]:
        p=pad(hz(m),bar+1.1);j=int(t*SR);mus[j:j+len(p),0]+=p*.11*(1+.25*((m%3)-1));mus[j:j+len(p),1]+=p*.11*(1-.25*((m%3)-1))
    for q in range(8):
        tt=t+q*st
        if (q in(0,4) or (not quiet and q==3)):
            p=pluck(hz(cs[0]-12 if cs[0]>45 else cs[0]),.8,.3)*.30;j=int(tt*SR);mus[j:j+len(p)]+=p[:,None]
        if rng.random()<(.45 if quiet else .86)*e:
            m=cs[PAT[q]]+12*(1 if (k%8>=4 and q%2) else 0)+(12 if PAT[q]<2 else 0);p=pluck(hz(m),.9)*(.13 if q%2 else .17);j=int((tt+rng.uniform(0,.008))*SR);a=.5+.3*np.sin(k+q);mus[j:j+len(p),0]+=p*a*1.3;mus[j:j+len(p),1]+=p*(1-a)*1.3
        if not quiet and ch!="cold" and q%2:
            h=hp(rng.standard_normal(int(.05*SR)).astype(np.float32),6000)*np.exp(-np.arange(int(.05*SR))/SR*80)*.022;j=int(tt*SR);mus[j:j+len(h)]+=h[:,None]
    t+=bar;k+=1
ir=rng.standard_normal((int(1.7*SR),2)).astype(np.float32)*np.exp(-np.arange(int(1.7*SR))/SR*3.4)[:,None];ir=np.stack([lp(ir[:,i],4200) for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mus[:,i],ir[:,i])[:len(mus)] for i in(0,1)],1);mus=(mus+.30*wet)[:N]
# паузы: музыка замолкает перед ударом
mute=np.ones(N,np.float32)
for i,(c,txt,o) in enumerate(S["beats"]):
    b=T["beats"][i];s=T["beats"][i-1]["e"]-.12 if i else 0
    if txt in("You do not float.","It says, stop.","It worked the whole time.") or o["cam"]=="black" or txt.startswith("And under the egg"):mute[int(s*SR):int((b["e"]-.2)*SR)]=.0
mute=lp(mute,5).clip(0,1);f=int(3*SR);mus[-f:]*=np.linspace(1,0,f)[:,None]
env=np.sqrt(lp(voice**2,6).clip(0))+1e-6;duck=1/(1+(env/.02)**1.1*.55);duck=lp(duck,3)
rv=np.sqrt(np.mean(voice[np.abs(voice)>.01]**2));g=lambda x,db:x*(rv*10**(db/20)/max(1e-6,np.sqrt(np.mean(x[np.abs(x)>1e-4]**2))))
M=voice[:,None]+g(mus,-15)*mute[:,None]*(.45+.55*duck)[:,None]+fx*(.55+.45*duck)[:,None]+amb[:,None]
out=sys.argv[4] if len(sys.argv)>4 else D+"/mix.wav"
if len(sys.argv)>3:
    a,b=int(float(sys.argv[2])*SR),int(float(sys.argv[3])*SR);M=M[a:b].copy();q=int(.25*SR);M[-q:]*=np.linspace(1,0,q)[:,None]
sf.write("/tmp/pre.wav",M/max(1,np.abs(M).max()/.98),SR);subprocess.run(["ffmpeg","-y","-loglevel","error","-i","/tmp/pre.wav","-af","acompressor=threshold=-18dB:ratio=2.2:attack=8:release=160,loudnorm=I=-14:TP=-1.2:LRA=9","-ar","48000",out],check=True)
nv=env<.004;print("звук готов",round(len(M)/SR,1),"с; голос над фоном, дБ:",round(20*np.log10(rv/np.sqrt(np.mean((M-voice[int(float(sys.argv[2])*SR) if len(sys.argv)>3 else 0:][:len(M)][:,None])**2))),1))
