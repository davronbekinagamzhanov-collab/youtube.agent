#!/usr/bin/env python3
"""Контролёр готового файла. python ch2/tools/qa.py film.mp4 long|short -> 0 годен, 1 брак"""
import sys,json,subprocess,re,numpy as np
F,K=sys.argv[1:3];L=K=="long";bad=[];warn=[];sh=lambda c:subprocess.run(c,capture_output=True)
i=json.loads(sh(["ffprobe","-v","error","-show_streams","-show_format","-of","json",F]).stdout);v=[s for s in i["streams"] if s["codec_type"]=="video"];a=[s for s in i["streams"] if s["codec_type"]=="audio"];D=float(i["format"]["duration"])
want=(1920,1080) if L else (1080,1920)
if not v or (v[0]["width"],v[0]["height"])!=want:bad.append(f"размер не {want}")
if not a:bad.append("нет звука")
elif abs(float(a[0].get("duration",D))-float(v[0].get("duration",D)))>.6:bad.append("звук и картинка разной длины")
if L and D<481:bad.append(f"{D:.0f} с: меньше 8 минут, не будет рекламы в середине")
if not L and not 15<=D<=60:bad.append(f"Short {D:.0f} с, нужно 15–60")
r=sh(["ffmpeg","-hide_banner","-i",F,"-af","ebur128=peak=true,silencedetect=n=-50dB:d=2.5","-vf","blackdetect=d=1.2:pix_th=.03,freezedetect=n=-62dB:d=3","-f","null","-"]).stderr.decode()
q=re.findall(r"I:\s+(-?[\d.]+) LUFS",r);lu=float(q[-1]) if q else -99
if not -16<=lu<=-12.5:bad.append(f"громкость {lu}")
q=re.findall(r"LRA:\s+([\d.]+) LU",r);lra=float(q[-1]) if q else 0
if L and lra<4:bad.append(f"звук плоский: LRA {lra}, нужно от 4")
for k,n in(("silence_start","тишина"),("black_start","чёрный экран"),("freeze_start","застывшая картинка")):
    m=re.findall(k+r": ?([\d.]+)",r)
    m=[x for x in m if float(x)<D-9]
    if m:bad.append(f"{n} на {m[:5]} с")
x=np.frombuffer(sh(["ffmpeg","-loglevel","error","-i",F,"-vf","fps=6,scale=64:36","-f","rawvideo","-pix_fmt","gray","-"]).stdout,np.uint8).reshape(-1,36,64).astype(np.float32);d=np.abs(np.diff(x,axis=0)).mean((1,2));cuts=int((d>18).sum())
print(f"{K}: {D:.1f} с, {lu} LUFS, LRA {lra}, движение {d.mean():.1f}, крупных смен {cuts}, свет {x.mean():.0f}")
if x[:6].mean()<25:bad.append("первый кадр тёмный")
[print("БРАК",b) for b in bad];[print("смотреть",b) for b in warn];sys.exit(bool(bad))
