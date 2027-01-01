#!/usr/bin/env python3
"""Обложка из кадра: python ch2/tools/brand.py thumb кадр.jpg "LINE 1" "LINE 2" out.jpg | avatar кадр out | banner кадр out"""
import sys,os,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
H=os.path.dirname(os.path.abspath(__file__));W=H+"/../engine/node_modules/@fontsource/archivo/files/archivo-latin-900-normal.woff2"
def F(s):
    p="/tmp/archivo900.ttf"
    if not os.path.exists(p):t=TTFont(W);t.flavor=None;t.save(p)
    return ImageFont.truetype(p,s)
def text(im,xy,t,s,fill,sh=14):
    l=Image.new("RGBA",im.size);d=ImageDraw.Draw(l);d.text(xy,t,font=F(s),fill=(0,0,0,210));l=l.filter(ImageFilter.GaussianBlur(sh));im.alpha_composite(l);ImageDraw.Draw(im).text(xy,t,font=F(s),fill=fill)
k=sys.argv[1];im=Image.open(sys.argv[2]).convert("RGBA")
if k=="thumb": # до трёх слов, крупно; место: l | r (слева или справа), y = верх текста 0..1
    a,c,o=sys.argv[3:6];side=sys.argv[6] if len(sys.argv)>6 else "r";y=float(sys.argv[7]) if len(sys.argv)>7 else .08;im=im.resize((1280,720),Image.LANCZOS);from PIL import ImageEnhance;im=ImageEnhance.Color(im.convert("RGB")).enhance(1.22).convert("RGBA");d0=ImageDraw.Draw(im);y=int(y*720)
    w=d0.textlength(a,font=F(150));x=48 if side=="l" else 1232-w;text(im,(x,y),a,150,(255,248,233,255),20)
    if c:
        w=d0.textlength(c,font=F(190));x=62 if side=="l" else 1218-w;d=ImageDraw.Draw(im);d.rounded_rectangle((x-24,y+176,x+w+24,y+366),16,fill=(216,30,30,255));d.text((x,y+158),c,font=F(190),fill=(255,255,255,255))
    im.convert("RGB").save(o,quality=93)
elif k=="avatar":
    w,h=im.size;c=im.crop((int(w*.325),int(h*.17),int(w*.325)+int(h*.72),int(h*.17)+int(h*.72)));c.resize((1024,1024),Image.LANCZOS).convert("RGB").save(sys.argv[3],quality=95)
else:
    im=im.resize((2560,1440),Image.LANCZOS);text(im,(1290,545),"You and",112,(255,248,233,255),22);text(im,(1284,650),"Samsa",190,(255,176,46,255),22);im.convert("RGB").save(sys.argv[3],quality=93)
