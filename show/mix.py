# four layers: voice / music / room / effects. usage: mix.py episode.json audio_dir work_dir out.wav
import json,sys,subprocess,numpy as np,os
ep,aud,wd,out=sys.argv[1:5];SR=48000
E=json.load(open(ep));P=json.load(open(f"{wd}/plan.json"));S,D=P["start"],P["dur"];N=int(P["total"]*SR)
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../video/public")
def load(f):
    return np.frombuffer(subprocess.check_output(["ffmpeg","-loglevel","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32).copy()
rng=np.random.default_rng(7)
T=lambda d:np.arange(int(d*SR))/SR
def lp(x,f):
    X=np.fft.rfft(x);w=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(w/f)**4),len(x))
def hp(x,f): return x-lp(x,f)
def noise(d): return rng.standard_normal(int(d*SR))
def sweep(f0,f1,d,c=1.0): t=T(d);f=f0*(f1/f0)**((t/d)**c);return np.sin(2*np.pi*np.cumsum(f)/SR)
def nrm(x): return x/(abs(x).max()+1e-9)
def click(): t=T(.09);return nrm(hp(noise(.09),1500)*np.exp(-t*160)+.8*np.sin(2*np.pi*190*t)*np.exp(-t*60))
def powerdown(): t=T(1.3);return nrm((sweep(420,38,1.3,.6)+.5*sweep(840,76,1.3,.6)+.25*np.sign(sweep(210,30,1.3,.6)))*np.exp(-t*1.6))
def powerup(): t=T(.5);return nrm((sweep(60,520,.5)+.4*sweep(120,1040,.5))*np.minimum(1,t*9)*np.minimum(1,(.5-t)*20))
def whoosh(d=.45,f=900): t=T(d);return nrm(hp(lp(noise(d),f*2.4),f*.35)*np.sin(np.pi*t/d)**2)
def flip(): return nrm(np.concatenate([whoosh(.35,1300),np.zeros(int(.0*SR))]))
def boing(): t=T(.6);return nrm(np.sin(2*np.pi*(170*t+9*np.sin(2*np.pi*11*t)*np.exp(-t*5)))*np.exp(-t*6))
def floaty(): t=T(1.4);return nrm(sum(np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*4*t)/f*20)*np.exp(-((t-.12*i)*2.4).clip(0))*(t>.12*i) for i,f in enumerate([523,659,784,1046])))
def fwump(): t=T(.7);return nrm(lp(noise(.7),420)*np.exp(-t*6)*np.minimum(1,t*40)+.5*sweep(140,50,.7)*np.exp(-t*7))
def thud(): t=T(.5);return nrm(sweep(130,38,.5,.4)*np.exp(-t*9)+.35*lp(noise(.5),900)*np.exp(-t*28))
def clang(f=640,d=1.1): t=T(d);return nrm(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in [(1,1,4),(2.76,.7,6),(5.4,.5,9),(8.9,.3,14)])+.5*hp(noise(d),2500)*np.exp(-t*70))
def crack(): t=T(.12);return nrm(hp(noise(.12),2200)*np.exp(-t*55))
def splat(): t=T(.3);return nrm(lp(noise(.3),1500)*np.exp(-t*22)*(1+.6*np.sin(2*np.pi*46*t)))
def crash():
    o=np.zeros(int(1.6*SR))
    for a,x,g in [(0,thud(),1),(.03,clang(410),.55),(.10,crack(),.6),(.16,clang(880,.7),.35),(.22,crack(),.5),(.33,splat(),.5),(.45,clang(1180,.6),.25),(.62,clang(1240,.5),.16),(.74,clang(1290,.4),.10)]:
        i=int(a*SR);o[i:i+len(x)]+=x[:len(o)-i]*g
    return nrm(o)
def ding(): t=T(.9);return nrm((np.sin(2*np.pi*1318*t)+.5*np.sin(2*np.pi*2637*t))*np.exp(-t*5))
def pop(): t=T(.08);return nrm(sweep(320,1100,.08)*np.exp(-t*30))
def swim(): t=T(.4);return nrm(lp(noise(.4),700)*np.sin(np.pi*t/.4)**2)
def riser(): t=T(.8);return nrm((sweep(180,900,.8)*.4+hp(lp(noise(.8),3000),600)*.6)*(t/.8)**2)
def bell(): t=T(2.6);return nrm(sum(a*np.sin(2*np.pi*392*r*t)*np.exp(-t*k) for r,a,k in [(.5,.6,1.1),(1,1,1.5),(1.19,.5,2),(2,.6,2.6),(2.74,.4,4),(4.1,.25,7)])*np.minimum(1,t*400))
def rush(): t=T(1.6);return nrm(hp(lp(noise(1.6),1800),260)*(.35+.65*(t/1.6)**1.5)*np.minimum(1,(1.6-t)*25))
def buckle(): return nrm(np.concatenate([click(),np.zeros(int(.03*SR)),clang(2100,.18)*.6]))
def beep(): t=T(.10);return nrm(np.sin(2*np.pi*1760*t)*np.minimum(1,t*300)*np.minimum(1,(.10-t)*200))
def rumble(): t=T(2.6);return nrm(lp(noise(2.6),70)*(1+.5*np.sin(2*np.pi*7*t))*np.minimum(1,t*6)*np.minimum(1,(2.6-t)*1.6)+.25*lp(noise(2.6),260)*np.exp(-t*1.4))
def swoop(): return whoosh(2.2,420)
SFX=dict(beep=beep,rumble=rumble,swoop=swoop,bell=bell,rush=rush,buckle=buckle,click=click,powerdown=powerdown,powerup=powerup,whoosh=whoosh,flip=flip,boing=boing,floaty=floaty,fwump=fwump,thud=thud,clang=clang,crack=crack,splat=splat,crash=crash,ding=ding,pop=pop,swim=swim,riser=riser)
LB=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../cinema/lib/snd");LI=json.load(open(f"{LB}/index.json")) if os.path.exists(f"{LB}/index.json") else {}
def lib(o): # "lib:name": library sound, its blow lands exactly on the moment. dur = length for loops, fade in/out
    n=o["s"][4:];x=load(f"{LB}/{n}.ogg");h=LI[n]["hit"];d=o.get("dur")
    if d:
        L=int(d*SR);x=np.resize(x,L) if len(x)<L else x[:L];k=min(L//3,int(.25*SR));x=x.copy();x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);h=0
    if o.get("pitch"):q=o["pitch"];x=np.interp(np.arange(0,len(x),q),np.arange(len(x)),x);h/=q
    return x,h
def put(b,x,t,g):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
at=lambda o:S[o["line"]]+o.get("at",0)*D[o["line"]]+o.get("plus",0)
voice=np.zeros(N)
for i in range(len(D)): put(voice,load(f"{aud}/{i}.wav"),S[i],1.0)
fx=np.zeros(N);bed=np.zeros(N)   # fx = blows, bed = long background sounds (dur)
for o in E["sfx"]:
    if o["s"].startswith("lib:"):x,h=lib(o);put(bed if o.get("dur") else fx,x,at(o)-h,o.get("v",.3))
    else:put(fx,SFX[o["s"]](),at(o),o.get("v",.3))
m=load(f"{root}/music/{E.get('music','m2')}.mp3");m=np.resize(m[int(E.get('music_from',0)*SR):],N)
z=E.get("zone")   # part of the film where the world is "switched off": music goes under water
if z:
    a=int(at(z["from"])*SR);b=int(at(z["to"])*SR);w=np.zeros(N);w[a:b]=1;k=int(.25*SR);w=np.convolve(w,np.ones(k)/k,"same") if N<4e6 else w
    m=m*(1-w)+lp(m,520)*1.5*w
    t=np.arange(N)/SR;hum=(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*82.5*t+np.sin(2*np.pi*.2*t)*2))*.035*w
else: hum=np.zeros(N)
room=lp(noise(N/SR+.01)[:N],500)*.012
env=np.sqrt(np.convolve(voice**2,np.ones(4800)/4800,"same"));duck=1/(1+7*env/(env.max()+1e-9)*1.3)
for o in E.get("silence",[]): # everything stops before the blow: {"line":11,"at":1,"dur":.5}
    a=int(at(o)*SR);b=min(N,a+int(o["dur"]*SR));w=np.ones(N);k=int(.06*SR);w[a:b]=.02;w[max(0,a-k):a]=np.linspace(1,.02,a-max(0,a-k));m=m*w;room=room*w;hum=hum*w;bed=bed*w;fx[:b]*=w[:b]
# speech stays on top (leaders: background 14-19 dB under the voice). Beds and music go down under words, blows only half as much, pauses stay loud
soft=m/(np.sqrt((m**2).mean())+1e-9)*.065*duck+hum+room+bed;TG=E.get("under",15)
talk=np.clip(np.convolve((env>.12*env.max()).astype(float),np.ones(9600)/9600,"same")*1.6,0,1);W=talk>.9
rms=lambda x:np.sqrt((x[W]**2).mean())+1e-9
gap=20*np.log10(rms(voice*.95)/rms(soft+fx));lo=.02;hi=1.0
g=1.0
for _ in range(24):
    g=(hi+lo)/2 if _ else 1.0
    r=20*np.log10(rms(voice*.95)/rms(soft*g+fx*np.sqrt(g)))
    if _==0 and r>=TG:break
    if _:lo,hi=(g,hi) if r>TG else (lo,g)
g=max(g,.1);soft=soft*(1-talk+talk*g);fx=fx*(1-talk+talk*np.sqrt(g))
print(f"voice over background: was {gap:.1f} dB, now {20*np.log10(rms(voice*.95)/rms(soft+fx)):.1f} dB (target {TG})")
mix=np.tanh((voice*.95+soft+fx)*1.05)
open("/tmp/mix.f32","wb").write(mix.astype(np.float32).tobytes())
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","f32le","-ar",str(SR),"-ac","1","-i","/tmp/mix.f32","-af","loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000","-ac","2",out],check=True)
print("sound ok")
