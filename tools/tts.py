# Озвучка эпизода бесплатной моделью Kokoro: отдельный голос для каждого героя
import json, sys, os
import numpy as np, soundfile as sf
from kokoro import KPipeline
ep = sys.argv[1]
episode = json.load(open(f"episodes/{ep}.json"))
cfg = json.load(open("bible/voices.json"))
out = f"video/public/audio/{ep}"; os.makedirs(out, exist_ok=True)
pipe = KPipeline(lang_code="a")
timings = []
PRON = {"Habibi": "[Habibi](/həbˈibi/)", "habibi": "[habibi](/həbˈibi/)"}
for i, line in enumerate(episode["lines"]):
    v = cfg[line["who"]]
    if line["text"].strip(".") == "":
        timings.append(0); continue
    text = line["text"]
    for k, ph in PRON.items(): text = text.replace(k, ph)
    parts = [a for _, _, a in pipe(text, voice=v["voice"], speed=v["speed"])]
    audio = np.concatenate([np.asarray(p) for p in parts])
    sf.write(f"{out}/{i}.wav", audio, 24000)
    timings.append(round(len(audio) / 24000, 3))
json.dump(timings, open(f"{out}/timings.json", "w"))
print(ep, "озвучено:", len(timings), "реплик,", round(sum(timings), 1), "сек")
