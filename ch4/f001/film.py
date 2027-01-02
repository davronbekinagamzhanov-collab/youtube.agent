"""Планы первой минуты. python3 film.py план вых_папка ширина сэмплы кадр0 шаг [последний]   (24 к/с; длины в shots.json)"""
import sys,os,json;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,time;from world import *
name,out,W,SMP,F0,ST=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]);D=json.load(open(H+'/shots.json'));DUR=D[name];NF=round(DUR*24);FS=24
ONLY=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else None
os.makedirs(out,exist_ok=True);sc=reset();co,cam=setup(sc,W,round(W*9/16),SMP)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))));mixv=lambda a,b,u:Vector(a).lerp(Vector(b),u)
def shake(t,a,f=9):return Vector([a*(math.sin(f*t*1.3+k*2.1)+.6*math.sin(f*t*2.7+k*4.4)) for k in range(3)])
Z0=1.47
def sub(z=Z0,lamps=900,beams=.05):
    A,P=alvin();A.location=(0,0,z);L=[]
    for y,d in((-.62,(1,-.30,-.34)),(0,(1,0,-.30)),(.62,(1,.22,-.32))):
        L.append(spot(A,(1.24,y,.87),d,lamps,64))
        if beams:beam(A,(1.24,y,.87),d,8,3.1,beams)
    return A,P,L
def world_(key=420,rim=420,c=(0,0,1.2)):
    s,h=seabed();area((2+c[0],-8+c[1],6.5),c,key,3,(.50,.78,1));area((-6+c[0],5+c[1],5),c,rim,2.2,(.35,.66,1));return s,h
cm=lambda:simple('coralm',(.80,.50,.36),.7,bump=(40,.4,.01));rm=lambda:simple('rockm',(.15,.125,.095),.95,bump=(5,.9,.05))
def dress(h,near=True):
    c=cm();r=rm()
    coral((4.1,-2.3,h(4.1,-2.3)-.05),1.15,1,c);coral((4.7,-3.0,h(4.7,-3.0)-.05),.7,4,c);coral((6.5,1.2,h(6.5,1.2)),.9,7,c)
    for x,y,s,k in((5.6,-4.4,.42,3),(3.3,2.9,.5,5),(-4,-5.5,.7,8),(8.5,-1.5,.8,9),(-2.5,-3.6,.22,11),(2.2,-4.9,.18,12)):rock((x,y,h(x,y)),(s*1.3,s,s*.6),k,r)
PT=Vector((.98,0,0));_p,_n=hullpt(.98,-.02);PORT=_p+Vector((0,0,Z0));PN=_n
HIT,HN=hullpt(.90,SEAM+.01)
def stuckdir():
    d=(-HN*.80+Vector((.62,0,.10))).normalized();return d
def orient(r,d,roll=0):r.rotation_euler=(d.to_track_quat('X','Z').to_matrix()@Matrix.Rotation(roll,3,'X')).to_euler()
def stick(f,A,t,amp=.30,fr=2.6,extra=0):
    d=stuckdir();w=.5+.5*math.sin(1.7*t+.6);d=(d+Vector((.05*math.sin(5.3*t),0,.10*math.sin(3.1*t)+.04*extra))).normalized();orient(f.root,d,.18*math.sin(4.1*t));f.root.location=A.matrix_world.to_translation()+HIT-d*.03;f.pose(t,amp*(.45+.75*w),fr,.30*math.sin(2.2*t),.16*math.sin(1.4*t+1))
def sn(c,n=900,r=6):
    s=snow(c,n,r);return lambda t:setattr(s,'location',(.05*t,.12*t,-.06*t))

if name=='wide': # аппарат на дне, шесть минут после посадки
    s,h=world_(560,520);dress(h);A,P,L=sub();S=sn((3,-4,2),1500,7)
    def anim(t):u=t/DUR;cam.lens=30;look(co,mixv((7.4,-7.6,1.05),(5.9,-6.9,1.25),ss(-.2,1.1,u)),(.5,-.5,1.55));S(t)
elif name in('window','moves'): # вид из правого окна: ил, коралл и «камень»
    s,h=world_(300,160,(6,-6,0));dress(h);A,P,L=sub();S=sn((4,-6,1.5),1500,6);eye=PORT+PN*.15;f=Fish();lay=Vector((7.2,-7.8,0));lay.z=h(lay.x,lay.y)+.16
    spot(None,eye+Vector((0,0,.5)),lay-eye,2600,42);to=(eye-lay);yaw0=math.atan2(to.y,to.x)+1.9
    r0=rock((lay.x+.9,lay.y-.9,h(lay.x+.9,lay.y-.9)),(.55,.5,.25),21,rm());PF=puffs(16) if name=='moves' else []
    mud=Vector((lay.x,lay.y,lay.z-.1))
    def anim(t):
        if name=='window':
            f.root.location=lay-Vector((0,0,.10));f.root.rotation_euler=(.35,0,yaw0);f.pose(0,.03,.1,.25);u=t/DUR;cam.lens=27+13*ss(.45,1,u);look(co,eye+shake(t,.002,2),mixv((4.6,-3.4,.55),(lay.x,lay.y,lay.z+.1),ss(.35,.95,u)));S(t)
        else:
            t1=DUR-1.25;a=ss(.15,.9,t);b=ss(.75,t1+.1,t);z=max(0,(t-t1)/(DUR-t1));g=z**2.3
            p=lay+Vector((0,0,.95*b));hit=eye+Vector((.05,-.0,-.34));p=p.lerp(hit,g*.985);d0=Vector((math.cos(yaw0),math.sin(yaw0),0));d1=(hit-p).normalized();d=d0.lerp(d1,ss(.5,t1,t)).normalized();orient(f.root,d,.35*(1-a));f.root.location=p;f.pose(t,.05+.10*b+.10*min(1,z*3),1.6+1.6*min(1,z*2),.25*(1-a))
            for i,(o,al,w,w0) in enumerate(PF):
                q=ss(.15+.05*i,.9+.05*i,t);r=np.random.default_rng(i);c=mud+Vector((r.uniform(-.9,.9),r.uniform(-.9,.9),.1+.55*q*r.uniform(.4,1.5)));o.location=c;s_=(.35+1.0*q)*r.uniform(.7,1.3);o.scale=(s_,s_*.8,1);o.rotation_euler=(co.location-c).to_track_quat('Z','Y').to_euler();al.default_value=.85*q*(1-.45*ss(2,4,t));w.default_value=w0+t*.25
            cam.lens=40-9*g;look(co,eye+shake(t,.003+.01*z,3),lay.lerp(f.root.location,.55+.45*min(1,z*2)) if t>.4 else lay+Vector((0,0,.1*a)));S(t)
elif name=='roll': # чуть вперёд: лыжи поднимают муть
    s,h=world_(560,520);dress(h);A,P,L=sub();S=sn((2,-3,1.5),1100,5);PF=puffs(18)
    def anim(t):
        x=.9*ss(.1,DUR,t);A.location=(x,0,Z0+.05*ss(0,.7,t));P.rotation_euler=(t*14,0,0);cam.lens=34;look(co,(3.0,-4.9,.55),(1.1+x*.6,-.5,.95))
        for i,(o,al,w,w0) in enumerate(PF):
            r=np.random.default_rng(i+40);a=.06*i;q=ss(a,a+1.6,t);c=Vector((x-.2-r.uniform(0,2.4),-.5-r.uniform(0,1.3)*(.4+q),.10+.45*q*r.uniform(.3,1.2)));o.location=c;s_=(.25+.75*q)*r.uniform(.7,1.3);o.scale=(s_*1.3,s_*.7,1);o.rotation_euler=(co.location-c).to_track_quat('Z','Y').to_euler();al.default_value=.8*q;w.default_value=w0+t*.2
        S(t)
elif name=='strike':
    s,h=world_(620,620,(1,-1.5,1.2));A,P,L=sub();A.location.x=.9;S=sn((2,-3,1.5),1200,4);f=Fish();TH=.42
    def anim(t):
        bpy.context.view_layer.update();d=stuckdir();base=A.matrix_world.to_translation()+HIT
        if t<TH:u=(TH-t)/TH;f.root.location=base-d*(.03+4.6*u);orient(f.root,d);f.pose(t,.13,3.4);k=0
        else:stick(f,A,t,.42,4.2);k=math.exp(-(t-TH)*4.5)
        A.rotation_euler=(.035*k*math.sin(30*(t-TH)),0,.02*k);cam.lens=31;look(co,Vector((3.9,-3.7,1.05))+shake(t,.05*k,38),(1.5,-1.35,1.18),.03*k*math.sin(44*t));S(t)
elif name in('stuck','seam','thrash'):
    s,h=world_(560,620,(1,-1.5,1.2));A,P,L=sub();A.location.x=.9;S=sn((1.6,-2.6,1.3),1100,3.5);f=Fish();w=spot(None,PORT+Vector((.9,0,0))+PN*.02,PN+Vector((0,0,-.15)),38,120,(1,.62,.30));
    C={'stuck':(38,(3.55,-3.15,1.45),(3.15,-2.95,1.40),(1.75,-1.35,1.25)),'seam':(62,(2.75,-2.15,1.42),(2.45,-1.95,1.36),(1.86,-1.02,1.20)),'thrash':(30,(.2,-4.6,.75),(.5,-4.3,.9),(1.45,-1.35,1.25))}[name]
    def anim(t):
        bpy.context.view_layer.update();stick(f,A,t+(3 if name=='seam' else 7 if name=='thrash' else 0),.36 if name!='seam' else .26,3.0);b=abs(math.sin(3*t))**6;A.rotation_euler=(.006*math.sin(7*t),0,.004*math.sin(5*t));cam.lens=C[0];look(co,mixv(C[1],C[2],ss(0,1,t/DUR))+shake(t,.006+.012*b,7),C[3]);S(t)
elif name=='leak': # внутри: приборная доска, загорается лампа
    dk=simple('panel',(.10,.115,.11),.42,.5,f=False,bump=(30,.06,.002));bl=simple('bk',(.012,.012,.013),.35,f=False);mt=simple('mt',(.5,.5,.48),.25,1,f=False);wh=simple('wh',(.75,.72,.62),.6,0,(1,.75,.45),.25,f=False);red=simple('red',(.25,.01,.008),.18,0,(1,.03,.012),0,f=False,coat=1);am=simple('am',(.5,.25,.03),.3,0,(1,.5,.08),1.5,f=False);gr=simple('gr',(.03,.2,.05),.3,0,(.1,1,.25),.5,f=False)
    obj('p',[(-2,0,-1.4),(2,0,-1.4),(2,0,1.4),(-2,0,1.4)],[(0,1,2,3)],dk,False);fr=(0,-1,0);r=np.random.default_rng(4)
    for x in(-1.05,-.62,.72,1.15):
        for z in(-.42,.34):
            torus((x,-.02,z),fr,.165,.018,mt);disc((x,-.012,z),fr,.16,bl)
            for k in range(11):a=math.radians(220-26*k);tube((x+.135*math.cos(a),-.016,z+.135*math.sin(a)),(x+.115*math.cos(a),-.016,z+.115*math.sin(a)),.0025,wh,n=6)
            a=math.radians(r.uniform(20,160));tube((x,-.022,z),(x+.12*math.cos(a),-.022,z+.12*math.sin(a)),.0032,wh,n=6);tube((x,-.01,z),(x,-.03,z),.012,mt)
    for i in range(9):
        x=-.36+.09*i;tube((x,-.005,-.46),(x,-.03,-.46),.016,mt);tube((x,-.02,-.46),(x+.0,-.075,-.435+.05*(r.random()<.5)),.006,mt)
    for x in(-.34,-.17,.17,.34):tube((x,0,.30),(x,-.035,.30),.022,gr if x!=.17 else am);torus((x,-.01,.30),fr,.03,.007,mt)
    LX=(0,-.0,0);torus((0,-.02,0),fr,.105,.020,mt);bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=.092,location=(0,-.02,0));o=bpy.context.object;o.scale=(1,.55,1);o.data.materials.append(red);bpy.ops.object.shade_smooth()
    def tx(s,size,x,z):
        c=bpy.data.curves.new(s,'FONT');c.body=s;c.size=size;c.align_x='CENTER';c.extrude=.001;c.offset=.002;q=bpy.data.objects.new(s,c);sc.collection.objects.link(q);q.location=(x,-.006,z);q.rotation_euler=(math.pi/2,0,0);q.data.materials.append(wh)
    tx('LEAK',.085,0,-.235)
    for s_,x,z in(('DEPTH',-1.05,.10),('TRIM',-.62,.10),('VOLTS',.72,.10),('AMPS',1.15,.10)):tx(s_,.042,x,z)
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.01,.011,.012,1);area((-1.6,-1.6,1.3),(0,0,0),22,.5,(1,.72,.42));area((1.9,-1.3,.5),(0,0,0),7,.5,(.35,.6,1))
    pl=bpy.data.lights.new('r','POINT');pl.color=(1,.05,.02);pl.shadow_soft_size=.08;po=bpy.data.objects.new('r',pl);sc.collection.objects.link(po);po.location=(0,-.16,0);em=red.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];cam.dof.use_dof=True;cam.dof.aperture_fstop=1.4
    ON=.45
    def anim(t):
        on=0 if t<ON else (1 if (t-ON)%.62<.40 else .06);em.default_value=9*on;pl.energy=14*on;cam.lens=50;p=mixv((.28,-1.75,.10),(.08,-1.18,.02),ss(0,1,t/DUR));look(co,p+shake(t,.004,6),(0,0,-.03),.03);cam.dof.focus_distance=p.length
elif name=='ascent': # главная сцена: вверх вместе с рыбой
    s,h=world_(420,300,(1,-1,0));dress(h);A,P,L=sub();S0=snow((2,-4,6),5200,11);f=Fish();kl=area((5,-8,9),(0,0,5),900,4,(.45,.75,1));PF=puffs(12);w=spot(A,PORT-Vector((0,0,Z0))+PN*.02,PN,38,120,(1,.62,.30))
    def anim(t):
        z=.55*ss(0,1.4,t)+.95*max(0,t-.7);A.location=(.9,0,Z0+z);A.rotation_euler=(.02*math.sin(1.3*t),-.05*ss(0,2,t),.03*math.sin(.9*t));bpy.context.view_layer.update();stick(f,A,t+1,.34,2.4);P.rotation_euler=(t*6,0,0)
        cz=.7+z*.80;p=mixv((4.9,-5.3,cz),(4.0,-4.5,cz),ss(0,1,t/DUR));cam.lens=29;look(co,p+shake(t,.008,3),(1.2,-.9,Z0+z*.985-.05));kl.location=(5,-8,7+z);kl.rotation_euler=(Vector((.9,0,Z0+z))-kl.location).to_track_quat('-Z','Y').to_euler();S0.location=(0,.1*t,-.05*t)
        for i,(o,al,ww,w0) in enumerate(PF):
            r=np.random.default_rng(i+70);q=ss(0,2.5,t);c=Vector((.9-r.uniform(-1.2,2.6),-r.uniform(-.8,1.8),.15+.8*q*r.uniform(.3,1)));o.location=c;s_=(.5+1.2*q)*r.uniform(.7,1.2);o.scale=(s_*1.3,s_*.8,1);o.rotation_euler=(co.location-c).to_track_quat('Z','Y').to_euler();al.default_value=.7*ss(0,.8,t)*(1-.4*q);ww.default_value=w0+t*.2
elif name=='eye': # глаз рыбы у самого окна
    world_(260,700,(1,-1,7));A,P,L=sub(9,500,0);S=sn((2,-2.2,8.8),800,2.5);f=Fish();w=spot(A,PORT-Vector((0,0,Z0))+PN*.03,PN+Vector((-.5,0,-.3)),60,130,(1,.60,.28))
    def anim(t):
        bpy.context.view_layer.update();stick(f,A,.35*t+2,.16,1.5);f.root.update_tag();bpy.context.view_layer.update();e=f.root.matrix_world@Vector((-.165,-.09,.03));d=stuckdir();side=Vector((d.y,-d.x,0)).normalized();p=e+side*mixv((1.25,0,0),(.78,0,0),ss(0,1,t/DUR)).x+d*.34+Vector((0,0,.10));cam.lens=50;look(co,p+shake(t,.003,2),e-d*.05);cam.dof.use_dof=True;cam.dof.focus_distance=(e-p).length;cam.dof.aperture_fstop=2.8;S(t)
elif name=='far': # крошечный свет в чёрной воде
    A,P,L=sub(0,1400,.10);S0=snow((0,0,0),4200,13);f=Fish();area((6,-9,7),(0,0,0),1500,4,(.42,.7,1));area((-7,6,4),(0,0,0),700,3,(.3,.6,1))
    def anim(t):
        u=ss(0,1,t/DUR);A.rotation_euler=(.03*math.sin(t),-.06,.35+.05*t);bpy.context.view_layer.update();Mx=A.matrix_world;d=(Mx.to_3x3()@stuckdir()).normalized();orient(f.root,d,.15*math.sin(4*t));f.root.location=Mx@HIT-d*.03;f.pose(t,.3,2.2,.2*math.sin(2*t));cam.lens=30;look(co,mixv((8.5,-11,-2.6),(12.5,-17,-4.6),u),(0,0,1.6*u));S0.location=(0,0,-.9*t)
fr=ONLY if ONLY else range(F0,NF,ST)
for i in fr:
    anim(i/FS);sc.render.filepath=f'{out}/{i:04d}.png';sc.cycles.seed=i;t0=time.time();bpy.ops.render.render(write_still=True);print('FRAME',name,i,round(time.time()-t0,1),flush=True)
