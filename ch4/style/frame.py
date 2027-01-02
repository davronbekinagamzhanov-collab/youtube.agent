"""Пробный кадр стиля: плёнка 1951 + красный карандаш. python3 frame.py кадр.jpg выход.png"""
import sys,cv2,numpy as np
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
import glob
def font(n,s):
    f=[x for x in glob.glob('/tmp/f/**/*latin-400-normal.woff2',recursive=True) if n in x and 'ext' not in x][0];t=TTFont(f);t.flavor=None;t.save(f'/tmp/{n}.ttf');return ImageFont.truetype(f'/tmp/{n}.ttf',s)
W,H=1920,1080;r=np.random.default_rng(4)
g=cv2.imread(sys.argv[1],0)[35:395]
g=cv2.fastNlMeansDenoising(g,None,2,5,15)
g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(float)
g=np.clip(g+.45*(g-cv2.GaussianBlur(g,(0,0),4)),0,255)/255
g=np.clip((g-.06)/.80,0,1)**.95
yy,xx=np.mgrid[0:H,0:W];g*=1-.35*(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.75))**2)*.6
n=cv2.GaussianBlur(r.normal(0,1,(H,W)),(0,0),1.1);g=np.clip(g+n*.035,0,1)
a=np.array([22,24,30.]);b=np.array([244,236,216.]);im=(a+(b-a)*g[...,None])
# карандаш: зернистая линия с неровным нажимом
m=Image.new('L',(W*2,H*2));d=ImageDraw.Draw(m)
def stroke(p,w):
    p=np.array(p)*2
    for i,(x,y) in enumerate(p):
        q=w*(1+.28*np.sin(i/37)+.12*np.sin(i/9));d.ellipse([x-q,y-q,x+q,y+q],fill=255)
def line(x0,y0,x1,y1,bend=0,w=8):
    t=np.linspace(0,1,500);stroke(np.c_[x0+(x1-x0)*t,y0+(y1-y0)*t+bend*np.sin(t*np.pi)],w)
t=np.linspace(-2.5,4.35,3200);R=1+.035*(t/4)+.012*np.sin(t*3)
stroke(np.c_[672+455*R*np.cos(t),440+392*R*np.sin(t)],9)
line(1360,470,1168,470,22);line(1168,470,1212,440,0,7);line(1168,470,1206,506,0,7)
f=font('reenie-beanie',290)
for k,(s,x,y) in enumerate([("only he",1390,215),("sees",1390,345),("this light",1390,475)]):
    d.text((x*2,y*2),s,font=f,fill=255,stroke_width=5)
m=np.array(m.resize((W,H),Image.LANCZOS))/255.
tooth=np.clip(.5+1.0*cv2.GaussianBlur(r.normal(0,1,(H,W)),(0,0),1.3)*1.6+.62,0.25,1)
m=(m*tooth)[...,None]*.95
im=im*(1-m)+np.array([222,38,30.])*m
o=Image.fromarray(im.clip(0,255).astype('uint8'));d=ImageDraw.Draw(o)
d.text((60,1022),"CLASSROOM FILM, 1951. ACTORS.",font=font('special-elite',25),fill=(244,236,216))
o.save(sys.argv[2])
