#!/bin/bash
# blend.sh epNNN width "frames" samples : real Blender frames -> ~/w/b.png (about 20 s a frame at 360)
EP=$1; R=$(cd "$(dirname "$0")/../.."; pwd); W=~/w; cd $R
clang++ -std=c++20 -O2 -march=native -ffast-math -Icinema/$EP cinema/$EP/film.cpp -o $W/film 2>&1 | grep error && exit 1
rm -rf $W/d $W/o; mkdir -p $W/d $W/o; for f in $3; do DUMP=$W/d $W/film 540 960 $f 1; done; cd /
for f in $3; do echo $f; done | xargs -P 2 -I{} sh -c "~/bl/bin/python -I $R/cinema/$EP/film.py $W/d $W/m $W/o $2 ${4:-10} {} \$(({}+1)) 2>&1 | grep -E 'FRAME|Error|line ' "
cd $W/o; n=$(ls *.png|wc -l); c=$((n<6?n:6)); cat *.png | ffmpeg -loglevel error -y -f image2pipe -i - -vf "scale=360:-1,tile=${c}x$(((n+c-1)/c))" -frames:v 1 $W/b.png
