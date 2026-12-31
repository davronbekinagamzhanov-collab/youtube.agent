"""Живость картинки: python3 tools/pace.py ролик.mp4  (черновик тоже можно). Нормы сняты 31.12.2026 с 5 сюжетных роликов лидеров (7–74 млн просмотров)."""
import sys, subprocess, numpy as np
def pace(f):
    x = np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf','fps=30,scale=54:96','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,np.uint8).reshape(-1,96,54).astype(np.float32)[:,:66]
    d = np.abs(np.diff(x,axis=0)).mean((1,2)); w = np.convolve(d,np.ones(15)/15,'valid'); run = mx = 0
    for c in w < .6: run = run+1 if c else 0; mx = max(mx,run)
    return dict(first3=float(d[:90].mean()), median=float(np.median(d)), calm=mx/30, light=float(x.mean()))
def notes(r):
    n = []
    if r['first3'] < 6: n.append(f"начало вялое: движение {r['first3']:.1f}, у лидеров 8–14. Первый кадр уже в действии, камера летит")
    if r['median'] < 4: n.append(f"камера и герои двигаются мало: {r['median']:.1f}, у лидеров 5–11")
    if r['calm'] > 1.3: n.append(f"кадр почти стоит {r['calm']:.1f} с подряд, можно до 1,2")
    if r['light'] < 100: n.append(f"темновато: {r['light']:.0f}, у лидеров 108–129. Ночь синяя, а не чёрная")
    return n
if __name__ == '__main__':
    r = pace(sys.argv[1]); print('ЖИВОСТЬ:', {k: round(v,1) for k,v in r.items()}); [print('смотреть', n) for n in notes(r)]
