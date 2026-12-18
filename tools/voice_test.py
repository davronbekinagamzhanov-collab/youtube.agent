"""Сравнение голосов: VoxCPM2 и Qwen3-TTS (оба Apache-2.0), CPU. Пишет tests/voices/*.wav"""
import os, sys, time, soundfile as sf
os.makedirs("tests/voices", exist_ok=True)
LINES = {
 "mustafa": ("A young American guy, about 18, shocked and excited, voice cracking with panic",
             "Wait. Wait, wait, wait. I just won a hundred million dollars? At eighteen?!"),
 "omar": ("A calm, smart young man, dry sarcastic humor, clear storyteller voice, slightly deep",
          "Congratulations. Now watch the government take almost half of it."),
}
which = sys.argv[1]
if which == "voxcpm":
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
    for k, (d, t) in LINES.items():
        t0 = time.time(); w = m.generate(text=f"({d}){t}", cfg_value=2.0, inference_timesteps=10, seed=42)
        sf.write(f"tests/voices/voxcpm2_{k}.wav", w, m.tts_model.sample_rate); print(k, "sec", round(time.time()-t0))
else:
    import torch
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    for k, (d, t) in LINES.items():
        t0 = time.time(); w, sr = m.generate_voice_design(text=t, language="English", instruct=d)
        sf.write(f"tests/voices/qwen3_{k}.wav", w[0], sr); print(k, "sec", round(time.time()-t0))
