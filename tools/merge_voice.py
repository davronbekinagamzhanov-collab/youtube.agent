"""Перезапись одной реплики: берём новую, остальные оставляем старые. merge_voice.py <ep> <old_dir> <номер>"""
import json, sys, shutil
ep, old, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); d = f"video/public/audio/{ep}"
T, W = json.load(open(f"{d}/timings.json")), json.load(open(f"{d}/words.json"))
OT, OW = json.load(open(f"{old}/timings.json")), json.load(open(f"{old}/words.json"))
OT[n], OW[n] = T[n], W[n]
for i in range(len(OT)):
    if i != n: shutil.copy(f"{old}/{i}.wav", f"{d}/{i}.wav")
json.dump(OT, open(f"{d}/timings.json", "w")); json.dump(OW, open(f"{d}/words.json", "w"))
