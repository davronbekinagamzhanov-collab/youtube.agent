import sys,json,subprocess,glob,os
ep=sys.argv[1];fr=float(sys.argv[2]) if len(sys.argv)>2 else .5;rng=eval(sys.argv[3]) if len(sys.argv)>3 else None
H=os.path.dirname(os.path.abspath(__file__));T=json.load(open(f"{H}/../episodes/{ep}/timing.json"))["beats"];ix=rng or range(len(T));ts=[]
for i in ix:
    s=T[i-1]["e"]-.12 if i else 0;ts.append(str(round(s+(T[i]["e"]-.12-s)*fr,2)))
d="/tmp/st";subprocess.run(f"rm -rf {d}",shell=True);r=subprocess.run(["node",H+"/render.mjs",ep,"stills",",".join(ts),d],capture_output=True,text=True);print(r.stdout[-1500:],r.stderr[-500:])
subprocess.run(f"ffmpeg -y -loglevel error -i {d}/%03d.jpg -vf scale=480:-1,tile=4x6 /tmp/sheet%d.jpg",shell=True)
