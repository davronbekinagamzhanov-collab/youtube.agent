"""s001 «You Waved At The Wrong Person». python ch3/s001/film.py [stills]"""
import sys,os,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
B=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(B));sys.path.insert(0,R+"/ch3")
import anim as A
def shirt():
    im=A.img("courbet").astype(np.float32).copy();f=A.img("ducreux_mock")[520:1010,660:1150].astype(np.float32);cx,cy,rx,ry=722,1060,150,150
    f=cv2.resize(f,(2*rx,2*ry),interpolation=cv2.INTER_AREA);y,x=np.mgrid[-ry:ry,-rx:rx];d=np.sqrt((x/rx)**2+(y/ry)**2);m=np.clip((.9-d)*40,0,1)[...,None];k=np.clip((1-d)*40,0,1)[...,None]
    z=im[cy-ry:cy+ry,cx-rx:cx+rx];z[:]=z*(1-k)+np.array([70,205,245])*k;z[:]=z*(1-m)+(f*.9+12)*m;A.I["courbet_shirt"]=np.clip(im,0,255).astype(np.uint8);A.F["courbet_shirt"]=A.F["courbet"]
shirt()
SR=48000;FPS=30;WD=json.load(open(B+"/voice/words.json"))
def load(p,af="anull"):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
HT,OT=1.10,1.0
def lev(a,t=.115):
    e=np.abs(a);r=np.sqrt((a[e>.02]**2).mean());return a*t/r
host=load(B+"/voice/host_1.mp3",f"highpass=f=70,atempo={HT}")
V=[] # (начало, звук, слова)
T=0.;M={}
def say(key,who,a0=None,a1=None,gap=.0,text=None,tempo=1.,vol=1.):
    global T
    T+=gap;k=tempo if who!="host_1" else HT
    if who=="host_1":s=host[int(a0/HT*SR):int(a1/HT*SR)].copy();w=[(x,(p-a0)/HT,(q-a0)/HT) for x,p,q in WD[who] if a0-.05<=p<a1]
    else:
        s=load(f"{B}/voice/{who}.mp3",f"highpass=f=70,atempo={tempo}");on=np.where(np.abs(s)>(.25*np.abs(s).max() if key=="mona" else .02))[0];i0=max(0,on[0]-900);s=s[i0:on[-1]+3000];w=[(x,p/k-i0/SR,q/k-i0/SR) for x,p,q in WD[who]]
    n=min(300,len(s)//4);s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n);s=lev(s)*vol
    if text:
        tx=text.split();assert len(tx)==len(w),(tx,w);w=[(t,p,q) for t,(_,p,q) in zip(tx,w)]
    V.append((T,s,[(t,T+max(p,.02),T+max(q,.1)) for t,p,q in w if t!="_"]));M[key]=(T,T+len(s)/SR);T+=len(s)/SR
say("A","host_1",0,6.35,text="YOU! YES, YOU! YOU WAVED AT A STRANGER WHO WASN'T WAVING AT YOU")
say("c1","c1_3",gap=.02,text="EVERYONE SAW IT! EVERYONE!",tempo=1.15,vol=1.15)
say("B","host_1",6.48,9.95,gap=.08,text="AND TONIGHT AT 3 _ AM YOU WILL WATCH IT AGAIN")
say("c2","c2_2",gap=.0,text="THEY ARE STILL TALKING ABOUT IT!",tempo=1.05,vol=1.1)
say("C","host_1",10.8,13.25,gap=.12,text="SHHH! LISTEN TO THEM")
say("cav","cav_3",gap=.35,text="IS MY COLLAR TOO BIG?",tempo=1.05)
say("vg","vg_3",gap=.12,text="THEY'RE ALL STARING AT MY BEARD",tempo=1.12)
say("erm","erm_2",gap=.12,text="WHY DID I BRING A WEASEL?")
say("D","host_1",13.62,17.4,gap=.3,text="YOU SEE? THEY ARE ALL BUSY WORRYING ABOUT THEMSELVES")
say("E","host_1",17.95,25.9,gap=.1,text="SCIENTISTS TESTED IT STUDENTS WORE AN EMBARRASSING SHIRT AND GUESSED HALF THE ROOM HAD NOTICED IT WAS BARELY A QUARTER")
say("c3","c3_1",gap=.12,text="SO NOBODY SAW ME WAVE?",tempo=1.08)
say("mona","mona_2",gap=.75,text="I SAW IT")
END=T+1.45;N=int(END*FPS)
def wt(part,word,n=0):
    for (t,s,w),k in zip(V,M):
        if k==part:return [x[1] for x in w if x[0].strip("!?.,")==word][n]
env=np.zeros(int(END*SR)+SR,np.float32)
for t,s,_ in V:i=int(t*SR);env[i:i+len(s)]+=s
step=SR//FPS;e=np.array([np.sqrt((env[max(0,i*step-500):i*step+step+500]**2).mean()) for i in range(N+2)]);e=np.clip((e-.018)/.17,0,1)**.75
MO=np.convolve(np.pad(e,1,'edge'),[.22,.56,.22],'valid')
def L(a,b,x):x=min(max(x,0),1);x=x*x*(3-2*x);return a+(b-a)*x
def cam(a,b,x):return tuple(L(p,q,x) for p,q in zip(a,b))
def sh(t,a):return (a*np.sin(t*71),a*np.sin(t*93+1))
yu=wt("A","WAVED")-.18;who=wt("A","WHO")-.05;watch=wt("B","YOU")-.05;half=wt("E","GUESSED")-.05;q=wt("E","IT",1)-.05;stu=wt("E","STUDENTS")-.05;lis=wt("C","LISTEN")-.06
CUT=[0,yu,who,M["c1"][0]-.03,M["B"][0]-.03,watch,M["c2"][0]-.02,M["C"][0]-.06,lis,M["cav"][0]-.1,M["vg"][0]-.06,M["erm"][0]-.06,M["D"][0]-.2,M["E"][0]-.05,stu,half,M["c3"][0]-.06,M["mona"][0]-.6,T+.55,END]
NM=["you","wave","wife","c1","night","replay","c2","shh","ball","cav","vg","erm","see","sci","shirt","stat","c3","mona","gasp"]
def tone(im,m):
    im=im.astype(np.float32)
    if m=="night":g=im.mean(2,keepdims=True);im=(g*.55+im*.45)*np.array([1.05,.62,.42])*.8
    if m=="old":g=im.mean(2,keepdims=True);im=(g*.85+im*.15)*np.array([.72,.98,1.15])*1.5
    return np.clip(im,0,255).astype(np.uint8)
def shot(t):
    k=next(i for i in range(len(NM)) if t<CUT[i+1] or i==len(NM)-1);a,b=CUT[k],CUT[k+1];x=(t-a)/(b-a);d=t-a;n=NM[k];m=MO[min(N,int(t*FPS))];bl=max(0,1-abs(((t+.7)%2.9)-.12)/.1);nod=.035*np.sin(t*2.7)+.05*m;F=A.frame
    if n=="you":
        p=np.exp(-((d-.16)/.16)**2)+np.exp(-((d-wt("A","YOU",1)-.1)/.16)**2);z=L(1750,1330,min(1,d/.18)) if d<1.0/HT else L(1150,1080,(d-.9)/1)
        return F("ducreux_mock",(L(885,905,x),L(1000,880,x)+(80 if d<.9 else 0),z),mouth=m,point=.34*min(1,p),nod=nod,roll=.02*np.sin(d*9)*np.exp(-d*3))
    if n=="wave":return F("arnolfini",cam((560,800,1250),(530,770,900),x),wave=.38*np.sin(d*13),nod=.06*np.sin(d*6.5))
    if n=="wife":return F("arnolfini",cam((1330,900,1150),(1400,760,640),x),roll=0)
    if n=="c1":s=sh(t,9*(1-x*.6));return F("courbet",(722+s[0],660+s[1],L(1180,900,x**.5)),mouth=min(1,m*1.25),nod=.03*np.sin(t*40),brow=-.5)
    if n=="night":
        im=tone(F("courbet",cam((722,560,1150),(722,540,1000),x),blink=max(0,1-d/.5) if d<.5 else 0,brow=-.4),"night");return im
    if n=="replay":
        r=int(d/.62);f=d%.62;return tone(F("arnolfini",(530-r*6,760-r*6,1150-r*190-f*60),wave=.42*np.sin(f*16)),"old")
    if n=="c2":s=sh(t,7);return F("courbet",(722+s[0],640+s[1],L(960,860,x)),mouth=min(1,m*1.2),nod=.03*np.sin(t*33),brow=-.5)
    if n=="shh":return F("ducreux_silence",(445+6*x,410,L(700,610,min(1,d/.25))-20*x),roll=.02*np.sin(d*3))
    if n=="ball":return F("ball",(L(700,1180,x),830,L(1300,1150,x)))
    if n=="cav":return F("cavalier",cam((800,930,1500),(800,860,1200),x),mouth=m,blink=bl,nod=.05*np.sin(d*4)+.05*m)
    if n=="vg":return F("vangogh",cam((870,1160,1900),(870,1180,1500),x),mouth=m,nod=.05*np.sin(d*5)+.04*m)
    if n=="erm":return F("ermine",cam((1060,1130,1900),(1090,960,1350),x),mouth=m,nod=.05*np.sin(d*6))
    if n=="see":return F("ducreux_mock",cam((890,960,1650),(905,830,1050),x),mouth=m,nod=nod,blink=bl,point=.2*np.exp(-((d-.3)/.15)**2))
    if n=="sci":return F("ducreux_mock",cam((900,800,900),(900,790,820),x),mouth=m,nod=nod,blink=bl)
    if n=="shirt":s=sh(t,2);return F("courbet_shirt",(722+s[0],L(660,790,min(1,d/.7)),L(1100,860,min(1,d/.7))),blink=bl,nod=.05*np.sin(d*3),brow=-.35)
    if n=="stat":
        im=F("ball",(960,752,1480)).astype(np.float32);p=L(.2,.5,d/.35) if t<q else L(.5,.23,(t-q)/.45)
        xx=np.arange(A.W)/A.W;lit=np.clip((p-xx)*60+.5,0,1)[None,:,None];g=im.mean(2,keepdims=True)*.30*np.array([1.25,1,.85]);im=g*(1-lit)+np.clip(im*1.35+np.array([0,14,24]),0,255)*lit
        ed=np.exp(-((xx-p)*130)**2)[None,:,None]*np.array([120,220,255]);return np.clip(im+ed,0,255).astype(np.uint8)
    if n=="c3":return F("courbet",cam((722,570,1120),(722,545,900),x),mouth=m*.8,blink=bl,nod=.05*np.sin(d*3.5))
    if n=="mona":
        on=M["mona"][1];w=np.clip((t-on-.05)/.09,0,1)*np.clip((on+.42-t)/.09,0,1);return F("mona",cam((880,900,1750),(870,760,820),min(1,x*1.15)),mouth=m*.85,wink=w,nod=.02*m)
    return F("ducreux_surprise",(400+sh(t,2)[0],430,L(900,560,min(1,d/.2))-15*x),roll=-.03)
font=ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",118);big=ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",300)
CH=[]
for t,s,w in V:
    c=[]
    for i,x in enumerate(w):
        c.append(x)
        if len(c)==3 or sum(len(y[0]) for y in c)>13 or x[0][-1] in "!?" or i==len(w)-1 or w[i+1][1]-x[2]>.3 or len(w[i+1][0])>10:CH.append(c);c=[]
def text(im,s,xy,f,fill,stroke=12):
    d=ImageDraw.Draw(im);b=d.textbbox((0,0),s,font=f,stroke_width=stroke);d.text((xy[0]-(b[2]+b[0])/2,xy[1]),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=(12,10,8))
yy,xx=np.mgrid[0:A.H,0:A.W];VG=(1-.42*np.clip((((xx-540)/760)**2+((yy-900)/1250)**2)-.35,0,1))[...,None].astype(np.float32)
def final(i):
    t=i/FPS;im=(shot(t)*VG).astype(np.uint8);P=Image.fromarray(im[:,:,::-1])
    if CUT[4]<=t<CUT[5]:text(P,"3:00 AM",(540,210),big if 0 else ImageFont.truetype(font.path,210),(255,70,50))
    if CUT[5]<=t<CUT[6]:text(P,f"REPLAY #{[1,12,47,213][min(3,int((t-CUT[5])/.62))]}",(540,120),ImageFont.truetype(font.path,130),(255,255,255))
    if CUT[15]<=t<CUT[16]:text(P,"50%" if t<q else ("50%" if t<q+.12 else "23%"),(540,230),big,(255,214,60) if t<q+.12 else (255,80,55))
    for c in CH:
        nx=min([d[0][1] for d in CH if d[0][1]>c[0][1]],default=99);e_=min(nx,c[-1][2]+.45)
        if c[0][1]-.03<=t<e_:
            d=ImageDraw.Draw(P);sp=28;ws=[d.textlength(x[0],font=font) for x in c];tot=sum(ws)+sp*(len(c)-1);f=font
            if tot>980:f=ImageFont.truetype(font.path,int(118*980/tot));ws=[d.textlength(x[0],font=f) for x in c];tot=sum(ws)+sp*(len(c)-1)
            X=540-tot/2;dy=int(18*max(0,1-(t-c[0][1]+.03)/.1))
            for x,wd in zip(c,ws):
                hot=x[1]-.03<=t<max(x[2],x[1]+.15);d.text((X,(1205 if CUT[14]<=t<CUT[15] else 1400)+dy),x[0],font=f,fill=(255,214,60) if hot else (255,255,255),stroke_width=11,stroke_fill=(12,10,8));X+=wd+sp
            break
    return np.asarray(P)[:,:,::-1]
def sound():
    S=R+"/cinema/lib/snd/";n=int(END*SR);mx=env[:n].copy();fx=np.zeros(n,np.float32);mu=np.zeros(n,np.float32)
    def add(f,t,g=.3,cut=None):
        s=load(S+f+".ogg");s=s[:int(cut*SR)] if cut else s;s=s/max(1e-4,np.abs(s).max())*g
        if cut:s[-2400:]*=np.linspace(1,0,min(2400,len(s)))[-len(s[-2400:]):]
        i=max(0,int(t*SR));s=s[:n-i];fx[i:i+len(s)]+=s
    def music(f,a,b,g,off=0):
        s=load(S+"music/"+f+".ogg")[int(off*SR):int((off+b-a)*SR)];s=s/np.sqrt((s**2).mean())*g;k=int(.06*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int(a*SR);mu[i:i+len(s)]+=s[:n-i]
    C=dict(zip(NM,CUT));music("sneaky",0,C["shh"],.05);music("comic",C["see"]+.1,C["stat"],.042);music("sneaky",C["stat"],C["mona"],.045,8)
    add("punch1",0.02,.3);add("whoosh_fast",0,.25);add("punch1",wt("A","YOU",1),.28);add("swish1",yu,.3);add("harp",yu,.14,1.2);add("wrong",who+.2,.16,.7);add("slam1",C["c1"],.32);add("heart",C["c1"]+.2,.3,1.5);add("bell",C["night"],.3,1.2);add("ticking",C["night"],.25,1.3)
    for r in range(int((C["c2"]-C["replay"])/.62)+1):add("rewind",C["replay"]+r*.62,.2,.5)
    add("slam1",C["c2"],.28);add("page",C["ball"],.2)
    for a_,s_ in(("cav","pop1"),("vg","pop1"),("erm","squeak")):add(s_,C[a_],.28,.6)
    add("whoosh_mid",C["see"],.25);add("typing",C["sci"],.14,1.0);add("cloth",stu,.2,.8);add("riser1",half-.1,.2,1.6);add("ding2",half+.45,.25);add("whistle_down",q,.2,.9);add("hit",q+.45,.3);add("sting_vibe",M["mona"][0]-.55,.10,.9);add("sparkle",M["mona"][1]+.06,.35,.6);add("braam",C["gasp"],.30,.9);add("whoosh_trailer",C["gasp"]-.05,.25,.6)
    add("night",C["ball"],.05,2.)
    # бормотание толпы из наших же голосов, задом наперёд
    a0=C["ball"];cr=np.zeros(int((C["see"]-a0)*SR),np.float32)
    for j,(w,sp) in enumerate([("vg_1",1.),("cav_2",.9),("erm_1",1.1),("host_1",1.),("cav_4",1.),("c3_2",.95),("host_3",.9)]):
        s=load(f"{B}/voice/{w}.mp3",f"atempo={sp},areverse,lowpass=f=1500");s=np.tile(s,9)[int(.37*j*SR):][:len(cr)];cr[:len(s)]+=lev(s,.02)
    k=int(.3*SR);cr[:k]*=np.linspace(0,1,k);cr[-k:]*=np.linspace(1,0,k);i=int(a0*SR);fx[i:i+len(cr)]+=cr
    g=np.sqrt(np.convolve(mx**2,np.ones(4800)/4800,'same'));mu*=1-.45*np.clip(g/.08,0,1)
    (mx+fx+mu).astype(np.float32).tofile("/tmp/s.f32");subprocess.run(f"ffmpeg -v error -y -f f32le -ar {SR} -ac 1 -i /tmp/s.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -ac 2 -b:a 256k /tmp/s.m4a",shell=True,check=True)
if __name__=="__main__":
    print("длина",round(END,2),"слов",sum(len(w) for _,_,w in V));print({n:round(c,2) for n,c in zip(NM,CUT)})
    if "stills" in sys.argv:
        f=[]
        for k in range(len(NM)):
            for z in(.35,.85) if len(NM)<12 else (.6,):f.append(cv2.resize(final(int((CUT[k]+(CUT[k+1]-CUT[k])*z)*FPS)),(270,480),interpolation=cv2.INTER_AREA))
        while len(f)%7:f.append(f[0]*0)
        cv2.imwrite("/tmp/st.jpg",np.vstack([np.hstack(f[i:i+7]) for i in range(0,len(f),7)]));sys.exit()
    sound()
    from multiprocessing import Pool
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {A.W}x{A.H} -r {FPS} -i - -i /tmp/s.m4a -c:v libx264 -crf 20 -maxrate 8M -bufsize 16M -preset veryfast -pix_fmt yuv420p -c:a copy -movflags +faststart -shortest /tmp/s001.mp4",shell=True,stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as P_:
        for im in P_.imap(final,range(N),4):p.stdin.write(im.tobytes())
    p.stdin.close();p.wait()
