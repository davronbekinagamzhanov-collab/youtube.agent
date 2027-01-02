"""Проверка съёмок NOAA: страница -> ссылки mp4 -> скачать -> лист кадров + полные кадры. python3 ch4/noaa.py ИМЯ URL [сек,сек...]"""
import sys,re,subprocess,urllib.request,urllib.parse,os,json
n,u=sys.argv[1:3];O='ch4/noaa/'+n;os.makedirs(O,exist_ok=True)
H={"user-agent":"Mozilla/5.0"}
if u.endswith('.mp4'):L=[u]
else:
    t=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read().decode('utf8','ignore');L=sorted({urllib.parse.urljoin(u,x) for x in re.findall(r'["\']([^"\']+\.mp4)["\']',t)})
print(L)
v=[x for x in L if 'hd' in x or '1280' in x or '1920' in x] or L
subprocess.run(['curl','-sL','--retry','3','-A','Mozilla/5.0','-o','/tmp/v.mp4',v[0]],check=True)
p=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate:format=duration,size','-of','json','/tmp/v.mp4'],capture_output=True,text=True).stdout);p['url']=v[0];json.dump(p,open(O+'/info.json','w'),indent=1);print(p)
d=float(p['format']['duration'])
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.mp4','-vf',f'fps=60/{d},scale=320:-2,tile=10x6','-frames:v','1','-q:v','3',O+'/sheet.jpg'])
for s in (sys.argv[3].split(',') if len(sys.argv)>3 else []):subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',s,'-i','/tmp/v.mp4','-frames:v','1','-q:v','1',f'{O}/{s}.jpg'])
