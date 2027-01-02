"""Удержание: меряет ГОТОВЫЙ ролик по приёмам из разобранных видео (Zack D. Films, Ricks Clips, kallaway, mckeaveney).
python3 tools/hold.py final.mp4 [plan.json] [episodes/epNNN.json]   Код 1: зритель уйдёт, не выпускать."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pace import pace
def hold(F, P={}, E={}):
    run = lambda *a: subprocess.run(['ffmpeg','-loglevel','error','-i',F,*a,'-'], capture_output=True).stdout
    x = np.frombuffer(run('-vf','fps=10,scale=36:64','-f','rawvideo','-pix_fmt','rgb24'), np.uint8).reshape(-1,64,36,3).astype(np.float32)[:,:44]
    a = np.frombuffer(run('-ac','1','-ar','8000','-f','f32le'), np.float32); rms = np.sqrt(np.array([(a[i:i+800]**2).mean() for i in range(0,len(a)-800,800)])+1e-12)
    T = len(x)/10; p = pace(F); bad, ok = [], []
    def rule(good, text, fix): (ok if good else bad).append(text if good else f"{text}. {fix}")
    # 1. остановить палец
    rule(p['first3'] >= 6, f"первые 3 с: движение {p['first3']:.1f} (нужно 6+, у лидеров 8–14)", "Поступок уже идёт в нулевом кадре, камера летит к лицу")
    rule(rms[:3].max() > .05, f"звук с первой доли секунды: {rms[:3].max():.2f}", "Первое слово или удар в 0,0–0,1 с")
    # 2. новый вид: насколько кадр изменился за 2 секунды
    y = (x - x.mean((1,2,3), keepdims=True)) / (x.std((1,2,3), keepdims=True)+1); same = [(y[i]*y[i+20]).mean() > .70 for i in range(len(y)-20)]
    r = m = at = 0
    for i, c in enumerate(same):
        r = r+1 if c else 0
        if r > m: m, at = r, i
    stale = (m+20)/10 if m else 0
    rule(stale <= 4, f"один и тот же вид держится {stale:.1f} с (около {max(0,at/10-stale+2):.0f}-й секунды)", "Новый план, новый предмет или новая беда каждые 2–3 с")
    rule(p['calm'] <= 1.3, f"самая спокойная пауза {p['calm']:.1f} с", "Камера или герой не замирают дольше 1,3 с")
    rule(p['light'] >= 95, f"свет {p['light']:.0f} (у лидеров 108–129)", "Светлее лица и фон")
    # 3. тишина перед ударом: самый большой скачок громкости
    k = [rms[i:i+5].mean()/rms[max(0,i-5):i].mean() for i in range(int(len(rms)*.5), len(rms)-8)]; j = float(max(k))
    rule(j >= 2.2, f"удар после тишины во второй половине: громче в {j:.1f} раза (нужно 2,2+)", "Поле silence прямо перед biggest")
    # 4. самое большое зрелище не в начале, конец короткий
    if P: tail = T-(P['start'][-1]+P['dur'][-1]); rule(tail <= 1.3, f"после последнего слова {tail:.1f} с", "Закончить не позже 1,1 с, чтобы ролик сразу начался снова")
    if P and E.get('biggest'): q = P['start'][E['biggest']['line']]/T; rule(.55 <= q <= .9, f"главное зрелище на {q:.0%} ролика", "Место главного кадра 60–85%")
    # 5. петля: цвет и свет конца близки к началу
    e = float(np.abs(x[0].mean((0,1))-x[-1].mean((0,1))).mean()); rule(e <= 45, f"конец и начало отличаются по цвету на {e:.0f}", "Последний кадр возвращает к первому")
    return bad, ok
if __name__ == '__main__':
    J = lambda i: json.load(open(sys.argv[i])) if len(sys.argv) > i else {}
    bad, ok = hold(sys.argv[1], J(2), J(3))
    for t in ok: print('есть', t)
    for t in bad: print('УЙДУТ', t)
    print(f'УДЕРЖАНИЕ: {len(ok)} из {len(ok)+len(bad)}'); sys.exit(len(bad) > 2 or any(b.startswith('первые 3 с') for b in bad))
