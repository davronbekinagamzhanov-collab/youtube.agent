# layers: voice / music by story sections / room / effects with the echo of the place. usage: mix.py episode.json audio_dir work_dir out.wav
# only numpy and ffmpeg are needed. Optional JSON fields (score, biggest, space, silence.tape...) are described in cinema/lib/README.md
import json,sys,subprocess,numpy as np,os
ep,aud,wd,out=sys.argv[1:5];SR=48000
E=json.load(open(ep));P=json.load(open(f"{wd}/plan.json"));S,D=P["start"],P["dur"];N=int(P["total"]*SR)
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../video/public")
def load(f,ch=1,af="anull"):
    x=np.frombuffer(subprocess.check_output(["ffmpeg","-loglevel","error","-i",f,"-af",af,"-ac",str(ch),"-ar",str(SR),"-f","f32le","-"]),np.float32).astype(float)
    return x if ch==1 else x.reshape(-1,ch).T.copy()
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
HERE=os.path.dirname(os.path.abspath(__file__));LB=os.path.join(HERE,"../cinema/lib/snd")
js=lambda f:json.load(open(f)) if os.path.exists(f) else {}
LI=js(f"{LB}/index.json");BEDS=js(f"{LB}/music/index.json")
dB=lambda x:10**(x/20);rmsd=lambda x:10*np.log10((x**2).mean()+1e-12)
at=lambda o:S[o["line"]]+o.get("at",0)*D[o["line"]]+o.get("plus",0)
def lib(o): # "lib:name": library sound, its blow lands exactly on the moment. dur = length for loops, fade in/out; start:true = begins at the moment
    n=o["s"][4:];x=load(f"{LB}/{n}.ogg");h=LI[n]["hit"];d=o.get("dur")
    if d:
        L=int(d*SR);x=np.resize(x,L) if len(x)<L else x[:L];k=min(L//3,int(.25*SR));x=x.copy();x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);h=0
    if o.get("pitch"):q=o["pitch"];x=np.interp(np.arange(0,len(x),q),np.arange(len(x)),x);h/=q
    return x,0 if o.get("start") else h
def put(b,x,t,g):
    i=int(t*SR)
    if i<0:x=x[...,-i:];i=0
    x=x[...,:max(0,N-i)];b[...,i:i+x.shape[-1]]+=x*g
CR=200;HOP=SR//CR;NC=N//HOP+2   # slow control curves: 200 points a second
def up(c): return np.interp(np.arange(N),np.arange(len(c))*HOP,c)
def glide(c,att,rel): # smooth a 0..1 curve: rises in att seconds, falls in rel seconds
    a,r=np.exp(-1/(CR*att)),np.exp(-1/(CR*rel));y=0.;o=np.zeros(len(c))
    for i,v in enumerate(c):k=a if v>y else r;y=v+(y-v)*k;o[i]=y
    return o
def level(x,win=.02): # rms curve at control rate
    p=np.concatenate([x**2,np.zeros(HOP*2)])[:NC*HOP];p=np.pad(p,(0,NC*HOP-len(p))).reshape(NC,HOP).mean(1);k=max(1,int(win*CR));return np.sqrt(np.convolve(p,np.ones(k)/k,"same"))

# ---------- voice: all lines on one level (at most 3 dB of help), light compression so that no word drops out
# polish, same voice: no rumble, less mud at 300 Hz, clearer consonants, air, soft "s" (02.01.2027: 61% of our energy was under 500 Hz)
POLISH="highpass=f=75,equalizer=f=300:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=.8:g=3,highshelf=f=7500:g=3.5,deesser=i=.25" if E.get("polish",True) else "anull"
V=[load(f"{aud}/{i}.wav",af=POLISH) for i in range(len(D))]
def spoken(x): p=np.array([(x[i:i+960]**2).mean() for i in range(0,max(1,len(x)-960),960)]);return 10*np.log10(p[p>p.max()*.01].mean()+1e-12)
lv=np.array([spoken(x) for x in V]);fix=np.clip(np.median(lv)-lv,-3,3)
voice=np.zeros(N)
for i,x in enumerate(V): put(voice,x,S[i],dB(fix[i]))
e=level(voice);th=np.sqrt((e[e>.1*e.max()]**2).mean())*dB(1);over=np.maximum(0,20*np.log10((e+1e-9)/th));voice=voice*up(dB(-glide(over*.5,.004,.09)))
e=level(voice,.1);hot=(e>.12*e.max()).astype(float)                            # somebody is speaking
talk=np.clip(np.convolve(hot,np.ones(40)/40,"same")*1.6,0,1);W=up(talk)>.9
k=int(.25*CR);hold=np.array([hot[max(0,i-k):i+int(.09*CR)].max() for i in range(NC)]) # opens 0.09 s before the word, holds over short gaps
duck=glide(hold,.05,.32)                                                       # 0 = pause, 1 = words
PV=rmsd(voice[W])

# ---------- music: one track as before ("music"), or sections that follow the story ("score")
def tape(x,sec=.5): # record slows down and stops
    n=int(sec*SR);x=x[...,-n:];n=x.shape[-1];t=np.arange(n)/n;p=n*(t-t**2/2);o=np.array([np.interp(p,np.arange(n),c) for c in x]);return o*np.clip((1-t)*6,0,1)
m=np.zeros((2,N));sec=[]
MPOL="highpass=f=85,equalizer=f=160:t=q:w=1:g=-2.5,highshelf=f=5000:g=3" if E.get("polish",True) else "anull" # music leaves the low end to blows
def bed(n): return load(f"{LB}/music/{n}.ogg",2,MPOL) if n in BEDS else load(f"{root}/music/{n}.mp3",2,MPOL)
if E.get("score"):
    Q=sorted(E["score"],key=at);T0=[0. if i==0 and at(o)<.3 else at(o) for i,o in enumerate(Q)]+[N/SR]
    for i,o in enumerate(Q):
        if not o.get("m"):continue
        x=bed(o["m"]);f=o.get("from",0);b=BEDS.get(o["m"],{}).get("beats") or [f];f=min(b,key=lambda v:abs(v-f)) # enters exactly on a beat
        x=x[:,int(f*SR):];n=int((T0[i+1]-T0[i])*SR);stop=i+1<len(Q) and not Q[i+1].get("m");fo=0 if stop else int(.25*SR);n=min(n+fo,N-int(T0[i]*SR))
        if x.shape[1]<n:x=np.tile(x,(1,n//x.shape[1]+1))
        x=x[:,:n]*o.get("v",1.)
        if stop and Q[i+1].get("tape"):k=min(n,int(.5*SR));x[:,-k:]=tape(x)
        else:k=min(n,fo or int(.05*SR));x[:,-k:]*=np.linspace(1,0,k)
        k=min(n,int(o.get("fade",.01)*SR)+1);x[:,:k]*=np.linspace(0,1,k);put(m,x,T0[i],1);sec.append((o["m"],T0[i],T0[i+1]))
else:
    x=bed(E.get("music","m2"))[:,int(E.get("music_from",0)*SR):];m=np.tile(x,(1,N//x.shape[1]+1))[:,:N]
live=abs(m).max(0)>1e-5
z=E.get("zone")   # part of the film where the world is "switched off": music goes under water
if z:
    a=int(at(z["from"])*SR);b=int(at(z["to"])*SR);w=np.zeros(N);w[a:b]=1;k=int(.25*SR);c=np.concatenate([[0],np.cumsum(np.pad(w,(k//2,k-k//2)))]);w=(c[k:]-c[:-k])[:N]/k
    m=m*(1-w)+np.array([lp(c,520) for c in m])*1.5*w
    t=np.arange(N)/SR;hum=(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*82.5*t+np.sin(2*np.pi*.2*t)*2))*.035*w
else: hum=np.zeros(N)
room=lp(noise(N/SR+.01)[:N],500)*.012

# ---------- effects: sounds of the world get the echo of the place, sounds of the edit (risers, hits, memes) stay dry and wide
SPACE=dict(dry=None,room=(.35,6000,.012,.16),hall=(1.5,5000,.025,.20),cave=(2.1,3200,.035,.30),open=(.7,2600,.11,.10),water=(.9,1200,.015,.22)) # tail s, top Hz, delay s, amount
def ir(k):
    r,f,d,g=SPACE[k];n=int(r*1.2*SR);q=np.random.default_rng(3).standard_normal((2,n))*np.exp(-6.9*np.arange(n)/SR/r);q=np.array([hp(lp(c,f),180) for c in q]);q/=np.sqrt((q**2).sum(1,keepdims=True));return np.pad(q,((0,0),(int(d*SR),0)))*g
def conv(x,h): n=1<<int(np.ceil(np.log2(N+h.shape[1])));X=np.fft.rfft(x,n);return np.array([np.fft.irfft(X*np.fft.rfft(c,n),n)[:N] for c in h])
WORDS=[("cave",("trench","cave","tunnel","drain","mine","crater")),("water",("under_water","underwater","deep_sea")),("hall",("hall","hangar","temple","church","stadium")),("room",("room","kitchen","house","office","car","bath","lab","class")),("dry",("space","moon","orbit","vacuum"))]
def place(i):
    for o in E.get("space",[]):
        if o["line"]<=i<=o.get("to",o["line"]):return o["r"]
    p=E.get("places");n=str(p[i]).lower() if p and i<len(p) else None
    return next((k for k,w in WORDS if n and any(v in n for v in w)),"open" if n else "room")
EDIT=("riser","faller","sub_","hit_","boom_","braam","sting_","whistle","whoosh_","zip_","wahwah","badum","scratch","drumroll","wrong","cartoonpop","partyhorn","rewind","fanfare","trumpets","harp","cymbal","sparkle","shimmer","heart","bass","drone","applause","claps")
sfx=list(E["sfx"]);big=E.get("biggest")
if big: # the biggest moment: pull up, sub drop + drum + slam + crash cymbal, music steps back for a third of a second
    t={k:big[k] for k in("line","at","plus") if k in big};v=big.get("v",2.4)
    sfx+=[dict(t,s="lib:hit_drum",v=v,big=1),dict(t,s="lib:sub_drop",v=v*.5,big=1),dict(t,s="lib:cymbal",v=v*.7,big=1),dict(t,s="lib:slam1",v=v*.35,big=1)]+([dict(t,s="lib:riser2",v=v*.17)] if big.get("riser",True) else [])
fx=np.zeros((2,N));bedS=np.zeros((2,N));wet={};rep=[]
for j,o in enumerate(sfx):
    isl=o["s"].startswith("lib:");n=o["s"][4:] if isl else o["s"];x,h=lib(o) if isl else (SFX[n](),0);v=o.get("v",.3);t=at(o)-h
    if n.startswith("sub_") or n=="bass": x=.6*x+.5*(np.tanh(3*x)-lp(np.tanh(3*x),90)) # phone speakers cannot play 40 Hz: overtones make the drop audible there
    if not o.get("dur"): # one blow: under words never louder than voice-9 dB, never lost (voice-24 dB), the author's v stays in between
        i0=max(0,int(t*SR));c=x[max(0,-int(t*SR)):][:max(0,N-i0)]*v
        if len(c)>480:
            p=np.sqrt(np.convolve(hp(c,120)**2,np.ones(4800)/4800,"same"));i=int(np.argmax(p));q=20*np.log10(p[i]+1e-9)-PV;inw=W[min(N-1,i0+i)]
            g=min(0,5-q) if o.get("big") else min(0,(-9 if inw else 0)-q)
            if q<-24:g=min(6,-24-q)
            v*=dB(g);rep.append((n,round(t+h,2),round(float(q+g),1)))
    a=o.get("pan",0.);P=np.array([np.cos((a+1)*np.pi/4),np.sin((a+1)*np.pi/4)])*2**.5;y=np.zeros(N);put(y,x,t,v)
    if o.get("dur"): # wide world: the right ear hears another piece of the same recording (not for tones)
        if E.get("polish",True) and not n.startswith(("hum","drone","alarm","buzz","bass","ticking","motor","ring","phone","heart")):
            k=min(len(x)//3,int(1.7*SR));z2=np.zeros(N);put(z2,np.roll(x,k)*np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/(.25*SR)),t,v);bedS+=np.array([.9*y+.45*z2,.45*y+.9*z2])*P[:,None]/1.0
        else:bedS+=y*P[:,None]
    else:
        fx+=y*P[:,None];r=o.get("space") or ("dry" if n.startswith(EDIT) else place(o["line"]))
        if SPACE.get(r):wet.setdefault(r,np.zeros(N));wet[r]+=y
for r,y in wet.items():fx+=conv(y,ir(r))
mg=np.zeros(NC)   # dB taken from the music only, for blows
if big:
    i=int(at(big)*CR);mg[max(0,i-2):i+int(.35*CR)]=8;mg=glide(mg,.01,.25)

for o in E.get("silence",[]): # everything stops before the blow: {"line":11,"at":1,"dur":.5}
    a=max(0,int(at(o)*SR));b=min(N,a+int(o["dur"]*SR));w=np.ones(N);k=int(.06*SR);w[a:b]=.02;w[max(0,a-k):a]=np.linspace(1,.02,a-max(0,a-k))
    if o.get("tape"):q=max(0,a-int(.5*SR));m[:,q:a]=tape(m[:,q:a]);w[max(0,a-k):a]=1
    m=m*w;room=room*w;hum=hum*w;bedS=bedS*w;fx[:,:b]*=w[:b]

# ---------- balance. In pauses music stands 6 dB under the voice. Under words: music 21 dB lower than the voice, everything together E["under"] (15)
TG=E.get("under",15);old=20*np.log10(np.sqrt((voice[W]**2).mean())/(np.sqrt(((m/(np.sqrt((m**2).mean())+1e-9)*.065+fx+bedS).mean(0)[W]**2).mean())+1e-9))
if live.any():m*=dB(PV-6-rmsd(m.mean(0)[live]))
MC=9;mid=np.array([hp(lp(c,5000),700) for c in m])   # the band where consonants live is taken down 9 dB more than the rest (measured: ESTOI of speech does not drop)
du=up(duck);MG=up(dB(-mg));WL=W&live
def music(d): return ((m-mid)*dB(-d*du)+mid*dB(-(d+MC)*du))*MG
def solve(f,lo,hi): # smallest cut that reaches the target
    if f(lo):return lo
    for _ in range(14):
        c=(lo+hi)/2
        if f(c):hi=c
        else:lo=c
    return hi
A=m[:,WL].mean(0);Am=mid[:,WL].mean(0);Ad=du[WL];Ag=MG[WL]
d=solve(lambda d:PV-rmsd(((A-Am)*dB(-d*Ad)+Am*dB(-(d+MC)*Ad))*Ag)>=TG+6,0,36) if WL.any() else 0
M=music(d);base=(M.mean(0)+room+hum)[W];F=fx.mean(0)[W];B=bedS.mean(0)[W];tw=up(talk)
gb=solve(lambda g:PV-rmsd(B*dB(-g))>=TG+6,0,30)   # long background sounds give way first, blows keep their punch
g=solve(lambda g:PV-rmsd(base+F*dB(-g)+B*dB(-gb))>=TG,0,24)
bg=M+room+hum+fx*dB(-g*tw)+bedS*dB(-gb*tw)
print(f"voice over background: was {old:.1f} dB, now {PV-rmsd(bg.mean(0)[W]):.1f} dB (target {TG}); music alone {PV-rmsd(M.mean(0)[WL]) if WL.any() else 99:.1f} dB, cut under words: music {d:.1f}, long sounds {gb:.1f}, blows {g:.1f}")
for n,a,b in sec:
    q=slice(int(a*SR),int(b*SR));print(f"  {a:5.1f}-{b:5.1f} {n}: {rmsd(M[:,q].mean(0))-PV:.1f} dB to voice")
if os.environ.get("MIX_REPORT"):print("effects, dB to voice:",rep)

# ---------- master: one fixed gain to -14 LUFS, then a real limiter (true peak), no pumping
def lufs(x):
    r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","ebur128=peak=true","-f","null","-"],input=x.T.astype(np.float32).tobytes(),capture_output=True).stderr.decode().split("Summary:")[1]
    return float(r.split("I:")[1].split()[0]),float(r.split("Peak:")[1].split()[0])
def limit(x,c):
    n=x.shape[1];H=24;K=n//H+1;pk=np.zeros(K)
    for ch in x: # peaks between the samples: 4x oversampling
        n2=n+n%2;X=np.fft.rfft(ch,n2);y=abs(np.fft.irfft(np.concatenate([X,np.zeros(3*n2//2)]),4*n2)*4);y=np.pad(y,(0,K*H*4-len(y))) if len(y)<K*H*4 else y[:K*H*4];pk=np.maximum(pk,y.reshape(K,H*4).max(1))
    want=np.minimum(1,c/(pk+1e-9));L=6;p=np.pad(want,(L,L),mode="edge");want=np.min([p[i:i+K] for i in range(2*L+1)],0);r=np.exp(-H/SR/.07);y=1.;o=np.zeros(K)
    for i,v in enumerate(want):y=v if v<y else v+(y-v)*r;o[i]=y
    p=np.pad(o,(L//2,L//2),mode="edge");o=np.mean([p[i:i+K] for i in range(L+1)],0)
    return x*np.interp(np.arange(n),(np.arange(K)+.5)*H,o),-20*np.log10(o.min())
mix=voice*.95+bg;G=0
for _ in range(4):
    y,gr=limit(mix*dB(G),dB(-1.3));I,TP=lufs(y)
    if abs(I+14)<.1:break
    G+=-14-I
k=int(.03*SR);y[:,-k:]*=np.linspace(1,0,k)
open(f"{wd}/mix.f32","wb").write(y.T.astype(np.float32).tobytes())
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","f32le","-ar",str(SR),"-ac","2","-i",f"{wd}/mix.f32",out],check=True);os.remove(f"{wd}/mix.f32")
print(f"sound ok: {I:.1f} LUFS, true peak {TP:.1f} dB, limiter at most {gr:.1f} dB")
p_=(abs(np.fft.rfft(y))**2).sum(0);w_=np.fft.rfftfreq(y.shape[1],1/SR);b_=lambda a,b:100*p_[(w_>=a)&(w_<b)].sum()/p_[w_>20].sum();sd=10*np.log10((((y[0]-y[1])/2)**2).mean()/(((y[0]+y[1])/2)**2).mean()+1e-12)
print(f"tone: under 120 Hz {b_(20,120):.0f}%, 120-500 {b_(120,500):.0f}%, 2-5 kHz {b_(2000,5000):.0f}%, above 5 kHz {b_(5000,24000):.1f}%; width {sd:.1f} dB"+(" ! глухо" if b_(2000,5000)<8 else "")+(" ! почти моно" if sd<-18 else ""))
