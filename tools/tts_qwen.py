"""Голос эпизода через Qwen3-TTS (Apache-2.0), CPU. Утверждено 18.12.2026.
Голоса героев постоянные: клон по эталонам bible/voices/*_ref.wav (сделаны VoiceDesign).
python tools/tts_qwen.py voice <ep>  -> /tmp/raw_<ep>/<i>.wav (дальше tts_cb.py post/words как раньше)
"""
import json, os, re, sys, time
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

ep = sys.argv[2]
episode = json.load(open(f"episodes/{ep}.json"))
cfg = json.load(open("bible/voices_qwen.json"))
raw = f"/tmp/raw_{ep}"; os.makedirs(raw, exist_ok=True)
TAGS = re.compile(r"\[[a-z ]+\]\s*", re.I)
torch.set_num_threads(os.cpu_count() or 4)
REPO = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
from huggingface_hub import snapshot_download
for attempt in range(8):  # HuggingFace иногда отвечает 429 — ждём и повторяем; потом модель берётся из кэша
    try:
        path = snapshot_download(REPO); break
    except Exception as e:
        print("hf retry", attempt, type(e).__name__, flush=True); time.sleep(30 * (attempt + 1))
else:
    raise SystemExit("HuggingFace недоступен")
m = Qwen3TTSModel.from_pretrained(path, device_map="cpu", dtype=torch.float32)
prompts = {}
def who(w):
    v = cfg.get(w, cfg["omar"])
    return cfg[v] if isinstance(v, str) else v
SH, NS = int(os.environ.get("SHARD", 0)), int(os.environ.get("SHARDS", 1))  # озвучка по частям на разных машинах
for i, l in enumerate(episode["lines"]):
    if i % NS != SH:
        continue
    text = TAGS.sub("", l["text"]).strip()
    if text.strip(". ") == "":
        continue
    v = who(l["who"])
    if v["ref"] not in prompts:
        prompts[v["ref"]] = m.create_voice_clone_prompt(ref_audio=v["ref"], ref_text=v["ref_text"], x_vector_only_mode=False)
    t0 = time.time()
    w, sr = m.generate_voice_clone(text=text, language="English", voice_clone_prompt=prompts[v["ref"]])
    sf.write(f"{raw}/{i}.wav", w[0], sr)
    print("voiced", i, l["who"], round(time.time() - t0), "s", flush=True)
