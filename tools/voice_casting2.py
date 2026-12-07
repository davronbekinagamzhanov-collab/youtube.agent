"""Голосовой кастинг v2: Kokoro vs Chatterbox (эмоции).
Шаг 1 (venv kokoro):  python voice_casting2.py refs   -> cast/ref_*.wav + cast/k_*.wav
Шаг 2 (venv chatter): python voice_casting2.py chat   -> cast/c_*.wav
Шаг 3 (любой):        python voice_casting2.py mix    -> cast/casting2.wav
"""
import sys, os, glob
import numpy as np
import soundfile as sf

OUT = "cast"
os.makedirs(OUT, exist_ok=True)
SR = 24000

NARR = ("Tonight, the Moon just... disappears. No explosion. No warning. It's simply gone. "
        "And within one hour, the ocean starts acting very, very strange.")
MUST = "Wait. WAIT. Where did the Moon go?!"
MUST_T = "[gasp] Wait. WAIT. Where did the Moon go?!"
NARR_T = "Tonight, the Moon just... disappears. [sigh] No explosion. No warning. It's simply gone."


def refs():
    from kokoro import KPipeline
    p = KPipeline(lang_code="a")
    def say(text, voice, speed=1.0):
        return np.concatenate([a for _, _, a in p(text, voice=voice, speed=speed)])
    ref_txt = ("I have always wondered why the world works the way it does. "
               "Every question has an answer, if you look closely enough.")
    for v in ["am_onyx", "am_michael", "am_puck", "am_fenrir"]:
        sf.write(f"{OUT}/ref_{v}.wav", say(ref_txt, v), SR)
    sf.write(f"{OUT}/k_narr_onyx.wav", say(NARR, "am_onyx", 0.98), SR)
    sf.write(f"{OUT}/k_must_puck.wav", say(MUST, "am_puck", 1.12), SR)
    for i in range(1, 12):
        sf.write(f"{OUT}/label_{i:02d}.wav", say(f"Number {i}.", "af_heart"), SR)


def chat():
    import torch, torchaudio as ta
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cpu")
    def g(name, text, ref=None, ex=0.5, cfg=0.5):
        wav = m.generate(text, audio_prompt_path=ref, exaggeration=ex, cfg_weight=cfg)
        ta.save(f"{OUT}/c_{name}.wav", wav, m.sr)
        print("ok", name, flush=True)
    g("narr_default_calm", NARR, None, 0.5, 0.5)
    g("narr_default_drama", NARR, None, 0.8, 0.3)
    g("narr_onyx_drama", NARR, f"{OUT}/ref_am_onyx.wav", 0.7, 0.4)
    g("narr_michael_drama", NARR, f"{OUT}/ref_am_michael.wav", 0.7, 0.4)
    g("must_puck_hype", MUST, f"{OUT}/ref_am_puck.wav", 1.0, 0.3)
    g("must_fenrir_hype", MUST, f"{OUT}/ref_am_fenrir.wav", 1.0, 0.3)
    try:
        from chatterbox.tts_turbo import ChatterboxTurboTTS
        t = ChatterboxTurboTTS.from_pretrained(device="cpu")
        for name, text, ref in [("turbo_narr_onyx", NARR_T, "ref_am_onyx"),
                                ("turbo_must_puck", MUST_T, "ref_am_puck")]:
            wav = t.generate(text, audio_prompt_path=f"{OUT}/{ref}.wav")
            ta.save(f"{OUT}/c_{name}.wav", wav, t.sr)
            print("ok", name, flush=True)
    except Exception as e:
        print("turbo failed:", repr(e)[:300], flush=True)


def load(path):
    a, sr = sf.read(path, dtype="float32")
    if a.ndim > 1:
        a = a.mean(1)
    if sr != SR:
        import scipy.signal as ss
        a = ss.resample_poly(a, SR, sr).astype("float32")
    return a / (np.abs(a).max() + 1e-9) * 0.9


def mix():
    order = ["k_narr_onyx", "c_narr_default_calm", "c_narr_default_drama", "c_narr_onyx_drama",
             "c_narr_michael_drama", "c_turbo_narr_onyx",
             "k_must_puck", "c_must_puck_hype", "c_must_fenrir_hype", "c_turbo_must_puck"]
    gap = np.zeros(int(SR * 0.6), "float32")
    parts, n, legend = [], 1, []
    for name in order:
        f = f"{OUT}/{name}.wav"
        if not os.path.exists(f):
            continue
        parts += [load(f"{OUT}/label_{n:02d}.wav"), gap, load(f), gap, gap]
        legend.append(f"{n}: {name}")
        n += 1
    sf.write(f"{OUT}/casting2.wav", np.concatenate(parts), SR)
    open(f"{OUT}/legend.txt", "w").write("\n".join(legend) + "\n")
    print("\n".join(legend))


{"refs": refs, "chat": chat, "mix": mix}[sys.argv[1]]()
