# Свои звуковые эффекты и музыка — синтез кодом, без чужих авторских прав
import numpy as np, wave, os, sys
SR = 44100
out = sys.argv[1] if len(sys.argv) > 1 else "video/public/sfx"
os.makedirs(out, exist_ok=True)
def save(name, x):
    x = np.clip(x / (np.max(np.abs(x)) + 1e-9) * 0.9, -1, 1)
    with wave.open(f"{out}/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
t = lambda s: np.linspace(0, s, int(SR * s), False)
rng = np.random.default_rng(7)
# boom: низкий удар
a = t(0.9); save("boom", np.sin(2*np.pi*(55*a + 40*np.exp(-a*8)))*np.exp(-a*4) + 0.3*rng.standard_normal(len(a))*np.exp(-a*30))
# whoosh: шум с фильтром, нарастание-спад
a = t(0.5); n = rng.standard_normal(len(a)); env = np.sin(np.pi*a/0.5)**2
k = np.convolve(n, np.ones(40)/40, "same"); save("whoosh", k*env)
# pop
a = t(0.15); save("pop", np.sin(2*np.pi*(600 - 2400*a)*a)*np.exp(-a*35))
# ding
a = t(1.0); save("ding", (np.sin(2*np.pi*1320*a) + 0.5*np.sin(2*np.pi*2640*a))*np.exp(-a*5))
# scratch: «скрип пластинки»
a = t(0.45); f = 300 + 900*np.sin(2*np.pi*6*a); save("scratch", np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-a*3)*0.6 + 0.2*rng.standard_normal(len(a))*np.exp(-a*6))
# wind
a = t(1.6); n = np.convolve(rng.standard_normal(len(a)), np.ones(200)/200, "same"); save("wind", n*np.sin(np.pi*a/1.6))
# music: лёгкий бит 95 BPM + щипковые ноты в арабском ладу (хиджаз)
dur = 48; a = t(dur); mus = np.zeros(len(a)); beat = 60/95
scale = [0, 1, 4, 5, 7, 8, 10, 12]; base = 220
for i in range(int(dur/beat)):
    s = int(i*beat*SR)
    kick = t(0.25); mus[s:s+len(kick)] += (np.sin(2*np.pi*(50+80*np.exp(-kick*25))*kick)*np.exp(-kick*12))[:len(mus)-s]
    if i % 2 == 1:
        hat = t(0.06); mus[s:s+len(hat)] += 0.15*rng.standard_normal(len(hat))*np.exp(-hat*80)[:len(mus)-s]
    note = scale[(i*3 + (i//4)) % len(scale)]; fr = base*2**(note/12); pl = t(0.6)
    pluck = (np.sin(2*np.pi*fr*pl) + 0.4*np.sin(2*np.pi*2*fr*pl) + 0.2*np.sin(2*np.pi*3*fr*pl))*np.exp(-pl*7)
    if i % 2 == 0: mus[s:s+len(pl)] += 0.35*pluck[:len(mus)-s]
save("music", mus)
print("sfx ok")
# --- формат What if: тиканье, нарастание, тёмная подложка ---
a = t(0.12); save("tick", (np.sin(2*np.pi*2200*a) + 0.6*np.sin(2*np.pi*3300*a))*np.exp(-a*60) + 0.3*rng.standard_normal(len(a))*np.exp(-a*120))
a = t(2.0); f = 200 + 1600*(a/2.0)**2
n = np.convolve(rng.standard_normal(len(a)), np.ones(25)/25, "same")
save("riser", (0.5*np.sin(2*np.pi*np.cumsum(f)/SR) + n)*(a/2.0)**2.2)
# pad: 90 сек, минорные аккорды (Am - F - C - G) мягкими синусами + пульс сердца
dur = 90; a = t(dur); pad = np.zeros(len(a))
chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [130.81, 196.0, 261.63], [196.0, 246.94, 293.66]]
seg = 6.0
for k in range(int(dur/seg)):
    s = int(k*seg*SR); e = min(len(a), int((k+1)*seg*SR) + int(1.5*SR)); x = a[:e-s]
    env = np.minimum(1, x/1.5) * np.minimum(1, np.maximum(0, (seg+1.5-x)/1.5))
    for fr in chords[k % 4]:
        for det in (-0.6, 0.6):
            pad[s:e] += 0.12*np.sin(2*np.pi*(fr/2 + det)*x)*env
    pad[s:e] += 0.18*np.sin(2*np.pi*chords[k % 4][0]/4*x)*env
lfo = 0.75 + 0.25*np.sin(2*np.pi*0.1*a); pad *= lfo
beat = 60/62
for i in range(int(dur/beat)):
    s = int(i*beat*SR)
    for off, amp in ((0, 1.0), (0.22, 0.6)):
        h = t(0.2); st = s + int(off*SR)
        if st + len(h) < len(pad):
            pad[st:st+len(h)] += 0.35*amp*np.sin(2*np.pi*(48+30*np.exp(-h*30))*h)*np.exp(-h*18)
save("pad", pad)
print("whatif sfx ok")
