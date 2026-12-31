# Контролёр: проверяет готовый ролик без токенов Claude. python tools/qa.py final.mp4 plan.json  -> 0 хорошо, 1 брак
import sys,json,subprocess,re,numpy as np
F=sys.argv[1];P=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {};bad=[];warn=[]
sh=lambda c:subprocess.run(c,capture_output=True)
i=json.loads(sh(['ffprobe','-v','error','-show_streams','-show_format','-of','json',F]).stdout);v=[s for s in i['streams'] if s['codec_type']=='video'];a=[s for s in i['streams'] if s['codec_type']=='audio'];D=float(i['format']['duration'])
if not v or (v[0]['width'],v[0]['height'])!=(1080,1920):bad.append('размер не 1080x1920')
if not a:bad.append('нет звука')
if not 20<=D<=75:bad.append(f'длина {D:.1f} с, нужно 20–75')
r=sh(['ffmpeg','-hide_banner','-i',F,'-af','ebur128=peak=true,silencedetect=n=-45dB:d=1.5','-f','null','-']).stderr.decode()
q=re.findall(r'I:\s+(-?[\d.]+) LUFS',r);L=float(q[-1]) if q else -99
if a and not -16.5<=L<=-12:bad.append(f'громкость {L} LUFS, нужно около -14')
if 'silence_start' in r:bad.append('тишина дольше 1,5 с')
x=np.frombuffer(sh(['ffmpeg','-loglevel','error','-i',F,'-vf','scale=54:96','-f','rawvideo','-pix_fmt','gray','-']).stdout,np.uint8).reshape(-1,96,54).astype(np.float32)
flat=[k for k in range(len(x)) if x[k].std()<4]
if flat:bad.append(f'пустые кадры: {flat[:12]}')
d=np.abs(np.diff(x,axis=0)).mean((1,2));run=0;mx=0
for q in d:run=run+1 if q<.02 else 0;mx=max(mx,run)
if mx>45:bad.append(f'картинка стоит {mx/30:.1f} с')
cuts=[int(s*30) for s in P.get('start',[])];j=[(int(k+1),round(float(d[k]),1)) for k in np.argsort(-d)[:40] if d[k]>28 and not any(abs(k+1-c)<4 for c in cuts)]
if j:warn.append(f'резкие смены не на репликах, посмотреть глазами: {j}')
if x[:3].mean()<18:warn.append('первый кадр тёмный')
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pace import pace,notes
pr=pace(F);warn+=notes(pr);print('живость',{k:round(v,1) for k,v in pr.items()})
print('КОНТРОЛЁР:',f'{D:.1f} с, {L} LUFS, кадров {len(x)}');[print('БРАК',b) for b in bad];[print('смотреть',w) for w in warn];sys.exit(bool(bad))
