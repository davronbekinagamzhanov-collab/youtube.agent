# phone camera screen over the shots that Mustafa films himself. usage: camui.py plan.json captions.ass out.ass [episode.json]
import json,sys,os
P=json.load(open(sys.argv[1]));S,D=P['start'],P['dur'];src=open(sys.argv[2]).read()
ts=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
W="\\1c&HFFFFFF&";RED="\\1c&H3B3BFF&";YEL="\\1c&H2BD4FF&"
ev=[]
def add(a,b,x,y,tag,body,an=5):ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},U,,0,0,0,,{{\\an{an}\\pos({x},{y}){tag}}}{body}")
def shape(a,b,x,y,tag,d):add(a,b,x,y,"\\bord0\\shad0"+tag+"\\p1",d+"{\\p0}",7)
def circ(r):k=r*.5523;return f"m {r} 0 b {r} {k:.0f} {k:.0f} {r} 0 {r} b {-k:.0f} {r} {-r} {k:.0f} {-r} 0 b {-r} {-k:.0f} {-k:.0f} {-r} 0 {-r} b {k:.0f} {-r} {r} {-k:.0f} {r} 0"
def rr(w,h,r):return f"m {r} 0 l {w-r} 0 b {w} 0 {w} 0 {w} {r} l {w} {h-r} b {w} {h} {w} {h} {w-r} {h} l {r} {h} b 0 {h} 0 {h} 0 {h-r} l 0 {r} b 0 0 0 0 {r} 0"
def ui(a,b,clock,batt,zoom=None,face=None,stop=None):
    end=stop or b
    # corner marks and thirds
    for x,y,sx,sy in((64,300,1,1),(1016,300,-1,1),(64,1330,1,-1),(1016,1330,-1,-1)):
        L=74;T=6;pts=[(0,0),(L,0),(L,T),(T,T),(T,L),(0,L)];shape(a,b,x,y,W+"\\1a&H28&","m "+" l ".join(f"{px*sx} {py*sy}" for px,py in pts))
    for x in(360,720):shape(a,b,x,300,W+"\\1a&HC0&","m 0 0 l 2 0 l 2 1030 l 0 1030")
    for y in(643,987):shape(a,b,64,y,W+"\\1a&HC0&","m 0 0 l 952 0 l 952 2 l 0 2")
    # red time pill, seconds really run
    shape(a,end,410,196,"\\1c&H2A22E8&",rr(260,64,20))
    t=a;n=0
    while t<end-.001:
        e=min(end,a+n+1);c=clock+n;add(t,e,560,228,W+"\\fs44\\bord0\\shad0",f"{c//3600:02d}:{c//60%60:02d}:{c%60:02d}")
        shape(t,min(e,t+.55),438,228,W,circ(9));t=e;n+=1
    if stop:add(stop,b,540,228,W+"\\fs44\\bord3","VIDEO SAVED ✓".replace(" ✓",""))
    add(a,b,72,228,W+"\\fs38\\bord2\\shad0","4K  60",4)
    shape(a,b,930,210,W,"m 0 0 l 70 0 l 70 4 l 4 4 l 4 32 l 66 32 l 66 4 l 70 4 l 70 36 l 0 36");shape(a,b,1001,221,W,"m 0 0 l 6 0 l 6 14 l 0 14")
    w=max(5,int(58*batt/100));shape(a,b,936,216,(RED if batt<=20 else W),f"m 0 0 l {w} 0 l {w} 24 l 0 24");add(a,b,916,229,(RED if batt<=20 else W)+"\\fs36\\bord2\\shad0",f"{batt}%",6)
    # shutter
    shape(a,b,540,1610,W,circ(62)+" "+"m 53 0 b 53 -29 29 -53 0 -53 b -29 -53 -53 -29 -53 0 b -53 29 -29 53 0 53 b 29 53 53 29 53 0")
    shape(a,end,514,1584,RED,rr(52,52,12))
    if stop:shape(stop,b,540,1610,RED,circ(46))
    if zoom:
        k=8
        for i in range(k):
            u=i/k;z=zoom[0]+(zoom[1]-zoom[0])*min(1,u*1.5);add(a+(b-a)*u,a+(b-a)*(u+1/k),540,1500,YEL+"\\fs46\\bord3",f"{z:.1f}×")
    if face:
        x,y,r=face;L=46;T=5
        for sx,sy in((1,1),(-1,1),(1,-1),(-1,-1)):
            pts=[(0,0),(L,0),(L,T),(T,T),(T,L),(0,L)];shape(a+.12,a+1.5,x-sx*r,y-sy*r,YEL+"\\fad(60,200)","m "+" l ".join(f"{px*sx} {py*sy}" for px,py in pts))
g=lambda i:S[i]-.04 if i<len(S) else P['total']
# which lines Mustafa films himself: "phone":[{"line":1,"clock":1,"batt":84,"zoom":[1,5],"face":[500,1080,215],"stop":0.7}] in the episode json
E=json.load(open(sys.argv[4])) if len(sys.argv)>4 else json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])),'episode.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])),'episode.json')) else {}
for o in E.get('phone',[]):i=o['line'];ui(g(i),g(i+1),o.get('clock',1),o.get('batt',80),zoom=o.get('zoom'),face=o.get('face'),stop=S[i]+D[i]*o['stop'] if o.get('stop') else None)
src=src.replace("\n\n[Events]","\nStyle: U,Poppins,44,&H00FFFFFF,&H00FFFFFF,&H00180F14,&H80000000,-1,0,0,0,100,100,0,0,1,2,0,5,0,0,0,1\n\n[Events]",1)
open(sys.argv[3],'w').write(src.rstrip()+"\n"+"\n".join(ev)+"\n")
