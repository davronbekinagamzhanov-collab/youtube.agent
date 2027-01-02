"""Кадр стиля «глубина»: настоящая съёмка NOAA, зверь главный, счётчик маленький сбоку."""
import cv2,numpy as np,glob
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
def F(n,s):
    t=TTFont([x for x in glob.glob('/tmp/f/**/*-normal.woff2',recursive=True) if x.endswith('/'+n)][0]);t.flavor=None;t.save('/tmp/'+n+'.ttf');return ImageFont.truetype('/tmp/'+n+'.ttf',s)
W,H=1920,1080
g=cv2.imread('../noaa/sword/34.4.jpg')[214:720,380:1280]
g=cv2.fastNlMeansDenoisingColored(g,None,2,4,5,15)
g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(float)
g=np.clip(g+.6*(g-cv2.GaussianBlur(g,(0,0),3)),0,255)/255
l=g@np.array([.30,.50,.20]);l=np.clip((l-.045)/.62,0,1)**.82        # свет без ядовитого синего
lo,mid,hi=np.array([13,9,3])/255,np.array([112,84,30])/255,np.array([236,240,222])/255
t=l[...,None];c=np.where(t<.45,lo+(mid-lo)*t/.45,mid+(hi-mid)*(t-.45)/.55)
im=np.clip(.86*c+.14*g,0,1)
yy,xx=np.mgrid[0:H,0:W];im*=(1-.45*np.clip(((xx-1250)/1500)**2+((yy-800)/900)**2,0,1))[...,None]
o=Image.fromarray((im[...,::-1]*255).astype('uint8'));d=ImageDraw.Draw(o)
b=F('barlow-condensed-latin-700-normal.woff2',132);m=F('ibm-plex-mono-latin-500-normal.woff2',34);s=F('ibm-plex-mono-latin-400-normal.woff2',25)
ink=(240,243,232);amb=(255,176,46)
d.text((92,96),"“We have been hit",font=b,fill=ink);d.text((92,222),"by a fish.”",font=b,fill=ink)
# счётчик глубины: тонкая шкала у правого края
x=1848
for i in range(0,21):
    y=90+i*26;d.line([x-(26 if i%5==0 else 12),y,x,y],fill=ink if i%5==0 else (150,160,158),width=2)
y=90+20*26;d.polygon([(x-38,y),(x-56,y-10),(x-56,y+10)],fill=amb);d.text((x-72,y),"2,000 ft",font=m,fill=amb,anchor='rm')
d.text((92,1010),"Real footage: NOAA, 2017. Not the 1967 fish.",font=s,fill=(190,200,196))
o.save('kadr-ryba-mech.jpg',quality=95)
