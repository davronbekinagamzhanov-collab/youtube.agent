# changed.py oldfilm newfilm : frames that look different -> list for the patch input of film.yml
import subprocess,sys,numpy as np
nf=int(subprocess.check_output([sys.argv[2]]));n=135*240*3;P=[subprocess.Popen([b,'135','240','0',str(nf)],stdout=subprocess.PIPE) for b in sys.argv[1:3]];o=[]
for i in range(nf):
    a,b=[np.frombuffer(p.stdout.read(n),np.uint8).astype(int) for p in P]
    if np.abs(a-b).max()>3:o.append(i)
print(*o)
