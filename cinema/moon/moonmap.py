# real Moon photo map (three.js, NASA data) + extra small craters, because 1024 px is too soft for a Moon that fills the sky
# usage: moonmap.py moon.jpg outdir  -> albedo.png, height.png (16 bit), moon.raw (albedo + height bytes for the C++ engine)
import sys,numpy as np
from PIL import Image,ImageFilter
src,out=sys.argv[1:3];W,H=4096,2048;rng=np.random.default_rng(7)
im=Image.open(src).convert('L');big=im.resize((W,H),Image.BICUBIC)
A=np.asarray(big.filter(ImageFilter.GaussianBlur(5)),np.float32)/255;D=np.asarray(big.filter(ImageFilter.GaussianBlur(2)),np.float32)/255
sea=np.clip((.58-np.asarray(big.filter(ImageFilter.GaussianBlur(24)),np.float32)/255)/.14,0,1)
h=(D-A)*.22;alb=.30*D+.70*A;alb=.5+(alb-.5)*1.5
n=5200;u=rng.random(n);z=rng.uniform(-1,1,n);R=np.clip(3.2*(rng.random(n)+1e-4)**(-1/1.55),3.2,150);R=np.sort(R)[::-1]
for k in range(n):
    x0=u[k]*W;y0=np.arccos(z[k])/np.pi*H;r=R[k];c=max(.12,np.sin(np.pi*y0/H))
    if sea[int(y0)%H,int(x0)%W]>rng.random()*1.15: continue
    rx=min(int(r*2/c)+2,W//2-1);ry=int(r*2)+2;ys=np.arange(max(0,int(y0)-ry),min(H,int(y0)+ry));xs=np.arange(int(x0)-rx,int(x0)+rx);xi=xs%W
    X,Y=np.meshgrid((xs-x0)*c/r,(ys-y0)/r);q=np.sqrt(X*X+Y*Y);q=q*(1+.05*np.sin(3*np.arctan2(Y,X)+k))
    bowl=np.where(q<1,np.maximum(q*q*1.25-1.0,-.72),.25*np.exp(-((q-1)/.28)**2));ed=np.clip((2-q)/.8,0,1)
    if r>26: bowl=bowl+.28*np.exp(-(q/.16)**2)
    d=.0105*r**.82;ix=np.ix_(ys,xi);h[ix]=h[ix]*(1-.75*np.clip(1.05-q,0,1))+d*bowl*ed
    if rng.random()<.05: alb[ix]+=.13*np.exp(-(q/1.1)**2)*ed
h=np.clip(h*.5+.5,0,1);alb=np.clip(alb,0,1)
Image.fromarray((alb*255).astype(np.uint8)).save(out+'/albedo.png');Image.fromarray((h*65535).astype(np.uint16)).save(out+'/height.png')
np.concatenate([alb.astype(np.float32).ravel(),h.astype(np.float32).ravel()]).tofile(out+'/moon.raw')
