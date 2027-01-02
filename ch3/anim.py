"""Оживление картин одним пересчётом координат: камера -> взмах руки, кивок, челюсть, веки, укрупнение пальца -> картина.
Координаты лиц лежат в faces.json (в пикселях картины). Рисует кадр 1080x1920, ничего не портит в самой картине."""
import json,os,cv2,numpy as np
D=os.path.dirname(os.path.abspath(__file__));F=json.load(open(D+"/faces.json"));W,H=1080,1920
GX,GY=np.meshgrid((np.arange(W,dtype=np.float32)-W/2)/H,(np.arange(H,dtype=np.float32)-H/2)/H)
I={}
def img(n):
    if n not in I:I[n]=cv2.imread(f"{D}/art/{n}.jpg")
    return I[n]
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def frame(name,cam,mouth=0.,blink=0.,wink=None,nod=0.,wave=0.,point=0.,brow=0.,roll=0.,squash=0.):
    """cam=(cx,cy,высота окна в пикселях картины)"""
    im=img(name);h,w=im.shape[:2];f=F.get(name,{});cx,cy,ch=cam;c,s=np.cos(roll),np.sin(roll)
    X=cx+(GX*c-GY*s)*ch;Y=cy+(GX*s+GY*c)*ch;mask=None
    if point and "hand" in f:
        hx,hy,r=f["hand"];d=np.sqrt((X-hx)**2+(Y-hy)**2)/r;k=1-point*np.exp(-(d*1.25)**4);X=hx+(X-hx)*k;Y=hy+(Y-hy)*k
    if wave and "wave" in f:
        px,py,tx,ty,r=f["wave"];g=np.exp(-(((X-tx)**2+(Y-ty)**2)/r**2)**2)*wave;X,Y=px+(X-px)*np.cos(g)+(Y-py)*np.sin(g),py-(X-px)*np.sin(g)+(Y-py)*np.cos(g)
    if nod and "head" in f:
        hx,hy,r,ny=f["head"];g=np.exp(-(((X-hx)**2+(Y-hy)**2)/(r*1.35)**2)**2)*nod;X,Y=hx+(X-hx)*np.cos(g)+(Y-ny)*np.sin(g),ny-(X-hx)*np.sin(g)+(Y-ny)*np.cos(g)
    if "lip" in f:
        (lx,ly),(mx,my),(rx,ry),jaw=f["lip"];ux,uy=rx-lx,ry-ly;L=np.hypot(ux,uy)/2;ux/=2*L;uy/=2*L;ox,oy=(lx+rx)/2,(ly+ry)/2
        u=((X-ox)*ux+(Y-oy)*uy)/L;v=-(X-ox)*uy+(Y-oy)*ux;um=((mx-ox)*ux+(my-oy)*uy)/L;vm=-(mx-ox)*uy+(my-oy)*ux
        v=v-vm/(1-um*um)*(1-np.clip(u,-1.4,1.4)**2);a=mouth*f.get("gain",.62)*L
        if a>.3:
            wd=1.02+np.clip(v,0,None)/L*.55;p=np.sqrt(np.clip(1-(u/wd)**2,0,1));o=a*p
            dn=o*(1-ss(jaw*.75,jaw*1.9,v));up=-.16*o*np.exp(-(v/(L*.5))**2)
            sv=np.where(v>=o,v-dn,np.where(v>0,0,v-up));dv=np.where(v>=o,np.maximum(sv,0),np.where(v>0,0,sv))-v
            X=X-uy*dv;Y=Y+ux*dv
            e=max(1.2,ch/H*1.6);mask=ss(0,e*2,v+e*.6)*ss(0,e*2,o-v+e*.6)*(np.abs(u)<1.0)
            d_=np.clip(v/np.maximum(o,1),0,1);tongue=ss(.52,.85,d_)*np.exp(-(u/.62)**4);teeth=(1-ss(.13,.2,v/max(a,1)))*np.exp(-(u/.78)**6)*min(1,a/(.25*L))
            col=np.array(f.get("dark",[18,14,46]),np.float32);ins=col*(1-.55*(1-np.abs(d_-.5)*2))[...,None]+tongue[...,None]*np.array([30,28,78],np.float32)+teeth[...,None]*np.array(f.get("teeth",[120,150,165]),np.float32)*f.get("t",.8)
    for k,(ex,ey,ew,eh,ang) in enumerate(f.get("eyes",[])):
        b=blink if wink is None else (wink if k==f.get("wink",1) else 0)
        if b>.02:
            ca,sa=np.cos(ang),np.sin(ang);p=((X-ex)*ca+(Y-ey)*sa)/ew;q=-(X-ex)*sa+(Y-ey)*ca;r=np.sqrt(np.clip(1-p*p,0,1))*eh;t=q+r
            line=2*r*b;ins_=(np.abs(p)<1)&(t>-eh*1.3)&(t<line);# веко тянется вниз: кожа сверху растягивается
            nt=-eh*1.3+(t+eh*1.3)*(eh*1.3)/(line+eh*1.3);dq=np.where(ins_,nt-t,0);X=X-sa*dq;Y=Y+ca*dq
    if brow and "eyes" in f:
        for ex,ey,ew,eh,ang in f["eyes"]:Y=Y+brow*eh*np.exp(-((X-ex)/(ew*1.3))**2-((Y-(ey-eh*2.6))/(eh*1.7))**2)
    out=cv2.remap(im,np.clip(X,f.get("pad",3),w-1-f.get("pad",3)).astype(np.float32),np.clip(Y,f.get("pad",3),h-1-f.get("pad",3)).astype(np.float32),cv2.INTER_CUBIC if ch<H*1.1 else cv2.INTER_AREA)
    if mask is not None:
        m=mask[...,None].astype(np.float32);out=(out*(1-m)+np.clip(ins,0,255)*m).astype(np.uint8)
    return out
