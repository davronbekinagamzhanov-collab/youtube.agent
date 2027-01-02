# render.py: the one Blender renderer for every episode (episodes hold a 2 line film.py that calls it).
# film.py dumps_dir maps_dir out_dir width samples first last [step] : Cycles render of film.cpp geometry + effects from fx.py
import bpy,numpy as np,struct,sys,math,time,os
LIB=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,LIB);import fx as FX,mats as MT
from mathutils import Matrix,Vector
D,MP,OUT=sys.argv[1:4];WID,SMP,F0,F1=map(int,sys.argv[4:8]);ST=int(sys.argv[8]) if len(sys.argv)>8 else 1
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
T=lambda p:np.stack([p[:,0],-p[:,2],p[:,1]],1)
NM="SET,PANE,SKY,BRIGHT,LAMP,DECOR,INK,MATTE,GLAZE,EYE,METAL,WOOD,CLOTH,SKIN,HAIR,PAINT,SILK,CHIN,PITCH,HATCH,PORE,GLOW,IRIS,SPECK,PLEAT,FOLD,STRIPE,GOLD,LEAF,PASTE,"+MT.NAMES;NM=NM.split(',')
R=dict(METAL=(.32,.8),GOLD=(.22,1),GLAZE=(.15,0),EYE=(.05,0),IRIS=(.05,0),SKIN=(.42,0),HAIR=(.42,0),CLOTH=(.85,0),WOOD=(.55,0),DECOR=(.30,0),LEAF=(.6,0))
def link(N,a,b):N.links.new(a,b)
def mat(k):
    if k in MT.MAKE:M=MT.make(k);MT.fog(M);return M
    M=bpy.data.materials.new(k);M.use_nodes=True;N=M.node_tree;p=N.nodes['Principled BSDF'];a=N.nodes.new('ShaderNodeAttribute');a.attribute_name='Col'
    link(N,a.outputs['Color'],p.inputs['Base Color']);r,me=R.get(k,(.6,0));p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me
    if k=='SKIN':p.inputs['Subsurface Weight'].default_value=.15;p.inputs['Subsurface Radius'].default_value=(.12,.05,.03);p.inputs['Coat Weight'].default_value=.12
    if k=='CLOTH':p.inputs['Sheen Weight'].default_value=.05
    if k in('BRIGHT','SPECK'):link(N,a.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=2.2
    if k in('CLOTH','DECOR','WOOD','LEAF','SKIN'):
        nz=N.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value={'CLOTH':70,'DECOR':9,'WOOD':20,'LEAF':25,'SKIN':160}[k];nz.inputs['Detail'].default_value=5
        g=N.nodes.new('ShaderNodeAttribute');g.attribute_name='Loc';link(N,g.outputs['Vector'],nz.inputs['Vector'])
        bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value={'CLOTH':.25,'DECOR':.45,'WOOD':.4,'LEAF':.6,'SKIN':.04}[k];bp.inputs['Distance'].default_value=.02;link(N,nz.outputs[0],bp.inputs['Height']);link(N,bp.outputs[0],p.inputs['Normal'])
    if k=='PANE': # sea water: dark body, sharp reflections, small ripples
        p.inputs['Roughness'].default_value=.10;p.inputs['Specular IOR Level'].default_value=.6
        nz=N.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.7;nz.inputs['Detail'].default_value=7;nz.inputs['Roughness'].default_value=.62;g=N.nodes.new('ShaderNodeAttribute');g.attribute_name='Loc';link(N,g.outputs['Vector'],nz.inputs['Vector'])
        bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.16;link(N,nz.outputs[0],bp.inputs['Height']);link(N,bp.outputs[0],p.inputs['Normal'])
    if k=='PITCH':link(N,a.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=9
    if k=='MATTE': # rock and snow
        nz=N.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=8;g=N.nodes.new('ShaderNodeAttribute');g.attribute_name='Loc';link(N,g.outputs['Vector'],nz.inputs['Vector'])
        bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.10;link(N,nz.outputs[0],bp.inputs['Height']);link(N,bp.outputs[0],p.inputs['Normal'])
    MT.fog(M)
    return M
MATS={};SOFT=[NM.index(k) for k in('SNOW','CLOUD','CLIFF','OCEAN','FOAM')]
def load(f):
    b=open(f'{D}/{f:04d}.bin','rb').read();n,m=struct.unpack('2i',b[:8]);o=8;w=9 if n<0 else 6;n=abs(n) # 9 floats: place, colour, place on the thing itself
    V=np.frombuffer(b,np.float32,n*w,o).reshape(n,w);o+=n*w*4;F=np.frombuffer(b,np.int32,m*4,o).reshape(m,4);o+=m*16;C=np.frombuffer(b,np.float32,80,o);o+=320;k=struct.unpack('i',b[o:o+4])[0] if len(b)>o else 0;return n,m,V,F,C,np.frombuffer(b,np.float32,k*20,o+4).reshape(k,20)
def mesh(n,m,V,F):
    me=bpy.data.meshes.new('s');me.vertices.add(n);me.vertices.foreach_set('co',T(V[:,:3]).astype(np.float32).ravel());me.loops.add(m*3);me.loops.foreach_set('vertex_index',F[:,:3].ravel().astype(np.int32));me.polygons.add(m)
    me.polygons.foreach_set('loop_start',np.arange(0,m*3,3,dtype=np.int32));us=sorted(set(F[:,3].tolist()))
    for u in us:me.materials.append(MATS.setdefault(u,mat(NM[u])) if u not in MATS else MATS[u])
    ix=np.zeros(96,np.int32);ix[us]=np.arange(len(us));me.polygons.foreach_set('material_index',ix[F[:,3]]);me.polygons.foreach_set('use_smooth',np.ones(m,bool))
    col=(np.clip(V[:,3:6],0,300)/255.)**2.2;lo=me.attributes.new('Loc','FLOAT_VECTOR','POINT');lo.data.foreach_set('vector',T(V[:,6:9] if V.shape[1]>6 else V[:,:3]).astype(np.float32).ravel());at=me.color_attributes.new('Col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.concatenate([col,np.ones((n,1))],1).astype(np.float32).ravel());me.update();me.validate();return me
ob=ob2=None;cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.clip_end=9000;cam.dof.use_dof=True
# --- the Moon: only light it gives itself, shaded by its own far Sun, craters from the height map
DM=600.;bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=1);mo=bpy.context.object;bpy.ops.object.shade_smooth();mo.visible_shadow=False;mo.visible_diffuse=False
M=bpy.data.materials.new('moon');M.use_nodes=True;N=M.node_tree;N.nodes.clear();new=N.nodes.new
def mth(op,a,b=None,cl=False):
    x=new('ShaderNodeMath');x.operation=op;x.use_clamp=cl
    for i,v in enumerate((a,b)):
        if v is None:continue
        if isinstance(v,(int,float)):x.inputs[i].default_value=v
        else:link(N,v,x.inputs[i])
    return x.outputs[0]
uv=new('ShaderNodeTexCoord').outputs['UV']
def img(f,cs):
    t=new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(f'{MP}/{f}'));t.image.colorspace_settings.name=cs;t.interpolation='Cubic';link(N,uv,t.inputs[0]);return t.outputs[0]
def val(v=0.):
    x=new('ShaderNodeValue');x.outputs[0].default_value=v;return x.outputs[0]
def moonmat(name,chunk=False):
    global N,new,uv
    M=bpy.data.materials.new(name);M.use_nodes=True;N=M.node_tree;N.nodes.clear();new=N.nodes.new
    at=new('ShaderNodeAttribute');at.attribute_name='dir';dirv=at.outputs['Vector']
    if chunk:
        sx=new('ShaderNodeSeparateXYZ');link(N,dirv,sx.inputs[0]);uu=mth('ADD',mth('DIVIDE',mth('ARCTAN2',sx.outputs[1],sx.outputs[0]),2*math.pi),1.);vv=mth('ADD',mth('DIVIDE',mth('ARCSINE',sx.outputs[2]),math.pi),.5)
        cb=new('ShaderNodeCombineXYZ');link(N,mth('FRACT',uu),cb.inputs[0]);link(N,vv,cb.inputs[1]);uv=cb.outputs[0]
    else:
        tcn=new('ShaderNodeTexCoord');uv=tcn.outputs['UV'];dirv=tcn.outputs['Object']
    al=img('albedo.png','Non-Color');he=img('height.png','Non-Color')
    def noise(sc,det,ro=.6,v=None):
        z=new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=sc;z.inputs['Detail'].default_value=det;z.inputs['Roughness'].default_value=ro;link(N,v or dirv,z.inputs['Vector']);return z.outputs[0]
    fine=noise(38,10,.68);pits=None
    for sc,am in((46,.030),(105,.016),(230,.008)): # small craters: round bowls with a rim, sharp at any zoom
        vo=new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=sc;link(N,dirv,vo.inputs[0]);rp=new('ShaderNodeValToRGB');link(N,vo.outputs['Distance'],rp.inputs[0]);E=rp.color_ramp.elements;E[0].position=0;E[0].color=(0,0,0,1);E[1].position=.46;E[1].color=(.5,)*3+(1,);k=E.new(.30);k.color=(.8,.8,.8,1);k=E.new(.22);k.color=(.30,)*3+(1,)
        sel=new('ShaderNodeSeparateColor');link(N,vo.outputs['Color'],sel.inputs[0]);x=mth('MULTIPLY',mth('MULTIPLY',mth('SUBTRACT',rp.outputs[0],.5),mth('GREATER_THAN',sel.outputs[0],.55)),am);pits=x if pits is None else mth('ADD',pits,x)
    if chunk: # broken sides: raw rock, textured by position, not by the surface map
        ob3=new('ShaderNodeTexCoord').outputs['Object'];ins=mth('MULTIPLY',mth('SUBTRACT',.995,at.outputs['Alpha']),60.,True);keep_=mth('SUBTRACT',1.,ins);rk=noise(6,9,.62,ob3);rk2=noise(22,8,.7,ob3)
        mixv=lambda a,b:mth('ADD',mth('MULTIPLY',a,keep_),mth('MULTIPLY',b,ins))
        al=mixv(al,mth('ADD',.10,mth('MULTIPLY',rk,.62)));he=mixv(he,mth('ADD',mth('MULTIPLY',rk,4.),mth('MULTIPLY',rk2,1.)));fine=mixv(fine,rk2);pits=mth('MULTIPLY',pits,keep_)
    H=mth('ADD',mth('ADD',he,mth('MULTIPLY',fine,.075)),mth('MULTIPLY',pits,1.6))
    # cracks: jagged network that spreads from one side
    nz=new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=5;nz.inputs['Detail'].default_value=6;link(N,dirv,nz.inputs['Vector']);ws=new('ShaderNodeVectorMath');ws.operation='SCALE';link(N,nz.outputs['Color'],ws.inputs[0]);ws.inputs['Scale'].default_value=.38
    wa=new('ShaderNodeVectorMath');link(N,dirv,wa.inputs[0]);link(N,ws.outputs[0],wa.inputs[1]);ve=new('ShaderNodeTexVoronoi');ve.feature='DISTANCE_TO_EDGE';ve.inputs['Scale'].default_value=2.1;link(N,wa.outputs[0],ve.inputs[0])
    crack=val();ds=new('ShaderNodeVectorMath');ds.operation='DISTANCE';g=new('ShaderNodeNewGeometry');link(N,g.outputs['Incoming'],ds.inputs[0]);ct=ds.inputs[1]
    grow=mth('MULTIPLY',mth('SUBTRACT',mth('MULTIPLY',crack,1.75),ds.outputs['Value']),3.,True)
    wid=mth('MULTIPLY',grow,.060);cr=mth('SUBTRACT',1.,mth('DIVIDE',ve.outputs['Distance'],mth('ADD',wid,.0001)),True);cr=mth('MULTIPLY',cr,mth('GREATER_THAN',grow,.001))
    H=mth('SUBTRACT',H,mth('MULTIPLY',cr,.45))
    bp=new('ShaderNodeBump');bp.inputs['Strength'].default_value=1;link(N,H,bp.inputs['Height'])
    sund=new('ShaderNodeVectorMath');sund.operation='DOT_PRODUCT';link(N,bp.outputs[0],sund.inputs[0])
    gs=new('ShaderNodeVectorMath');gs.operation='DOT_PRODUCT';link(N,g.outputs['Normal'],gs.inputs[0])
    lam=mth('MULTIPLY',mth('POWER',mth('MAXIMUM',sund.outputs['Value'],0.),.85),mth('ADD',mth('MULTIPLY',gs.outputs['Value'],3.5),.45,True));alb=mth('POWER',mth('MULTIPLY',mth('ADD',al,mth('MULTIPLY',mth('SUBTRACT',fine,.5),.22)),1.42),2.2)
    e=mth('MULTIPLY',alb,mth('ADD',mth('MULTIPLY',lam,1.75),.014));e=mth('MULTIPLY',e,mth('SUBTRACT',1.,mth('MULTIPLY',mth('POWER',cr,.45),.93)))
    inc=new('ShaderNodeSeparateXYZ');link(N,g.outputs['Incoming'],inc.inputs[0]);hzk=val(.75)
    hz=mth('POWER',mth('SUBTRACT',1.,mth('MULTIPLY',mth('MULTIPLY',inc.outputs[2],-1.),1.7),True),3.)
    c0=new('ShaderNodeCombineColor');link(N,mth('MULTIPLY',e,1.01),c0.inputs[0]);link(N,e,c0.inputs[1]);link(N,mth('MULTIPLY',e,.95),c0.inputs[2])
    core=mth('MULTIPLY',mth('POWER',cr,4.),mth('MULTIPLY',crack,1.5)) # rock heated by the squeezing glows deep inside
    if chunk:core=mth('ADD',core,mth('MULTIPLY',mth('SUBTRACT',.86,at.outputs['Alpha'],True),mth('MULTIPLY',mth('POWER',noise(5,7,.6,ob3),5.),34.)))
    gl=new('ShaderNodeCombineColor');link(N,core,gl.inputs[0]);link(N,mth('MULTIPLY',core,.24),gl.inputs[1]);link(N,mth('MULTIPLY',core,.04),gl.inputs[2])
    ad=new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs['Factor'].default_value=1;link(N,c0.outputs[0],ad.inputs['A']);link(N,gl.outputs[0],ad.inputs['B'])
    mx=new('ShaderNodeMix');mx.data_type='RGBA';link(N,mth('MULTIPLY',hz,hzk),mx.inputs['Factor']);link(N,ad.outputs['Result'],mx.inputs['A'])
    em=new('ShaderNodeEmission');link(N,mx.outputs['Result'],em.inputs[0]);link(N,em.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])
    return dict(M=M,bump=bp,sun=sund.inputs[1],sun2=gs.inputs[1],crack=crack.node.outputs[0],ct=ct,hz=hzk.node.outputs[0],hzc=mx.inputs['B'])
MOON=os.path.exists(f'{MP}/albedo.png');MM=CM=None
if MOON:MM=moonmat('moon');mo.data.materials.clear();mo.data.materials.append(MM['M']);CM=moonmat('chunk',True)
else:mo.hide_render=True
# --- broken Moon: 46 thick shell pieces and gravel
def fracture():
    rg=np.random.default_rng(5);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7,radius=1);o=bpy.context.object;me=o.data;n=len(me.vertices);V=np.empty(n*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);F=np.array([list(p.vertices) for p in me.polygons]);bpy.data.objects.remove(o)
    K=46;i=np.arange(K)+.5;ph=np.arccos(1-2*i/K);th=np.pi*(1+5**.5)*i;S=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)+rg.normal(0,.13,(K,3));S/=np.linalg.norm(S,axis=1)[:,None]
    J=V+.055*np.sin(V[:,[1,2,0]]*17+np.array([0,2,4]))+.03*np.sin(V[:,[2,0,1]]*41);W_=np.argmax(J@S.T+rg.uniform(0,.05,K),1);cf=W_[F[:,0]];out=[]
    for k in range(K):
        f=F[cf==k]
        if len(f)<8:continue
        ids,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3);P=V[ids];c=P.mean(0)*.80;m_=len(ids);dep=.52+.12*np.sin(P@np.array([9.,7,5])*2)
        ed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);es={(a,b) for a,b in ed.tolist()};bd=[(a,b) for a,b in es if (b,a) not in es]
        nbr={};[nbr.setdefault(a,[]).append(b) or nbr.setdefault(b,[]).append(a) for a,b in bd];P=P.copy();P0=P.copy()
        for _ in range(6):
            P1=P.copy()
            for a,l in nbr.items():P1[a]=P[a]*.4+P[l].mean(0)*.6
            P=P1
        P/=np.linalg.norm(P,axis=1)[:,None]
        inn=P*dep[:,None]*.95+.02*np.sin(P*31);vv=[P,inn];ff=[f,f[:,::-1]+m_]
        rows=5;base=2*m_;bi=sorted({a for e in bd for a in e});mp={a:j for j,a in enumerate(bi)};nb=len(bi)
        for r_ in range(1,rows):
            u=r_/rows;q=P[bi]*(1-u)+inn[bi]*u;vv.append(q+.035*np.sin(q*37+r_)*(1-abs(2*u-1)))
        g_=lambda a,r_:a if r_==0 else(a+m_ if r_==rows else base+(r_-1)*nb+mp[a])
        side=[]
        for a,b in bd:
            for r_ in range(rows):side+=[[g_(b,r_),g_(a,r_),g_(a,r_+1)],[g_(b,r_),g_(a,r_+1),g_(b,r_+1)]]
        ff.append(np.array(side));Q=np.concatenate(vv);G_=np.concatenate(ff);me=bpy.data.meshes.new('ch');me.from_pydata((Q-c).tolist(),[],G_.tolist())
        rad=np.linalg.norm(Q,axis=1);dr=Q/rad[:,None];rad[:m_]=1;at=me.color_attributes.new('dir','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.concatenate([dr,rad[:,None]],1).astype(np.float32).ravel());me.polygons.foreach_set('use_smooth',np.array([j<len(f) for j in range(len(G_))]));me.materials.append(CM['M']);me.update()
        o=bpy.data.objects.new('ch',me);sc.collection.objects.link(o);o.visible_shadow=False;o.visible_diffuse=False;out.append((o,Vector(c),rg.normal(0,1,3),rg.random()))
    gr=[];src=[]
    for j in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);o=bpy.context.object;me=o.data
        for v in me.vertices:v.co*=1+.28*math.sin(v.co.x*3.1+j)+.17*math.sin(v.co.y*5.3+j*2)+.10*math.sin(v.co.z*9+j)
        at=me.color_attributes.new('dir','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.array([[*v.co.normalized(),1] for v in me.vertices],np.float32).ravel());me.materials.append(CM['M']);src.append(me);bpy.data.objects.remove(o)
    for j in range(420):
        o=bpy.data.objects.new('gr',src[j%5]);sc.collection.objects.link(o);o.visible_shadow=False;o.visible_diffuse=False;d_=rg.normal(0,1,3);d_/=np.linalg.norm(d_);gr.append((o,d_,rg.random(),.004+.030*rg.random()**4,rg.normal(0,1,3)))
    return out,gr
FR=None
def showmoon(whole,br,center,rad,rot,axis):
    global FR
    mo.hide_render=bool(not whole or br>0)
    if br<=0:
        if FR:
            for o,*_ in FR[0]+FR[1]:o.hide_render=True
        return
    if FR is None:FR=fracture()
    R0=Matrix.Rotation(rot,3,'Z')@Matrix.Rotation(.25,3,'X')
    for o,c,sp_,u in FR[0]:
        w=R0@c;al_=w.dot(axis);o.hide_render=False;push=br*(.20+.42*u);p=w*(1+push)+axis*al_*br*1.05-axis*br*.10
        ang=br*(.35+.9*u);A=Vector(sp_).normalized();o.matrix_world=Matrix.Translation(center+p*rad)@(Matrix.Rotation(ang,3,A)@R0).to_4x4()@Matrix.Scale(rad*.995,4)
    for o,d_,u,z,sp_ in FR[1]:
        w=R0@Vector(d_);al_=w.dot(axis);p=w*(.75+br*(.5+1.5*u))+axis*al_*br*(1.+1.6*u);o.hide_render=bool(u>br*4);o.matrix_world=Matrix.Translation(center+p*rad)@Matrix.Rotation(br*5*u,4,Vector(sp_).normalized())@Matrix.Scale(rad*z,4)
# --- Earth with air, clouds, city lights; rings of Moon rock
def earth():
    global N,new,uv
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=1);E_=bpy.context.object;bpy.ops.object.shade_smooth();E_.visible_shadow=False
    M=bpy.data.materials.new('earth');M.use_nodes=True;N=M.node_tree;N.nodes.clear();new=N.nodes.new;uv=new('ShaderNodeTexCoord').outputs['UV']
    day=img('earth_atmos_2048.jpg','sRGB');ob4=new('ShaderNodeTexCoord').outputs['Object'];wn=new('ShaderNodeTexNoise');wn.inputs['Scale'].default_value=2.2;wn.inputs['Detail'].default_value=3;link(N,ob4,wn.inputs['Vector']);wv=new('ShaderNodeVectorMath');wv.operation='SCALE';wv.inputs['Scale'].default_value=.9;link(N,wn.outputs['Color'],wv.inputs[0]);wa=new('ShaderNodeVectorMath');link(N,ob4,wa.inputs[0]);link(N,wv.outputs[0],wa.inputs[1])
    mp_=new('ShaderNodeMapping');mp_.inputs['Scale'].default_value=(1,1,2.1);link(N,wa.outputs[0],mp_.inputs[0]);cn=new('ShaderNodeTexNoise');cn.inputs['Scale'].default_value=3.4;cn.inputs['Detail'].default_value=12;cn.inputs['Roughness'].default_value=.62;link(N,mp_.outputs[0],cn.inputs['Vector']);cl=mth('MULTIPLY',mth('SUBTRACT',cn.outputs[0],.50),5.5,True);ni=img('earth_lights_2048.png','sRGB');g=new('ShaderNodeNewGeometry');dt=new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';link(N,g.outputs['Normal'],dt.inputs[0]);L_=mth('ADD',mth('MULTIPLY',dt.outputs['Value'],1.15),.06,True)
    a_=new('ShaderNodeMix');a_.data_type='RGBA';link(N,mth('MULTIPLY',cl,.9),a_.inputs['Factor']);link(N,day,a_.inputs['A']);a_.inputs['B'].default_value=(.9,.93,1,1)
    b_=new('ShaderNodeMix');b_.data_type='RGBA';b_.blend_type='MULTIPLY';b_.inputs['Factor'].default_value=1;link(N,a_.outputs['Result'],b_.inputs['A']);k=new('ShaderNodeCombineColor');s_=mth('MULTIPLY',L_,1.9)
    for j in range(3):link(N,s_,k.inputs[j])
    link(N,k.outputs[0],b_.inputs['B'])
    c_=new('ShaderNodeMix');c_.data_type='RGBA';c_.blend_type='ADD';link(N,mth('SUBTRACT',1.,mth('MULTIPLY',L_,5.),True),c_.inputs['Factor']);link(N,b_.outputs['Result'],c_.inputs['A']);link(N,ni,c_.inputs['B'])
    lw=new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.32;rim=mth('MULTIPLY',mth('POWER',lw.outputs['Facing'],2.6),mth('ADD',mth('MULTIPLY',L_,1.5),.04))
    d_=new('ShaderNodeMix');d_.data_type='RGBA';d_.blend_type='ADD';link(N,rim,d_.inputs['Factor']);link(N,c_.outputs['Result'],d_.inputs['A']);d_.inputs['B'].default_value=(.16,.46,1.2,1)
    em=new('ShaderNodeEmission');link(N,d_.outputs['Result'],em.inputs[0]);link(N,em.outputs[0],new('ShaderNodeOutputMaterial').inputs[0]);E_.data.materials.append(M)
    # rings
    n_=360;ri,ro=1.38,1.92;vs=[];fs=[];uvs=[]
    for a in range(n_):
        t_=2*math.pi*a/n_
        for r_ in(ri,ro):vs.append((r_*math.cos(t_),r_*math.sin(t_),0))
        b=(a+1)%n_;fs.append((2*a,2*a+1,2*b+1,2*b))
    me=bpy.data.meshes.new('ring');me.from_pydata(vs,[],fs);R_=bpy.data.objects.new('ring',me);sc.collection.objects.link(R_);R_.visible_shadow=False;R_.visible_diffuse=False
    M=bpy.data.materials.new('ring');M.use_nodes=True;N=M.node_tree;N.nodes.clear();new=N.nodes.new;ob_=new('ShaderNodeTexCoord').outputs['Object'];ln=new('ShaderNodeVectorMath');ln.operation='LENGTH';link(N,ob_,ln.inputs[0]);rr=ln.outputs['Value']
    def band(sc_,det):
        z=new('ShaderNodeTexNoise');z.noise_dimensions='1D';z.inputs['Scale'].default_value=sc_;z.inputs['Detail'].default_value=det;link(N,rr,z.inputs['W']);return z.outputs[0]
    B1=band(9,2);B2=band(60,5);gn=new('ShaderNodeTexNoise');gn.inputs['Scale'].default_value=190;gn.inputs['Detail'].default_value=4;link(N,ob_,gn.inputs['Vector'])
    den=mth('MULTIPLY',mth('SUBTRACT',mth('ADD',mth('MULTIPLY',B1,1.5),mth('MULTIPLY',B2,1.3)),.98),1.7,True);edge=mth('MULTIPLY',mth('MULTIPLY',mth('SUBTRACT',rr,ri),14.,True),mth('MULTIPLY',mth('SUBTRACT',ro,rr),9.,True));den=mth('MULTIPLY',mth('MULTIPLY',den,edge),mth('ADD',.55,mth('MULTIPLY',gn.outputs[0],.8)),True)
    al_=val();den=mth('MULTIPLY',den,al_);co_=new('ShaderNodeMix');co_.data_type='RGBA';link(N,B2,co_.inputs['Factor']);co_.inputs['A'].default_value=(.62,.55,.50,1);co_.inputs['B'].default_value=(1.25,1.16,1.02,1);em=new('ShaderNodeEmission');link(N,co_.outputs['Result'],em.inputs[0]);tr=new('ShaderNodeBsdfTransparent');ms=new('ShaderNodeMixShader');link(N,den,ms.inputs[0]);link(N,tr.outputs[0],ms.inputs[1]);link(N,em.outputs[0],ms.inputs[2]);link(N,ms.outputs[0],new('ShaderNodeOutputMaterial').inputs[0]);me.materials.append(M)
    return E_,dt.inputs[1],R_,al_.node.outputs[0],em.inputs[1]
EA=None;FXS=FX.Fx(sc)
# --- night sky with stars
W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;N=W.node_tree;N.nodes.clear();new=N.nodes.new
tc=new('ShaderNodeTexCoord').outputs['Generated'];sp=new('ShaderNodeSeparateXYZ');link(N,tc,sp.inputs[0]);rp=new('ShaderNodeValToRGB');link(N,sp.outputs[2],rp.inputs[0]);E=rp.color_ramp.elements;E[0].position=0;E[0].color=(.075,.16,.34,1);E[1].position=.8;E[1].color=(.006,.013,.045,1);q=E.new(.3);q.color=(.022,.052,.15,1)
vo=new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=55;link(N,tc,vo.inputs[0]);cs=new('ShaderNodeSeparateColor');link(N,vo.outputs['Color'],cs.inputs[0])
star=mth('MULTIPLY',mth('LESS_THAN',vo.outputs['Distance'],.055),mth('POWER',cs.outputs[0],5.));star=mth('MULTIPLY',star,mth('MULTIPLY',mth('SUBTRACT',sp.outputs[2],.08,True),8.))
ad=new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs['Factor'].default_value=1;link(N,rp.outputs[0],ad.inputs['A']);link(N,star,ad.inputs['B'])
CL=MT.clouds(N,rp.outputs[0],tc,sp);link(N,CL['out'],ad.inputs['A']);SKY_=[E[0],E[1],E[2]];stk=val(1.);stm=mth('MULTIPLY',star,stk);link(N,stm,ad.inputs['B'])
bg=new('ShaderNodeBackground');link(N,ad.outputs['Result'],bg.inputs[0]);link(N,bg.outputs[0],new('ShaderNodeOutputWorld').inputs[0])
# --- lights: the huge Moon as a wide soft source, warm street lamps, soft front bounce for faces
def lamp(kind,name,en,col,**k):
    L=bpy.data.lights.new(name,kind);L.energy=en;L.color=col
    for a,b in k.items():setattr(L,a,b)
    o=bpy.data.objects.new(name,L);sc.collection.objects.link(o);return o
key=lamp('SUN','moon',4.2,(.70,.84,1.));fr=lamp('AREA','front',60,(1,.86,.72),size=3.)
LL=[]
for x,z in((-1.55,-1.1),(1.75,-.25),(-1.75,-5.),(1.7,-5.6)):
    l=lamp('POINT','l',75,(1,.62,.28),shadow_soft_size=.16);l.location=(x,-z,3.38);l.visible_camera=False;LL.append(l)
rl=lamp('AREA','rim',0,(.75,.88,1.),size=2.5);lv=[]
for z in(4,1.5,-1,-4,-8):l=lamp('AREA','lava',0,(1,.30,.06),size=1.2);l.location=(.1,-z,-.95);l.rotation_euler=(math.pi,0,0);l.visible_camera=False;lv.append(l)
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=SMP;cy.use_denoising=True;cy.use_adaptive_sampling=True;cy.max_bounces=5;cy.transparent_max_bounces=16;cy.volume_bounces=1;cy.volume_biased=False;cy.sample_clamp_indirect=4;sc.render.resolution_x=WID;sc.render.resolution_y=WID*16//9;sc.render.use_persistent_data=False
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Punchy';sc.view_settings.exposure=.5;sc.render.image_settings.file_format='PNG'
for f in [x for x in range(F0,F1,ST) if os.path.exists(f'{D}/{x:04d}.bin')]:
    t0=time.time();n,m,V,F,C,XR=load(f);so=np.isin(F[:,3],SOFT);me=mesh(n,int((~so).sum()),V,F[~so]);me2=mesh(n,int(so.sum()),V,F[so])
    if ob is None:
        ob=bpy.data.objects.new('s',me);sc.collection.objects.link(ob);w=ob.modifiers.new('w','WELD');w.merge_threshold=.0005;es=ob.modifiers.new('e','EDGE_SPLIT');es.split_angle=math.radians(38)
        ob2=bpy.data.objects.new('soft',me2);sc.collection.objects.link(ob2);w=ob2.modifiers.new('w','WELD');w.merge_threshold=.0005
    else:old=ob.data;ob.data=me;bpy.data.meshes.remove(old);old=ob2.data;ob2.data=me2;bpy.data.meshes.remove(old)
    ax=T(C[3:12].reshape(3,3));e=T(C[None,:3])[0];co.matrix_world=Matrix([[ax[0][i],ax[1][i],ax[2][i],e[i]] for i in range(3)]+[[0,0,0,1]]);cam.lens=36*float(C[12]);cam.dof.focus_distance=float(C[18]);cam.dof.aperture_fstop=2.8 if C[18]<4 else 8.
    cam.dof.aperture_fstop=float(C[50])
    d=Vector(T(C[None,13:16])[0]).normalized();r=float(C[16]);ey=Vector(e);sp_=C[49]>0;rad=DM*math.sin(r);rot=float(C[17])
    mo.location=ey+d*DM;mo.scale=(rad,)*3;mo.rotation_euler=(.25,0,rot);s=(d*-.52+Vector((0,0,1)).cross(d).normalized()*.74+Vector((0,0,.42))).normalized()
    sidev=d.cross(Vector((0,0,1))).normalized();ctr=(d+sidev*(-.22)*r*2+Vector((0,0,-.10))*r*2).normalized()
    if MOON:
        for Q in(MM,CM):Q['sun'].default_value=s;Q['sun2'].default_value=s;Q['crack'].default_value=float(C[45]);Q['ct'].default_value=-ctr;Q['hz'].default_value=0. if sp_ else float(C[54]);Q['hzc'].default_value=(*[float(v) for v in C[25:28]],1)
        # the crack front is measured in view directions: scale it by the apparent size
        for Q in(MM,CM):Q['crack'].default_value=float(C[45])*(1. if C[45]<=0 else min(1.,1.3*r+.35))
        MM['bump'].inputs['Distance'].default_value=rad*.022;CM['bump'].inputs['Distance'].default_value=rad*.022
        ax_=(Vector((.25,.15,-1)) if sp_ else (d*.35+Vector((.9,0,-.45)))).normalized();showmoon(C[48]>0,float(C[46]),ey+d*DM,rad,rot,ax_)
    if (C[52]>0 or C[47]>0) and EA is None:EA=earth()
    if EA:
        E_,sin_,R_,ra,rs=EA;pc=Vector(T(C[None,56:59])[0]);pole=Vector(T(C[None,59:62])[0]).normalized();er=float(C[53]);qv=Vector((0,0,1)).rotation_difference(pole).to_matrix()
        E_.hide_render=bool(C[52]<=0);R_.hide_render=bool(C[47]<=0);sin_.default_value=Vector((-.75,-.45,.42)).normalized();E_.matrix_world=Matrix.Translation(ey+pc)@(qv@Matrix.Rotation(1.9+float(C[55])*.05,3,'Z')).to_4x4()@Matrix.Scale(er,4);R_.matrix_world=Matrix.Translation(ey+pc)@qv.to_4x4()@Matrix.Scale(er,4);ra.default_value=float(C[47]);rs.default_value=1.25 if sp_ else .85
    lin=lambda k:(*[float(v) for v in C[k:k+3]],1)
    if sp_:
        for q_ in SKY_:q_.color=(.0012,.0016,.004,1)
    else:SKY_[0].color=lin(25);SKY_[1].color=lin(22);SKY_[2].color=lin(19)
    rich=float(C[79]);VS=sc.view_settings;VS.view_transform='Khronos PBR Neutral' if rich else 'AgX';VS.look='None' if rich else 'AgX - Punchy'  # bright pure colours or the old soft ones
    stk.node.outputs[0].default_value=float(C[28]);MT.sky_frame(CL,C,T);MT.fog_frame(C);FXS.frame(XR);co.matrix_world.translation;sc.view_settings.exposure=float(C[29])+rich
    kd=Vector(T(C[None,34:37])[0]);kd=d if kd.length<.01 else kd.normalized();key.rotation_euler=kd.to_track_quat('Z','Y').to_euler();key.data.angle=min(2*r,.5);sl=float(C[73]) if sp_ else 1.;key.data.energy=sl*float(C[30]);key.data.color=[float(v) for v in C[31:34]]
    foc=ey-Vector(ax[2])*float(C[18]);up=Vector((0,0,1));rt=Vector(ax[0])
    fr.location=ey-rt*1.3+up*1.5;fr.rotation_euler=(foc-fr.location).to_track_quat('-Z','Y').to_euler();fr.data.energy=sl*.56*float(C[37])*(max(1.,float(C[18]))/4.)**1.4;fr.data.color=[float(v) for v in C[38:41]];fr.visible_glossy=False
    rl.location=foc+kd*4+up*1.5+rt*1.6;rl.rotation_euler=(foc-rl.location).to_track_quat('-Z','Y').to_euler();rl.data.energy=sl*620*float(C[70]);rl.data.color=key.data.color;rl.visible_camera=False;rl.visible_glossy=False
    for n_,l in enumerate(LL):l.data.energy=85*float(C[41+n_])
    for l in lv:l.data.energy=55*float(C[51])
    sc.render.filepath=f'{OUT}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0,1),flush=True)
