#!/bin/bash
# build.sh ep033 audio_dir out.mp4 [w h]   — one command from script+voice to finished Short
set -euo pipefail
cd "$(dirname "$0")"; EP=$1; AUD=$(realpath "$2"); OUT=$(realpath -m "$3"); W=${4:-1080}; H=${5:-1920}
WD=work/$EP; mkdir -p $WD; python3 prep.py ../episodes/$EP.json "$AUD" $WD
python3 mix.py ../episodes/$EP.json "$AUD" $WD $WD/mix.wav
${CXX:-clang++} -std=c++20 -O3 -march=native -ffast-math -I$WD episodes/$EP.cpp -o $WD/render
NF=$(python3 -c "import json;print(json.load(open('$WD/plan.json'))['nf'])"); C=$(nproc); rm -f $WD/p*.mp4 $WD/list.txt
for ((k=0;k<C;k++)); do a=$((NF*k/C)); b=$((NF*(k+1)/C))
 ( $WD/render $W $H $a $((b-a)) | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s ${W}x$H -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p $WD/p$k.mp4 ) & echo "file 'p$k.mp4'" >> $WD/list.txt; done; wait
ffmpeg -y -loglevel error -f concat -safe 0 -i $WD/list.txt -i $WD/mix.wav -vf "ass=$WD/captions.ass:fontsdir=../video/public/fonts" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
echo done "$OUT"
