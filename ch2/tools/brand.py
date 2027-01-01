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
if k=="thumb":
    a,b,o=sys.argv[3:6];im=im.resize((1280,720),Image.LANCZOS);f=F(132);R=1280-52
    w=ImageDraw.Draw(im).textlength(a,font=f);text(im,(R-w,70),a,132,(255,248,233,255),18)
    w=ImageDraw.Draw(im).textlength(b,font=F(168));d=ImageDraw.Draw(im);d.rounded_rectangle((R-w-34,226,R+14,404),14,fill=(216,30,30,255));d.text((R-w-10,218),b,font=F(168),fill=(255,255,255,255));im.convert("RGB").save(o,quality=92)
elif k=="avatar":
    w,h=im.size;c=im.crop((int(w*.325),int(h*.17),int(w*.325)+int(h*.72),int(h*.17)+int(h*.72)));c.resize((1024,1024),Image.LANCZOS).convert("RGB").save(sys.argv[3],quality=95)
else:
    im=im.resize((2560,1440),Image.LANCZOS);text(im,(1262,578),"You and",112,(255,248,233,255),22);text(im,(1262,682),"Samsa",168,(255,176,46,255),22);im.convert("RGB").save(sys.argv[3],quality=93)
