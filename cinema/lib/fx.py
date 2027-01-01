# fx.py: volume and light effects for Blender Cycles. One record from lib.hpp = one effect.
# record (20 floats): kind, x,y,z, sx,sy,sz, density, age, seed, r,g,b, a0..a6   (engine axes: x right, y up, z to the viewer)
import bpy,math
from mathutils import Vector,Matrix
SMOKE,STEAM,DUST,FIRE,BOOM,BEAM,LAMP,MIST,FLASH,WHITE=range(1,11)
W=lambda x,y,z:Vector((x,-z,y))
class Nodes:
    def __init__(s,M):s.T=M.node_tree;s.T.nodes.clear();s.v={}
    def new(s,k):return s.T.nodes.new('ShaderNode'+k)
    def put(s,v,i):
        if isinstance(v,(int,float)):i.default_value=v
        elif isinstance(v,tuple):i.default_value=v
        else:s.T.links.new(v,i)
    def m(s,op,a,b=None,c=None,cl=False):
        x=s.new('Math');x.operation=op;x.use_clamp=cl
        for i,v in enumerate((a,b,c)):
            if v is not None:s.put(v,x.inputs[i])
        return x.outputs[0]
    def val(s,name,v=0.):
        x=s.new('Value');x.outputs[0].default_value=v;s.v[name]=x.outputs[0];return x.outputs[0]
    def col(s,name,v=(1,1,1,1)):
        x=s.new('RGB');x.outputs[0].default_value=v;s.v[name]=x.outputs[0];return x.outputs[0]
    def ss(s,a,b,x):
        r=s.new('MapRange');r.interpolation_type='SMOOTHSTEP'
        for v,i in((x,0),(a,1),(b,2)):s.put(v,r.inputs[i])
        return r.outputs[0]
    def noise(s,vec,sc,det,ro=.55,w=None):
        n=s.new('TexNoise');n.noise_dimensions='4D' if w is not None else '3D';s.put(vec,n.inputs['Vector']);n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=ro
        if w is not None:s.put(w,n.inputs['W'])
        return n.outputs[0]
    def comb(s,x,y,z):
        c=s.new('CombineXYZ');[s.put(v,c.inputs[i]) for i,v in enumerate((x,y,z))];return c.outputs[0]
    def ramp(s,f,st):
        r=s.new('ValToRGB');s.put(f,r.inputs[0]);E=r.color_ramp.elements
        while len(E)<len(st):E.new(.5)
        for e,(p,c) in zip(E,st):e.position=p;e.color=(*c,1)
        return r.outputs[0]
HOT=[(0,(0,0,0)),(.15,(.30,.012,0)),(.45,(1,.085,.004)),(.78,(1,.26,.02)),(1,(1,.52,.10))]
def volume(kind):
    M=bpy.data.materials.new(f'fx{kind}');M.use_nodes=True;N=Nodes(M);m=N.m
    tc=N.new('TexCoord').outputs['Object'];sp=N.new('SeparateXYZ');N.put(tc,sp.inputs[0]);x,y,z=sp.outputs[0],sp.outputs[1],sp.outputs[2]
    den=N.val('den');age=N.val('age');seed=N.val('seed');ax=N.val('ax',1);ay=N.val('ay',1);az=N.val('az',1);sc=N.val('sc',1);col=N.col('col');lean=N.val('lean');em=N.val('em')
    h=m('MULTIPLY_ADD',z,.5,.5) # 0 bottom, 1 top
    if kind in(SMOKE,STEAM,FIRE):
        # a plume: narrow at the source, wide at the top, leaning with the wind
        x1=m('SUBTRACT',x,m('MULTIPLY',lean,m('POWER',h,1.4)));up=m('SUBTRACT',m('MULTIPLY',z,az),m('MULTIPLY',age,1.7 if kind==FIRE else .9))
        v=N.comb(m('MULTIPLY',x1,ax),m('MULTIPLY',y,ay),m('MULTIPLY',up,.55 if kind==FIRE else .8));vs=N.new('VectorMath');vs.operation='SCALE';N.put(v,vs.inputs[0]);N.put(sc,vs.inputs['Scale']);v=vs.outputs[0]
        n=N.noise(v,1.25,7 if kind!=FIRE else 4,.58,m('MULTIPLY_ADD',age,.35,seed))
        r=m('SQRT',m('ADD',m('MULTIPLY',x1,x1),m('MULTIPLY',y,y)))
        if kind==FIRE:
            wd=m('MULTIPLY',m('POWER',m('SUBTRACT',1.,h,cl=True),.75),m('MULTIPLY_ADD',N.ss(0.,.16,h),.42,.40));e=m('SUBTRACT',m('ADD',wd,m('MULTIPLY',m('SUBTRACT',n,.5),m('MULTIPLY_ADD',h,1.9,.55))),r)
            T=N.ss(.0,.42,e);c=N.ramp(T,HOT);k=m('MULTIPLY',m('MULTIPLY',m('POWER',T,1.6),den),m('MULTIPLY',em,1.))
            E=N.new('Emission');N.put(c,E.inputs[0]);N.put(k,E.inputs[1]);out=N.new('OutputMaterial');N.put(E.outputs[0],out.inputs['Volume']);return M,N
        wd=m('MULTIPLY_ADD',m('POWER',h,.7),.66,.17);e=m('SUBTRACT',m('ADD',m('SUBTRACT',wd,r),m('MULTIPLY',m('SUBTRACT',n,.52),m('MULTIPLY_ADD',h,1.5,.35))),0.)
        fade=m('MULTIPLY',N.ss(1.,.55,h),N.ss(1.,.8,r));D=m('MULTIPLY',m('MULTIPLY',N.ss(.0,.16 if kind==SMOKE else .5,e),fade),den)
    else:
        v=N.comb(m('MULTIPLY',x,ax),m('MULTIPLY',y,ay),m('MULTIPLY',z,az));vs=N.new('VectorMath');vs.operation='SCALE';N.put(v,vs.inputs[0]);N.put(sc,vs.inputs['Scale']);v=vs.outputs[0]
        n=N.noise(v,1.1,8,.6,m('MULTIPLY_ADD',age,.5,seed));r=m('SQRT',m('ADD',m('ADD',m('MULTIPLY',x,x),m('MULTIPLY',y,y)),m('MULTIPLY',z,z)))
        if kind==WHITE:
            big=N.noise(v,.9,3,.5,m('MULTIPLY_ADD',age,.35,seed));e=m('SUBTRACT',m('ADD',.56,m('ADD',m('MULTIPLY',m('SUBTRACT',big,.5),1.25),m('MULTIPLY',m('SUBTRACT',n,.5),.95))),r);e=m('SUBTRACT',e,m('MULTIPLY',N.ss(-.30,-.62,z),em));D=m('MULTIPLY',m('MULTIPLY',N.ss(0.,.16,e),N.ss(1.,.88,r)),den)
        elif kind==MIST:D=m('MULTIPLY',m('MULTIPLY',N.ss(.35,.75,n),N.ss(1.,.35,r)),den)
        else:
            e=m('SUBTRACT',m('ADD',.62,m('MULTIPLY',m('SUBTRACT',n,.5),1.5)),r);D=m('MULTIPLY',m('MULTIPLY',N.ss(0.,.12 if kind==BOOM else .30,e),N.ss(1.,.85,r)),den)
    P=N.new('VolumePrincipled');N.put(col,P.inputs['Color']);N.put(D,P.inputs['Density']);P.inputs['Anisotropy'].default_value=.25
    if kind==WHITE:P.inputs['Anisotropy'].default_value=.0;N.put(N.ramp(h,[(0,(.50,.62,.90)),(.45,(.80,.88,1.)),(1,(1.,.98,.95))]),P.inputs['Emission Color']);N.put(m('MULTIPLY',D,.30),P.inputs['Emission Strength'])
    if kind==BOOM: # hot gas breaks out between dark billows
        n2=N.noise(v,2.3,6,.62,m('MULTIPLY_ADD',age,.8,m('ADD',seed,7.)));T=m('MULTIPLY',N.ss(.34,.66,m('ADD',n2,m('MULTIPLY',m('SUBTRACT',.75,r),.55))),em,cl=True);N.put(N.ramp(T,HOT),P.inputs['Emission Color']);N.put(m('MULTIPLY',m('MULTIPLY',m('POWER',T,2.),D),m('MULTIPLY_ADD',em,3.4,.0)),P.inputs['Emission Strength'])
    N.put(P.outputs[0],N.new('OutputMaterial').inputs['Volume']);return M,N
def beam():
    # a shaft of light in dusty air: additive cone, no noise in the render
    M=bpy.data.materials.new('beam');M.use_nodes=True;N=Nodes(M);m=N.m;ob=N.new('TexCoord').outputs['Object'];sp=N.new('SeparateXYZ');N.put(ob,sp.inputs[0]);k=N.val('den');age=N.val('age');seed=N.val('seed');col=N.col('col')
    lw=N.new('LayerWeight');lw.inputs[0].default_value=.5;edge=m('POWER',m('SUBTRACT',1.,lw.outputs['Facing'],cl=True),1.7);h=sp.outputs[2]
    fall=m('MULTIPLY',N.ss(0.,.45,h),N.ss(1.,.45,h));n=N.noise(N.comb(m('MULTIPLY',sp.outputs[0],1.),sp.outputs[1],m('MULTIPLY',h,.35)),2.6,4,.6,m('MULTIPLY_ADD',age,.12,seed))
    E=N.new('Emission');N.put(col,E.inputs[0]);N.put(m('MULTIPLY',m('MULTIPLY',edge,fall),m('MULTIPLY',k,N.ss(.22,.78,n))),E.inputs[1]);T=N.new('BsdfTransparent');A=N.new('AddShader');N.put(E.outputs[0],A.inputs[0]);N.put(T.outputs[0],A.inputs[1]);N.put(A.outputs[0],N.new('OutputMaterial').inputs[0]);return M,N
class Fx:
    def __init__(s,sc):s.sc=sc;s.pool={};s.used={}
    def slot(s,k):
        j=s.used.get(k,0);s.used[k]=j+1;L=s.pool.setdefault(k,[])
        if j<len(L):return L[j]
        if k in(LAMP,FLASH):
            l=bpy.data.lights.new('fxl','POINT');o=bpy.data.objects.new('fxl',l);o.visible_camera=False;N=None
        elif k==BEAM:
            bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=1,radius2=0,depth=1,end_fill_type='NOTHING');o=bpy.context.object;me=o.data
            for v in me.vertices:v.co.z=.5-v.co.z       # apex z=0, open end z=1
            bpy.ops.object.shade_smooth();M,N=beam();me.materials.append(M);o.visible_shadow=False;o.visible_diffuse=False;s.sc.collection.objects.unlink(o)
        else:
            bpy.ops.mesh.primitive_cube_add(size=2);o=bpy.context.object;M,N=volume(k);o.data.materials.append(M);s.sc.collection.objects.unlink(o)
        s.sc.collection.objects.link(o);L.append((o,N));return L[j]
    def frame(s,R):
        s.used={}
        for L in s.pool.values():
            for o,_ in L:o.hide_render=True
        for q in R:
            k=int(q[0]);p=W(*q[1:4]);sx,sy,sz,den,age,seed=[float(v) for v in q[4:10]];c=(*[float(v) for v in q[10:13]],1);a=[float(v) for v in q[13:20]]
            if den<=0:continue
            o,N=s.slot(k);o.hide_render=False
            if k in(LAMP,FLASH):o.location=p;o.data.energy=den;o.data.color=c[:3];o.data.shadow_soft_size=max(.02,sx);continue
            if k==BEAM:
                e=W(sx,sy,sz);d=e-p;o.matrix_world=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((a[0],a[0],d.length,1))
            else:
                o.location=p+(Vector((0,0,sy)) if k in(SMOKE,STEAM,FIRE) else Vector((0,0,0)));o.scale=(sx,sz,sy)
                for n,v in(('ax',sx),('ay',sz),('az',sy),('sc',a[0] or 1.),('lean',a[1]),('em',a[2])):N.v[n].default_value=v
            N.v['den'].default_value=den;N.v['age'].default_value=age;N.v['seed'].default_value=seed*13.7;N.v['col'].default_value=c
