# Кастинг голосов: одна и та же фраза разными бесплатными голосами Kokoro
import numpy as np, soundfile as sf
from kokoro import KPipeline
pipe = KPipeline(lang_code="a")
H = "[Habibi](/həbˈibi/)"  # правильное произношение «Хабиби»
M = ["am_puck", "am_fenrir", "am_echo", "am_liam", "am_eric"]
O = ["am_onyx", "am_michael", "bm_george", "bm_lewis", "am_adam"]
lines = {
  "mustafa": "Bro! What if I find one billion dollars on the road?! I'm rich! I'm SO rich!",
  "omar": f"{H}... sit down. You can't even lift it. That's ten tons of cash.",
}
SR = 24000; gap = np.zeros(int(SR * 0.7))
def say(text, voice, speed):
    return np.concatenate([np.asarray(a) for _, _, a in pipe(text, voice=voice, speed=speed)])
out = []
for i, v in enumerate(M, 1):
    out += [say(f"Mustafa, voice {i}.", "af_heart", 1.0), gap, say(lines["mustafa"], v, 1.1), gap, gap]
for i, v in enumerate(O, 1):
    out += [say(f"Omar, voice {i}.", "af_heart", 1.0), gap, say(lines["omar"], v, 0.95), gap, gap]
sf.write("casting.wav", np.concatenate(out), SR)
print("ok")
