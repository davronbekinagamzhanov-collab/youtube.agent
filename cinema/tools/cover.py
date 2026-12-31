# cover.py raw.mp4 frame "BIG WORDS" "small line" out.jpg [zoom cx cy] : 1080x1920 cover from a film frame. Text stays inside the middle 2:3 (YouTube crops the rest)
import sys,subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
v,f,big,small,out=sys.argv[1:6];z,cx,cy=[float(x) for x in sys.argv[6:9]] if len(sys.argv)>8 else (1,.5,.5)
H=os.path.dirname(os.path.abspath(__file__));F=H+'/../../video/public/fonts/Poppins-Bold.ttf'
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',v,'-vf',f"select='eq(n,{f})',eq=saturation=1.35:contrast=1.12",'-frames:v','1','/tmp/cov.png'],check=True)
I=Image.open('/tmp/cov.png').convert('RGB');W,h=I.size;w2,h2=W/z,h/z;x=min(max(0,cx*W-w2/2),W-w2);y=min(max(0,cy*h-h2/2),h-h2);I=I.crop((int(x),int(y),int(x+w2),int(y+h2))).resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,70,2))
b=I.filter(ImageFilter.GaussianBlur(30));I=Image.blend(I,Image.eval(b,lambda q:min(255,int(q*1.25))),.18)
d=ImageDraw.Draw(I)
def line(t,y,size,col):
    while True:
        fo=ImageFont.truetype(F,size)
        if d.textlength(t,font=fo)<980 or size<40:break
        size-=4
    d.text((540,y),t,font=fo,fill=col,anchor='mm',stroke_width=max(8,size//11),stroke_fill=(16,12,22));return size
s=line(small,235,84,'white');y=235+64
for t in big.split('|'):
    y+=95;s=line(t,y,176,(255,212,43));y+=s*.52
I.save(out,quality=93);print(out,I.size)
