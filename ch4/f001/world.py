"""Модели фильма 1: «Алвин» 1967 года (по фото ВМС США USN 1104098-A и снимку из архива WHOI, только как образец), меч-рыба 2,45 м, дно, кораллы, снег.
Метры. X вперёд (нос), Y влево, Z вверх. Правый борт: -Y."""
import bpy,math,numpy as np
from mathutils import Vector,Matrix,Euler
FOG=(.0030,.0125,.0300);K=.078
rng=np.random.default_rng(5)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);return bpy.context.scene
def nt(name):
    M=bpy.data.materials.new(name);M.use_nodes=True;return M,M.node_tree,M.node_tree.nodes,M.node_tree.links
def fog(M,k=None):
    """туман прямо в материале: чем дальше, тем больше цвета воды"""
    T=M.node_tree;N=T.nodes;L=T.links;o=next(n for n in N if n.type=='OUTPUT_MATERIAL');s=o.inputs['Surface'].links[0].from_socket
    c=N.new('ShaderNodeCameraData');m=N.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=-(k or K);L.new(c.outputs['View Distance'],m.inputs[0])
    e=N.new('ShaderNodeMath');e.operation='EXPONENT';L.new(m.outputs[0],e.inputs[0]);i=N.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;L.new(e.outputs[0],i.inputs[1])
    lp=N.new('ShaderNodeLightPath');g=N.new('ShaderNodeMath');g.operation='MULTIPLY';L.new(i.outputs[0],g.inputs[0]);L.new(lp.outputs['Is Camera Ray'],g.inputs[1])
    em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*FOG,1);x=N.new('ShaderNodeMixShader');L.new(g.outputs[0],x.inputs[0]);L.new(s,x.inputs[1]);L.new(em.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs['Surface']);return M
def simple(name,col,ro=.5,me=0,em=None,es=0,bump=None,f=True,coat=0):
    M,T,N,L=nt(name);p=N['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=ro;p.inputs['Metallic'].default_value=me;p.inputs['Coat Weight'].default_value=coat
    if em:p.inputs['Emission Color'].default_value=(*em,1);p.inputs['Emission Strength'].default_value=es
    if bump:
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bump[0];n.inputs['Detail'].default_value=6;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Object'],n.inputs['Vector']);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump[1];b.inputs['Distance'].default_value=bump[2];L.new(n.outputs[0],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal'])
    return fog(M) if f else M
def obj(name,V,F,mat,smooth=True,par=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if mat:me.materials.append(mat)
    if par:o.parent=par
    return o
def empty(n):
    o=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(o);return o
def tube(p0,p1,r,mat,par=None,r1=None,n=20,name='tube'):
    a,b=Vector(p0),Vector(p1);q=(b-a).to_track_quat('Z','Y');V=[];F=[];r1=r if r1 is None else r1
    for k,(c,rr) in enumerate(((a,r),(b,r1))):
        for i in range(n):t=2*math.pi*i/n;V.append(c+q@Vector((rr*math.cos(t),rr*math.sin(t),0)))
    for i in range(n):j=(i+1)%n;F.append((i,j,n+j,n+i))
    F+=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))];o=obj(name,V,F,mat,True,par);return o
def torus(c,nrm,R,r,mat,par=None,n=48,m=12):
    q=Vector(nrm).to_track_quat('Z','Y');V=[];F=[]
    for i in range(n):
        a=2*math.pi*i/n
        for j in range(m):b=2*math.pi*j/m;V.append(Vector(c)+q@Vector(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b))))
    for i in range(n):
        for j in range(m):F.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
    return obj('ring',V,F,mat,True,par)
def disc(c,nrm,R,mat,par=None,n=40):
    q=Vector(nrm).to_track_quat('Z','Y');return obj('disc',[Vector(c)+q@Vector((R*math.cos(2*math.pi*i/n),R*math.sin(2*math.pi*i/n),0)) for i in range(n)],[tuple(range(n))],mat,False,par)
def cone(c,nrm,R0,R1,d,mat,par=None,n=48):
    """раструб: от кольца R0 на поверхности вглубь до R1"""
    q=Vector(nrm).to_track_quat('Z','Y');V=[Vector(c)+q@Vector((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for r,z in((R0,0),(R1,-d)) for i in range(n)]
    return obj('cone',V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,True,par)

# ---------- «Алвин»
PX=np.array([1.42,1.40,1.33,1.18,.95,.62,.2,-.35,-1.0,-1.8,-2.6,-3.4,-4.1,-4.55,-4.75]);PR=np.array([.0,.16,.38,.64,.86,1.04,1.15,1.18,1.10,.93,.74,.56,.42,.33,.26])
SEAM=-.30
def hr(x):return np.interp(-x,-PX,PR)
def hullpt(x,z):
    """точка правого борта на высоте z и нормаль"""
    r=hr(x);bz=1.10 if z<0 else 1.;y=-math.sqrt(max(1e-4,r*r-(z/bz)**2));dr=(hr(x+.05)-hr(x-.05))/.1;n=Vector((-dr*r,y,z/bz**2)).normalized();return Vector((x,y,z)),n
def alvin():
    A=empty('alvin')
    W,T,N,L=nt('hull');p=N['Principled BSDF'];p.inputs['Roughness'].default_value=.38;p.inputs['Coat Weight'].default_value=.25
    tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sx.inputs[0])
    def math_(op,a,b=None):
        m=N.new('ShaderNodeMath');m.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):m.inputs[i].default_value=v
            else:L.new(v,m.inputs[i])
        return m.outputs[0]
    near=lambda s,v,w:math_('LESS_THAN',math_('ABSOLUTE',math_('SUBTRACT',s,v)),w)
    seam=math_('MULTIPLY',near(sx.outputs[2],SEAM,.011),math_('GREATER_THAN',sx.outputs[0],-1.6));up=math_('GREATER_THAN',sx.outputs[2],SEAM)
    vs=near(sx.outputs[0],-.72,.007);s2=math_('MULTIPLY',near(sx.outputs[2],.42,.008),math_('GREATER_THAN',sx.outputs[0],-.72));dark=math_('MINIMUM',math_('ADD',math_('ADD',seam,vs),s2),1.)
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.3;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.7;L.new(tc.outputs['Object'],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB');L.new(n.outputs[0],r.inputs[0]);E=r.color_ramp.elements;E[0].position=.30;E[0].color=(.34,.34,.30,1);E[1].position=.56;E[1].color=(.74,.75,.71,1)
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(dark,mx.inputs[0]);L.new(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.006,.007,.008,1);L.new(mx.outputs[2],p.inputs['Base Color'])
    b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.9;b.inputs['Distance'].default_value=.02;b.invert=True;L.new(dark,b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal']);fog(W)
    white=simple('white',(.72,.73,.69),.4,bump=(6,.15,.01));steel=simple('steel',(.45,.47,.48),.28,1);blk=simple('blk',(.012,.014,.016),.45);glass=simple('glass',(.01,.012,.014),.05,0,(1,.62,.28),1.6)
    # корпус
    n=220;xs=np.concatenate([np.linspace(1.42,.2,70),np.linspace(.17,-4.75,90)]);V=[];F=[];HO=[(hullpt(.98,-.02)[0],.335),(Vector((.98,-hullpt(.98,-.02)[0].y,-.02)),.335),(Vector((1.30,0,-.28)),.37)]
    for x in xs:
        R=hr(x)
        for i in range(n):
            a=2*math.pi*i/n;y,z=R*math.cos(a),R*math.sin(a)*(1.10 if math.sin(a)<0 else 1);V.append((x,y,z))
    for k in range(len(xs)-1):
        for i in range(n):
            j=(i+1)%n;c=Vector(V[k*n+i])
            if any((c-h).length<r for h,r in HO):continue
            F.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    obj('hull',V,F,W,True,A)
    # брюхо: обтекатель балласта
    V=[];F=[];q=np.linspace(.75,-3.3,24)
    for x in q:
        t=(x+3.3)/4.05;w=.42*math.sin(math.pi*min(1,max(0,t)))**.5+.02;zt=-hr(x)*.92;zb=-hr(x)*1.1-.17*math.sin(math.pi*t)**.6
        V+=[(x,w,zt),(x,w*.75,zb),(x,-w*.75,zb),(x,-w,zt)]
    for k in range(len(q)-1):
        for i in range(3):F.append((k*4+i,k*4+i+1,k*4+5+i,k*4+4+i))
    obj('skeg',V,F,W,True,A)
    # рубка
    V=[];F=[];lev=[(0.78,.98,-.62,.50),(1.2,.86,-.56,.43),(1.7,.72,-.50,.36),(2.12,.60,-.46,.31),(2.2,.52,-.42,.25)];m=40
    for z,xf,xb,w in lev:
        for i in range(m):
            a=2*math.pi*i/m;c,s=math.cos(a),math.sin(a);ex=.55;V.append(((xf+xb)/2+(xf-xb)/2*math.copysign(abs(c)**ex,c),w*math.copysign(abs(s)**ex,s),z))
    for k in range(len(lev)-1):
        for i in range(m):j=(i+1)%m;F.append((k*m+i,k*m+j,(k+1)*m+j,(k+1)*m+i))
    F.append(tuple(range((len(lev)-1)*m,len(lev)*m)));obj('sail',V,F,white,True,A)
    tube((-.1,0,2.2),(-.1,0,2.34),.27,steel,A);tube((.35,0,2.2),(.35,0,2.9),.012,blk,A)
    # надписи
    def text(s,size,loc,rot,mat):
        c=bpy.data.curves.new(s,'FONT');c.body=s;c.size=size;c.align_x='CENTER';c.extrude=.002;c.offset=.006;o=bpy.data.objects.new(s,c);bpy.context.scene.collection.objects.link(o);o.parent=A;o.location=loc;o.rotation_euler=rot;o.data.materials.append(mat);return o
    for s,z in(("ALVIN",1.30),):
        for sd in(-1,1):text(s,.25,(.16,sd*.425,z),(math.radians(90-sd*-7 if sd<0 else 90+7),0,0 if sd<0 else math.pi),blk)
    # иллюминаторы: раструб, стальное кольцо, светящееся окно
    for x,z,sd in((.98,-.02,-1),(.98,-.02,1)):
        P,nr=hullpt(x,z);P.y*=-sd;nr.y*=-sd
        if sd<0:A['port']=tuple(P);A['pn']=tuple(nr)
        o=P+nr*.035;torus(o-nr*.035,nr,.345,.042,white,A);cone(o,nr,.32,.17,.16,simple('cn%d'%sd,(.5,.52,.5),.5),A);torus(o-nr*.13,nr,.15,.022,steel,A);disc(o-nr*.145,nr,.145,blk,A);disc(o-nr*.14,nr,.062,glass,A)
        for i in range(10):
            q=nr.to_track_quat('Z','Y');a=2*math.pi*i/10;c=o-nr*.115+q@Vector((.15*math.cos(a),.15*math.sin(a),0));tube(c,c+nr*.018,.009,steel,A,n=8)
    # большое переднее окно-тоннель
    nr=Vector((.93,0,-.30)).normalized();P=Vector((1.30,0,-.28));torus(P,nr,.39,.045,white,A);cone(P+nr*.02,nr,.35,.20,.28,simple('cnf',(.5,.52,.5),.5),A);disc(P-nr*.2,nr,.2,blk,A);disc(P-nr*.19,nr,.08,glass,A)
    # винт в кольце, боковые винты
    V=[];F=[]
    for r,x in((.66,-4.45),(.70,-4.7),(.66,-5.1),(.61,-5.1),(.62,-4.7),(.60,-4.45)):
        V+=[(x,r*math.cos(2*math.pi*i/48),r*math.sin(2*math.pi*i/48)) for i in range(48)]
    for k in range(6):
        for i in range(48):F.append((k*48+i,k*48+(i+1)%48,((k+1)%6)*48+(i+1)%48,((k+1)%6)*48+i))
    obj('duct',V,F,white,True,A)
    for i in range(4):a=i*math.pi/2+.78;tube((-4.5,.2*math.cos(a),.2*math.sin(a)),(-4.7,.66*math.cos(a),.66*math.sin(a)),.02,white,A)
    Pp=empty('prop');Pp.parent=A;Pp.location=(-4.85,0,0);tube((.2,0,0),(-.12,0,0),.10,steel,Pp,.05)
    for i in range(3):
        a=2*math.pi*i/3;u=Vector((0,math.cos(a),math.sin(a)));t=Vector((0,-math.sin(a),math.cos(a)));obj('bl',[u*.07+t*.05+Vector((.05,0,0)),u*.56+t*.17+Vector((.06,0,0)),u*.58-t*.05+Vector((-.03,0,0)),u*.07-t*.05+Vector((-.05,0,0))],[(0,1,2,3)],steel,False,Pp)
    for sd in(-1,1):tube((-1.15,sd*.95,.55),(-1.15,sd*1.38,.62),.05,steel,A);torus((-1.15,sd*1.45,.62),(.2,0,1),.20,.03,white,A);tube((-1.15,sd*1.45,.52),(-1.15,sd*1.45,.74),.06,steel,A)
    # рука и корзина
    J=[(1.15,-.38,-.78),(1.75,-.55,-.62),(2.15,-.42,-.95),(2.32,-.36,-1.02)]
    for a,b in zip(J,J[1:]):tube(a,b,.045,steel,A)
    for j in J:torus(j,(0,1,.2),.03,.045,blk,A,20,8)
    for s in(-1,1):tube(J[-1],(2.47,-.34+s*.07,-1.06),.014,steel,A)
    # лампы на штанге
    for y in(-.62,0,.62):
        b=Vector((1.02,y,.92));tube((.8,y*.7,.72),b,.018,steel,A);tube(b,b+Vector((.17,0,-.04)),.055,blk,A,.085);disc(b+Vector((.175,0,-.042)),(.97,0,-.22),.078,simple('lamp%f'%y,(1,1,1),.5,0,(1,.95,.82),45,f=False),A)
    return A,Pp

# ---------- меч-рыба: форма считается заново в каждом кадре (изгиб тела)
S=np.array([0,.05,.12,.20,.30,.45,.65,.85,1.05,1.22,1.36,1.48,1.58,1.66]);HU=np.array([.022,.045,.085,.120,.155,.190,.195,.175,.140,.105,.075,.048,.034,.030]);HD=np.array([.020,.050,.090,.125,.155,.175,.172,.150,.118,.085,.060,.040,.032,.030]);WD=np.array([.030,.045,.070,.092,.110,.125,.125,.110,.085,.062,.043,.028,.022,.018])
class Fish:
    NS=90;NR=36
    def __init__(s):
        s.root=empty('fish');V=[];F=[];C=[]
        ss=np.linspace(0,1.66,s.NS)
        for q in ss:
            u,d,w=np.interp(q,S,HU),np.interp(q,S,HD),np.interp(q,S,WD)
            for i in range(s.NR):
                a=2*math.pi*i/s.NR;y=w*math.cos(a);sn=math.sin(a);z=(u if sn>0 else d)*math.copysign(abs(sn)**.92,sn);V.append((-q,y,z));C.append(.5+.5*sn*min(1,1.0))
        for k in range(s.NS-1):
            for i in range(s.NR):j=(i+1)%s.NR;F.append((k*s.NR+i,k*s.NR+j,(k+1)*s.NR+j,(k+1)*s.NR+i))
        F.append(tuple(range((s.NS-1)*s.NR,s.NS*s.NR)))
        # меч: плоский, сужается
        b=len(V);nb=26
        for k in range(nb):
            t=k/(nb-1);x=-.03+.79*t;w=.030*(1-t)**.55+.0035;h=.016*(1-t)**.5+.0025
            for i in range(10):a=2*math.pi*i/10;V.append((x,w*math.cos(a),.004+h*math.sin(a)));C.append(.72+.2*math.sin(a))
        for k in range(nb-1):
            for i in range(10):j=(i+1)%10;F.append((b+k*10+i,b+k*10+j,b+(k+1)*10+j,b+(k+1)*10+i))
        # нижняя челюсть
        b=len(V)
        for k in range(8):
            t=k/7;x=-.10+.125*t;w=.040*(1-t)+.004;zt=-.020-.006*(1-t);zb=zt-.040*(1-t)-.006
            V+=[(x,w,zt),(x,0,zb),(x,-w,zt)];C+=[.35,.1,.35]
        for k in range(7):
            for i in range(2):F.append((b+k*3+i,b+k*3+i+1,b+k*3+4+i,b+k*3+3+i))
            F.append((b+k*3+2,b+k*3,b+k*3+3,b+k*3+5))
        nbody=len(F)
        # плавники: контур -> тонкая пластина с изгибом
        def fin(base0,base1,tip,curve,side=0,c=.9,n=14,m=7,thick=.010):
            a,b_,t=map(np.array,(base0,base1,tip));o=len(V)
            for sg in(1,-1):
                for i in range(n):
                    u=i/(n-1)
                    lead=a*(1-u)**1+t*u+np.array(curve[0])*math.sin(math.pi*u*.9);trail=b_*(1-u)+t*u+np.array(curve[1])*math.sin(math.pi*u**.8)
                    for j in range(m):
                        v=j/(m-1);P=lead*(1-v)+trail*v;th=thick*(1-u)**.7*math.sin(math.pi*min(1,v+.08))+.0008;n_=np.array((0,1,0)) if side==0 else np.array((0,0,1));V.append(tuple(P+n_*th*sg*.5));C.append(c)
            for g in range(2):
                for i in range(n-1):
                    for j in range(m-1):
                        q=o+g*n*m+i*m+j;f=(q,q+1,q+m+1,q+m);F.append(f if g==0 else f[::-1])
        fin((-.30,0,.145),(-.55,0,.18),(-.62,0,.50),((.02,0,.08),(.09,0,-.09)))
        fin((-1.34,0,.07),(-1.44,0,.055),(-1.47,0,.13),((0,0,.01),(.02,0,0)))
        fin((-1.02,0,-.11),(-1.24,0,-.075),(-1.27,0,-.30),((.02,0,-.03),(.06,0,.03)),c=.6)
        for sd in(1,-1):fin((-.42,sd*.085,-.135),(-.53,sd*.085,-.135),(-.72,sd*.16,-.50),((.03,sd*.03,-.03),(.03,0,.02)),c=.62)
        for sd in(1,-1):fin((-1.60,0,sd*.005),(-1.70,0,sd*.004),(-1.99,0,sd*.50),((.055,0,sd*.07),(.085,0,-sd*.02)),c=.9)
        for sd in(1,-1):fin((-1.40,sd*.03,0),(-1.62,sd*.02,0),(-1.56,sd*.075,0),((0,0,0),(0,0,0)),1,c=.7)
        s.V=np.array(V,float);s.C=np.array(C)
        M,T,N,L=nt('skin');p=N['Principled BSDF'];at=N.new('ShaderNodeAttribute');at.attribute_name='c';r=N.new('ShaderNodeValToRGB');L.new(at.outputs['Fac'],r.inputs[0]);E=r.color_ramp.elements
        E[0].position=.18;E[0].color=(.60,.63,.62,1);E[1].position=.86;E[1].color=(.022,.030,.042,1);e=E.new(.46);e.color=(.42,.46,.46,1);e=E.new(.60);e.color=(.085,.085,.085,1)
        tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,14,22);L.new(tc.outputs['Generated'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=3;n.inputs['Detail'].default_value=7;L.new(mp.outputs[0],n.inputs['Vector'])
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.75;L.new(r.outputs[0],mx.inputs[6]);r2=N.new('ShaderNodeValToRGB');L.new(n.outputs[0],r2.inputs[0]);r2.color_ramp.elements[0].position=.32;r2.color_ramp.elements[0].color=(.40,.38,.36,1);r2.color_ramp.elements[1].position=.62;L.new(r2.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],p.inputs['Base Color'])
        p.inputs['Roughness'].default_value=.33;p.inputs['Metallic'].default_value=.35;p.inputs['Coat Weight'].default_value=.55;p.inputs['Coat Roughness'].default_value=.12
        b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.006;L.new(n.outputs[0],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal']);fog(M)
        s.o=obj('fishbody',V,F,M,True,s.root);a=s.o.data.attributes.new('c','FLOAT','POINT');a.data.foreach_set('value',s.C)
        eye=simple('eye',(.004,.006,.010),.03,coat=1);iris=simple('iris',(.20,.24,.26),.12,.8)
        s.eyes=[]
        for sd in(1,-1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=.036);e=bpy.context.object;e.data.materials.append(eye);bpy.ops.object.shade_smooth();e.parent=s.root;r=torus((0,0,0),(0,1,0),.034,.007,iris,s.root,32,8);s.eyes.append((e,r,np.array((-.165,sd*.073,.030)),sd))
    def bend(s,P,f):
        """f(q) -> смещение вбок и угол; q = расстояние от головы назад"""
        q=np.clip(-P[:,0],0,2.0);d,z=f(q);o=P.copy();o[:,1]+=d;o[:,2]+=z;o[:,0]+=.5*(d**2+z**2)*(.35);return o
    def pose(s,t,amp=.10,freq=1.4,curl=0.,lift=0.):
        f=lambda q:(amp*(q/1.7)**1.6*np.sin(2*np.pi*(freq*t-q/2.3))+curl*(q/1.7)**2,lift*(q/1.7)**2)
        P=s.bend(s.V,f);s.o.data.vertices.foreach_set('co',P.astype(np.float32).ravel());s.o.data.update()
        for e,r,c,sd in s.eyes:
            x=s.bend(c[None],f)[0];e.location=x;e.scale=(1,.55,1);r.location=x+np.array((0,sd*.010,0))

# ---------- дно
def seabed(seed=2,size=70,n=260):
    r=np.random.default_rng(seed);g=np.sign(np.linspace(-1,1,n))*np.abs(np.linspace(-1,1,n))**2.1*size;X,Y=np.meshgrid(g,g,indexing='ij');Z=np.zeros_like(X)
    for k in range(38):
        f=.10*1.17**k*.55;a=.26/(1+k*.62)*.55;th=r.uniform(0,6.28);ph=r.uniform(0,6.28);Z+=a*np.sin(f*(X*math.cos(th)+Y*math.sin(th))*2+ph+.6*np.sin(f*(X*math.sin(th)-Y*math.cos(th))+ph))
    Q=np.clip((np.hypot(X,Y)-2.2)/6,0,1);Z*=.10+.90*Q*Q*(3-2*Q);V=np.stack([X,Y,Z],-1).reshape(-1,3);F=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)]
    M,T,N,L=nt('mud');p=N['Principled BSDF'];p.inputs['Roughness'].default_value=.95;tc=N.new('ShaderNodeTexCoord');a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=.9;a.inputs['Detail'].default_value=10;a.inputs['Roughness'].default_value=.72;L.new(tc.outputs['Object'],a.inputs['Vector']);r=N.new('ShaderNodeValToRGB');L.new(a.outputs[0],r.inputs[0]);E=r.color_ramp.elements;E[0].position=.34;E[0].color=(.055,.045,.032,1);E[1].position=.66;E[1].color=(.30,.25,.18,1);L.new(r.outputs[0],p.inputs['Base Color'])
    b=N.new('ShaderNodeTexNoise');b.inputs['Scale'].default_value=16;b.inputs['Detail'].default_value=8;L.new(tc.outputs['Object'],b.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.035;L.new(b.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],p.inputs['Normal']);fog(M)
    o=obj('sea',V,F,M);from scipy.interpolate import RegularGridInterpolator as R;h=R((g,g),Z,bounds_error=False,fill_value=0);return o,lambda x,y:float(h((x,y)))
def rock(loc,sz,seed,mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1);o=bpy.context.object;n=len(o.data.vertices);c=np.zeros(n*3,np.float32);o.data.vertices.foreach_get('co',c);P=c.reshape(-1,3);r=np.random.default_rng(seed);d=np.ones(n)
    for k in range(26):v=r.normal(size=3);v/=np.linalg.norm(v);f=1.2*1.16**k;d+=.30/(1+.55*k)*np.sin(f*(P@v)*2.2+r.uniform(0,6.3))
    P=P*d[:,None]*np.array(sz);o.data.vertices.foreach_set('co',P.astype(np.float32).ravel());o.data.update();o.location=loc;o.data.materials.append(mat);bpy.ops.object.shade_smooth();return o
def coral(loc,h,seed,mat):
    """ветвистый глубоководный коралл"""
    r=np.random.default_rng(seed);V=[];F=[]
    def seg(a,b,ra,rb):
        q=(b-a).to_track_quat('Z','Y');o=len(V)
        for c,rr in((a,ra),(b,rb)):
            for i in range(7):t=2*math.pi*i/7;V.append(c+q@Vector((rr*math.cos(t),rr*math.sin(t),0)))
        F.extend((o+i,o+(i+1)%7,o+7+(i+1)%7,o+7+i) for i in range(7))
    def grow(p,d,l,rad,k):
        b=p
        for i in range(3):
            d=(d+Vector(r.normal(size=3))*.20+Vector((0,0,.10))).normalized();c=b+d*l/3;seg(b,c,rad*(1-.1*i),rad*(.9-.1*i));b=c
        if k:
            for i in range(r.integers(2,4)):grow(b,(d+Vector(r.normal(size=3))*.72).normalized(),l*r.uniform(.62,.86),rad*.68,k-1)
    for i in range(4):grow(Vector(loc),Vector((r.normal()*.5,r.normal()*.5,1)).normalized(),h*.36,h*.030,5)
    return obj('coral',V,F,mat)
def snow(cam_path_center,n,rad,seed=3,mat=None,size=(.0025,.008)):
    r=np.random.default_rng(seed);P=r.uniform(-rad,rad,(n,3))+np.array(cam_path_center);V=[];F=[];sz=r.uniform(*size,n)
    for p,s_ in zip(P,sz):
        o=len(V);V+=[p+np.array(v)*s_ for v in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))];F+=[(o+a,o+b,o+c) for a,b,c in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
    return obj('snow',V,F,mat or simple('snowm',(.75,.8,.78),.9,0,(.35,.5,.5),.05),False)
def puffs(n,name='puff'):
    """облака мути: мягкие пластины лицом к камере"""
    out=[]
    for i in range(n):
        M,T,N,L=nt(f'{name}{i}');o=N['Material Output'];tc=N.new('ShaderNodeTexCoord');g=N.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';mp=N.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(-1,-1,0);mp.inputs['Scale'].default_value=(2,2,1);L.new(tc.outputs['UV'],mp.inputs[0]);L.new(mp.outputs[0],g.inputs[0])
        z=N.new('ShaderNodeTexNoise');z.noise_dimensions='4D';z.inputs['Scale'].default_value=2.6;z.inputs['Detail'].default_value=8;z.inputs['Roughness'].default_value=.62;z.inputs['W'].default_value=i*3.1;L.new(tc.outputs['UV'],z.inputs['Vector'])
        m=N.new('ShaderNodeMath');m.operation='MULTIPLY';L.new(g.outputs[1],m.inputs[0]);rr=N.new('ShaderNodeMapRange');rr.inputs[1].default_value=.38;rr.inputs[2].default_value=.72;L.new(z.outputs[0],rr.inputs[0]);L.new(rr.outputs[0],m.inputs[1])
        a=N.new('ShaderNodeMath');a.operation='MULTIPLY';a.use_clamp=True;a.inputs[1].default_value=0.;L.new(m.outputs[0],a.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');df=N.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.34,.29,.21,1);tl=N.new('ShaderNodeBsdfTranslucent');tl.inputs[0].default_value=(.34,.29,.21,1);ad=N.new('ShaderNodeMixShader');L.new(df.outputs[0],ad.inputs[1]);L.new(tl.outputs[0],ad.inputs[2]);x=N.new('ShaderNodeMixShader');L.new(a.outputs[0],x.inputs[0]);L.new(tr.outputs[0],x.inputs[1]);L.new(ad.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs['Surface'])
        me=bpy.data.meshes.new(name);me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);uv=me.uv_layers.new();[setattr(uv.data[k],'uv',c) for k,c in enumerate(((0,0),(1,0),(1,1),(0,1)))];ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);me.materials.append(M);ob.visible_shadow=False;out.append((ob,a.inputs[1],z.inputs['W'],i*3.1))
    return out
def beam(par,loc,d,length,r,mat_strength=.05,col=(.75,.9,.95)):
    """луч лампы в мутной воде"""
    M,T,N,L=nt('beam');o=N['Material Output'];tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['UV'],sx.inputs[0]);p=N.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=2.6;q=N.new('ShaderNodeMath');q.operation='SUBTRACT';q.inputs[0].default_value=1;L.new(sx.outputs[1],q.inputs[1]);L.new(q.outputs[0],p.inputs[0])
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;f=N.new('ShaderNodeMath');f.operation='SUBTRACT';f.inputs[0].default_value=1;L.new(lw.outputs['Facing'],f.inputs[1]);f2=N.new('ShaderNodeMath');f2.operation='POWER';f2.inputs[1].default_value=2.2;L.new(f.outputs[0],f2.inputs[0]);m=N.new('ShaderNodeMath');m.operation='MULTIPLY';L.new(p.outputs[0],m.inputs[0]);L.new(f2.outputs[0],m.inputs[1]);m2=N.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=mat_strength;L.new(m.outputs[0],m2.inputs[0])
    e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);L.new(m2.outputs[0],e.inputs[1]);t=N.new('ShaderNodeBsdfTransparent');a=N.new('ShaderNodeAddShader');L.new(e.outputs[0],a.inputs[0]);L.new(t.outputs[0],a.inputs[1]);L.new(a.outputs[0],o.inputs['Surface'])
    q=Vector(d).to_track_quat('Z','Y');n=40;me=bpy.data.meshes.new('beam');V=[Vector(loc)+q@Vector((rr*math.cos(2*math.pi*i/n),rr*math.sin(2*math.pi*i/n),z)) for z,rr in((0,.07),(length,r)) for i in range(n)];me.from_pydata(V,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);uv=me.uv_layers.new()
    for pl in me.polygons:
        pl.use_smooth=True
        for k in pl.loop_indices:uv.data[k].uv=(0,0 if me.loops[k].vertex_index<n else 1)
    ob=bpy.data.objects.new('beam',me);bpy.context.scene.collection.objects.link(ob);me.materials.append(M);ob.parent=par;ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False;return ob,m2.inputs[1]
def spot(par,loc,d,power,ang=50,col=(1,.95,.85),blend=.6,size=.06):
    l=bpy.data.lights.new('spot','SPOT');l.energy=power;l.spot_size=math.radians(ang);l.spot_blend=blend;l.color=col;l.shadow_soft_size=size;o=bpy.data.objects.new('spot',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();o.parent=par;return o
def area(loc,tgt,power,size,col):
    l=bpy.data.lights.new('area','AREA');l.energy=power;l.size=size;l.color=col;o=bpy.data.objects.new('area',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def setup(sc,w,h,smp):
    sc.render.engine='CYCLES';c=sc.cycles;c.samples=smp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.transparent_max_bounces=24;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=3
    sc.render.resolution_x,sc.render.resolution_y=w,h;sc.render.use_persistent_data=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [x.name for x in sc.view_settings.bl_rna.properties['look'].enum_items] else 'None'
    W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(*FOG,1);W.node_tree.nodes['Background'].inputs[1].default_value=1
    cam=bpy.data.cameras.new('cam');co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co;cam.clip_start=.02;cam.clip_end=300;return co,cam
def look(co,p,t,roll=0):
    co.location=p;q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y');co.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
