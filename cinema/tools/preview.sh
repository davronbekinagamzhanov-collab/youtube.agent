#!/bin/bash
# preview.sh epNNN "frames" : fast sheet from our own engine (layout, poses) -> ~/w/p.png.  frames "all" -> ~/w/prev.mp4 + list of jumps
EP=$1; R=$(cd "$(dirname "$0")/../.."; pwd); W=~/w; cd $R
clang++ -std=c++20 -O2 -march=native -ffast-math -Icinema/$EP cinema/$EP/film.cpp -o $W/film 2>&1 | grep -A3 "error" && exit 1
if [ "$2" = all ]; then NF=$($W/film); $W/film 270 480 0 $NF | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 270x480 -r 30 -i - -c:v libx264 -crf 16 -preset veryfast $W/prev.mp4
~/bl/bin/python - <<'P'
import subprocess,numpy as np,os
r=subprocess.check_output(["ffmpeg","-loglevel","error","-i",os.path.expanduser("~/w/prev.mp4"),"-vf","scale=54:96","-f","rawvideo","-pix_fmt","gray","-"])
a=np.frombuffer(r,np.uint8).reshape(-1,96,54).astype(np.float32);d=np.abs(np.diff(a,axis=0)).mean((1,2))
print("frames",len(a),"biggest jumps (only planned cuts may be here):",[(int(i+1),round(float(d[i]),1)) for i in np.argsort(-d)[:24]])
P
exit; fi
rm -f $W/p.raw; n=0; for f in $2; do $W/film 270 480 $f 1 >> $W/p.raw; n=$((n+1)); done
ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 270x480 -i $W/p.raw -vf "tile=9x$(((n+8)/9))" -frames:v 1 $W/p.png
