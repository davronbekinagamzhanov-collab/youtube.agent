"""Озвучка эпизода через Chatterbox (эмоциональный, MIT).
refs:  python tools/tts_cb.py refs <ep>   (venv с kokoro) — эталонные голоса для клонирования
voice: python tools/tts_cb.py voice <ep>  (venv с chatterbox) — сырые реплики
post:  python tools/tts_cb.py post <ep>   — чистка/компрессия/темп через ffmpeg + timings.json
"""
import json, os, sys, re, subprocess

mode, ep = sys.argv[1], sys.argv[2]
episode = json.load(open(f"episodes/{ep}.json"))
cfg = json.load(open("bible/voices_cb.json"))
out = f"video/public/audio/{ep}"
raw = f"/tmp/raw_{ep}"
REFS = "/tmp/refs"
os.makedirs(out, exist_ok=True); os.makedirs(raw, exist_ok=True); os.makedirs(REFS, exist_ok=True)
REF_TXT = ("I have always wondered why the world works the way it does. "
           "Every question has an answer, if you look closely enough.")
TAGS = re.compile(r"\[(gasp|sigh|laugh|chuckle|cough|groan|sniff|shush|clear throat)\]\s*", re.I)


def refs():
    import numpy as np, soundfile as sf
    from kokoro import KPipeline
    p = KPipeline(lang_code="a")
    need = {v["ref"] for v in cfg.values() if v.get("ref")}
    for r in need:
        a = np.concatenate([x for _, _, x in p(REF_TXT, voice=r)])
        sf.write(f"{REFS}/{r}.wav", a, 24000)


def voice():
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS
    cb = turbo = None
    for i, l in enumerate(episode["lines"]):
        v = cfg[l["who"]]
        if l["text"].strip(". ") == "":
            continue
        if v["engine"] == "turbo":
            if turbo is None:
                from chatterbox.tts_turbo import ChatterboxTurboTTS
                turbo = ChatterboxTurboTTS.from_pretrained(device="cpu")
            wav = turbo.generate(l["text"], audio_prompt_path=f"{REFS}/{v['ref']}.wav")
            sr = turbo.sr
        else:
            if cb is None:
                cb = ChatterboxTTS.from_pretrained(device="cpu")
            text = TAGS.sub("", l["text"])
            ref = f"{REFS}/{v['ref']}.wav" if v.get("ref") else None
            wav = cb.generate(text, audio_prompt_path=ref, exaggeration=v["exaggeration"], cfg_weight=v["cfg"])
            sr = cb.sr
        ta.save(f"{raw}/{i}.wav", wav, sr)
        print("voiced", i, l["who"], flush=True)


def post():
    timings = []
    for i, l in enumerate(episode["lines"]):
        src = f"{raw}/{i}.wav"
        if not os.path.exists(src):
            timings.append(0); continue
        t = cfg[l["who"]].get("tempo", 1.0)
        # чистый «вирусный» голос: срез гула, тишина по краям, компрессия, присутствие, громкость
        af = (f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
              f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
              f"atempo={t},highpass=f=85,"
              f"acompressor=threshold=-22dB:ratio=3.5:attack=4:release=90:makeup=4,"
              f"equalizer=f=3200:t=q:w=1.2:g=3,equalizer=f=200:t=q:w=1:g=1.5,"
              f"loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000")
        dst = f"{out}/{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", af, "-ac", "1", dst], check=True)
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                           "-of", "csv=p=0", dst]).decode().strip())
        timings.append(round(d, 3))
    json.dump(timings, open(f"{out}/timings.json", "w"))
    print(ep, "голос готов:", round(sum(timings), 1), "сек")


def words():
    """Тайминги каждого слова (faster-whisper, CPU) -> words.json"""
    from faster_whisper import WhisperModel
    m = WhisperModel("base.en", device="cpu", compute_type="int8")
    out_words = []
    for i, l in enumerate(episode["lines"]):
        f = f"{out}/{i}.wav"
        if not os.path.exists(f):
            out_words.append([]); continue
        segs, _ = m.transcribe(f, word_timestamps=True, language="en", beam_size=1)
        ws = []
        for sg in segs:
            for w in (sg.words or []):
                t = w.word.strip()
                if t:
                    ws.append([t, round(w.start, 3), round(w.end, 3)])
        out_words.append(ws)
    json.dump(out_words, open(f"{out}/words.json", "w"))
    print("слова с таймингами:", sum(len(x) for x in out_words))


{"refs": refs, "voice": voice, "post": post, "words": words}[mode]()
