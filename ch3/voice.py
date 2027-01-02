"""Голоса картин: Qwen3-TTS VoiceDesign (Apache-2.0), голос по описанию. python ch3/voice.py s001 <seed>"""
import json,sys,os,time,torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
from huggingface_hub import snapshot_download
ep,seed=sys.argv[1],int(sys.argv[2]);S=json.load(open(f"ch3/{ep}/script.json"));os.makedirs("/tmp/v",exist_ok=True)
for a in range(6):
    try:p=snapshot_download("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign");break
    except Exception as e:print(e);time.sleep(30)
m=Qwen3TTSModel.from_pretrained(p,device_map="cpu",dtype=torch.float32)
for k,x in S["parts"].items():
    torch.manual_seed(seed*100+7);w,sr=m.generate_voice_design(text=x["t"],language="English",instruct=S["host"] if x["v"]=="host" else x["v"]);sf.write(f"/tmp/v/{k}_{seed}.wav",w[0],sr);print(k,len(w[0])/sr,flush=True)
