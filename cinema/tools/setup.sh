#!/bin/bash
# setup.sh epNNN : cloud session, once per run. Blender python in ~/bl, voices in ~/w/aud, timeline + captions + sound
set -e; EP=$1; R=$(cd "$(dirname "$0")/../.."; pwd); W=~/w; mkdir -p $W/aud $W/t $W/m; cd /
[ -x ~/bl/bin/python ] || uv venv -p 3.13 ~/bl; WH=/usr/local/share/bpy-wheel; ~/bl/bin/python -c 'import numpy,PIL,importlib.util as u;assert u.find_spec("bpy")' 2>/dev/null || uv pip install -p ~/bl/bin/python $([ -d $WH ] && echo --find-links $WH) bpy==5.3.1 numpy pillow
cd $R; git fetch -q --depth 1 origin +refs/heads/renders:refs/remotes/origin/renders
rm -f $W/aud/*; for f in $(git ls-tree --name-only origin/renders audio/$EP/); do git show origin/renders:$f > $W/aud/$(basename $f); done
P=~/bl/bin/python; $P show/prep.py episodes/$EP.json $W/aud $W/t; cp $W/t/timeline.hpp cinema/$EP/timeline.hpp
$P cinema/$EP/camui.py $W/t/plan.json $W/t/captions.ass $W/t/all.ass; $P show/mix.py episodes/$EP.json $W/aud $W/t $W/mix.wav
PY=$P bash cinema/$EP/assets.sh $W/m; echo ready
