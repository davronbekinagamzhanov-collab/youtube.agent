#!/bin/bash
# new.sh epNNN : an empty episode on top of cinema/lib. You write only cinema/epNNN/film.cpp -> scene()
set -e; R=$(cd "$(dirname "$0")/../.."; pwd); C=$R/cinema/$1; [[ "$1" =~ ^ep[0-9]{3}$ ]]; [ ! -e $C ] || { echo "$C уже есть"; exit 1; }; mkdir -p $C; cd $C
cat > film.py <<P
import os;H=os.path.dirname(os.path.abspath(__file__));f=os.path.join(H,'..','lib','render.py');__file__=f;exec(compile(open(f).read(),f,'exec'))
P
cat > camui.py <<P
import os,sys;H=os.path.dirname(os.path.abspath(__file__));f=os.path.join(H,'..','lib','camui.py');sys.argv=sys.argv[:4]+[os.path.join(H,'..','..','episodes','$1.json')];exec(compile(open(f).read(),f,'exec'))
P
printf '#!/bin/bash\nexec bash "$(dirname "$0")/../lib/finish.sh" "$@"\n' > finish.sh
cat > assets.sh <<'P'
#!/bin/bash
# what film.py loads besides geometry. Moon: MOON=1, Earth: EARTH=1 (costs seconds)
exec env MOON=0 EARTH=0 bash "$(dirname "$0")/../lib/assets.sh" "$1"
P
cat > film.cpp <<P
// $1
#include "../lib/lib.hpp"
void scene(Film& f){Stage& d=f.d;float t=f.t,p=f.p,L=f.L;
 switch(f.i){
 case 0:{light("night");nightTown(d,t,0);camPush(f,{0,2.2f,0},{0,1.5f,6.2f},{0,1.4f,5.6f});}break;
 }}
P
echo "$C готова"
