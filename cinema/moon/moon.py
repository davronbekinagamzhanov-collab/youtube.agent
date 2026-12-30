# moon.py dumps_dir maps_dir out_dir width samples first last [step] : Blender Cycles render of shot.cpp geometry
import bpy,numpy as np,struct,sys,math,time,os
from mathutils import Matrix,Vector
D,MP,OUT=sys.argv[1:4];WID,SMP,F0,F1=map(int,sys.argv[4:8]);ST=int(sys.argv[8]) if len(sys.argv)>8 else 1
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
T=lambda p:np.stack([p[:,0],-p[:,2],p[:,1]],1)
NM="SET,PANE,SKY,BRIGHT,LAMP,DECOR,INK,MATTE,GLAZE,EYE,METAL,WOOD,CLOTH,SKIN,HAIR,PAINT,SILK,CHIN,PITCH,HATCH,PORE,GLOW,IRIS,SPECK,PLEAT,FOLD,STRIPE,GOLD,LEAF,PASTE".split(',')
R=dict(METAL=(.32,.8),GOLD=(.22,1),GLAZE=(.15,0),EYE=(.05,0),IRIS=(.05,0),SKIN=(.42,0),HAIR=(.42,0),CLOTH=(.85,0),WOOD=(.55,0),DECOR=(.30,0),LEAF=(.6,0))
def link(N,a,b):N.links.new(a,b)
def mat(k):
    M=bpy.data.materials.new(k);M.use_nodes=True;N=M.node_tree;p=N.nodes['Principled BSDF'];a=N.nodes.new('ShaderNodeAttribute');a.attribute_name='Col'
    link(N,a.outputs['Color'],p.inputs['Base Color']);r,me=R.get(k,(.6,0));p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me
    if k=='SKIN':p.inputs['Subsurface Weight'].default_value=.15;p.inputs['Subsurface Radius'].default_value=(.12,.05,.03);p.inputs['Coat Weight'].default_value=.12
    if k=='CLOTH':p.inputs['Sheen Weight'].default_value=.05
    if k in('BRIGHT','SPECK'):link(N,a.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=2.2
    if k in('CLOTH','DECOR','WOOD','LEAF','SKIN'):
        nz=N.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value={'CLOTH':70,'DECOR':9,'WOOD':20,'LEAF':25,'SKIN':160}[k];nz.inputs['Detail'].default_value=5
        g=N.nodes.new('ShaderNodeNewGeometry');link(N,g.outputs['Position'],nz.inputs['Vector'])
        bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value={'CLOTH':.25,'DECOR':.45,'WOOD':.4,'LEAF':.6,'SKIN':.04}[k];bp.inputs['Distance'].default_value=.02;link(N,nz.outputs[0],bp.inputs['Height']);link(N,bp.outputs[0],p.inputs['Normal'])
    return M
MATS={}
def load(f):
    b=open(f'{D}/{f:04d}.bin','rb').read();n,m=struct.unpack('2i',b[:8]);o=8
    V=np.frombuffer(b,np.float32,n*6,o).reshape(n,6);o+=n*24;F=np.frombuffer(b,np.int32,m*4,o).reshape(m,4);o+=m*16;return n,m,V,F,np.frombuffer(b,np.float32,19,o)
def mesh(n,m,V,F):
    me=bpy.data.meshes.new('s');me.vertices.add(n);me.vertices.foreach_set('co',T(V[:,:3]).astype(np.float32).ravel());me.loops.add(m*3);me.loops.foreach_set('vertex_index',F[:,:3].ravel().astype(np.int32));me.polygons.add(m)
    me.polygons.foreach_set('loop_start',np.arange(0,m*3,3,dtype=np.int32));us=sorted(set(F[:,3].tolist()))
    for u in us:me.materials.append(MATS.setdefault(u,mat(NM[u])) if u not in MATS else MATS[u])
    ix=np.zeros(64,np.int32);ix[us]=np.arange(len(us));me.polygons.foreach_set('material_index',ix[F[:,3]]);me.polygons.foreach_set('use_smooth',np.ones(m,bool))
    col=(np.clip(V[:,3:],0,300)/255.)**2.2;at=me.color_attributes.new('Col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.concatenate([col,np.ones((n,1))],1).astype(np.float32).ravel());me.update();me.validate();return me
ob=None;cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.clip_end=5000;cam.dof.use_dof=True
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
al=img('albedo.png','Non-Color');he=img('height.png','Non-Color')
bp=new('ShaderNodeBump');bp.inputs['Strength'].default_value=1;link(N,he,bp.inputs['Height'])
sund=new('ShaderNodeVectorMath');sund.operation='DOT_PRODUCT';link(N,bp.outputs[0],sund.inputs[0])
lam=mth('POWER',mth('MAXIMUM',sund.outputs['Value'],0.),.85);alb=mth('POWER',mth('MULTIPLY',al,1.42),2.4)
e=mth('MULTIPLY',alb,mth('ADD',mth('MULTIPLY',lam,1.75),.012))
g=new('ShaderNodeNewGeometry');inc=new('ShaderNodeSeparateXYZ');link(N,g.outputs['Incoming'],inc.inputs[0])
hz=mth('POWER',mth('SUBTRACT',1.,mth('MULTIPLY',mth('MULTIPLY',inc.outputs[2],-1.),1.7),True),3.) # haze near the horizon
c0=new('ShaderNodeCombineColor');link(N,mth('MULTIPLY',e,1.03),c0.inputs[0]);link(N,e,c0.inputs[1]);link(N,mth('MULTIPLY',e,.88),c0.inputs[2])
mx=new('ShaderNodeMix');mx.data_type='RGBA';link(N,mth('MULTIPLY',hz,.75),mx.inputs['Factor']);link(N,c0.outputs[0],mx.inputs['A']);mx.inputs['B'].default_value=(.075,.16,.34,1)
em=new('ShaderNodeEmission');link(N,mx.outputs['Result'],em.inputs[0]);link(N,em.outputs[0],new('ShaderNodeOutputMaterial').inputs[0]);mo.data.materials.clear();mo.data.materials.append(M)
# --- night sky with stars
W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;N=W.node_tree;N.nodes.clear();new=N.nodes.new
tc=new('ShaderNodeTexCoord').outputs['Generated'];sp=new('ShaderNodeSeparateXYZ');link(N,tc,sp.inputs[0]);rp=new('ShaderNodeValToRGB');link(N,sp.outputs[2],rp.inputs[0]);E=rp.color_ramp.elements;E[0].position=0;E[0].color=(.075,.16,.34,1);E[1].position=.8;E[1].color=(.006,.013,.045,1);q=E.new(.3);q.color=(.022,.052,.15,1)
vo=new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=55;link(N,tc,vo.inputs[0]);cs=new('ShaderNodeSeparateColor');link(N,vo.outputs['Color'],cs.inputs[0])
star=mth('MULTIPLY',mth('LESS_THAN',vo.outputs['Distance'],.055),mth('POWER',cs.outputs[0],5.));star=mth('MULTIPLY',star,mth('MULTIPLY',mth('SUBTRACT',sp.outputs[2],.08,True),8.))
ad=new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs['Factor'].default_value=1;link(N,rp.outputs[0],ad.inputs['A']);link(N,star,ad.inputs['B'])
bg=new('ShaderNodeBackground');link(N,ad.outputs['Result'],bg.inputs[0]);link(N,bg.outputs[0],new('ShaderNodeOutputWorld').inputs[0])
# --- lights: the huge Moon as a wide soft source, warm street lamps, soft front bounce for faces
def lamp(kind,name,en,col,**k):
    L=bpy.data.lights.new(name,kind);L.energy=en;L.color=col
    for a,b in k.items():setattr(L,a,b)
    o=bpy.data.objects.new(name,L);sc.collection.objects.link(o);return o
key=lamp('SUN','moon',4.2,(.70,.84,1.));fr=lamp('AREA','front',60,(1,.86,.72),size=3.)
for x,z in((-1.55,-1.1),(1.75,-.25),(-1.75,-5.),(1.7,-5.6)):
    l=lamp('POINT','l',75,(1,.62,.28),shadow_soft_size=.16);l.location=(x,-z,3.38);l.visible_camera=False
for z in(-12.,):l=lamp('POINT','l',160,(1,.62,.28),shadow_soft_size=.3);l.location=(0,-z,3.)
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=SMP;cy.use_denoising=True;cy.use_adaptive_sampling=True;cy.max_bounces=4;cy.sample_clamp_indirect=4;sc.render.resolution_x=WID;sc.render.resolution_y=WID*16//9;sc.render.use_persistent_data=False
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Punchy';sc.view_settings.exposure=.5;sc.render.image_settings.file_format='PNG'
sund_in=sund.inputs[1]
for f in range(F0,F1,ST):
    t0=time.time();n,m,V,F,C=load(f);me=mesh(n,m,V,F)
    if ob is None:
        ob=bpy.data.objects.new('s',me);sc.collection.objects.link(ob);w=ob.modifiers.new('w','WELD');w.merge_threshold=.0005;es=ob.modifiers.new('e','EDGE_SPLIT');es.split_angle=math.radians(38)
    else:old=ob.data;ob.data=me;bpy.data.meshes.remove(old)
    ax=T(C[3:12].reshape(3,3));e=T(C[None,:3])[0];co.matrix_world=Matrix([[ax[0][i],ax[1][i],ax[2][i],e[i]] for i in range(3)]+[[0,0,0,1]]);cam.lens=36*float(C[12]);cam.dof.focus_distance=float(C[18]);cam.dof.aperture_fstop=2.8 if C[18]<4 else 8.
    d=Vector(T(C[None,13:16])[0]).normalized();r=float(C[16]);mo.location=Vector(e)+d*DM;rad=DM*math.sin(r);mo.scale=(rad,)*3;mo.rotation_euler=(.25,0,float(C[17])+math.pi*.5*0);bp.inputs['Distance'].default_value=rad*.022
    s=Vector((-.80,-.40,.48)).normalized();sund_in.default_value=s
    key.rotation_euler=d.to_track_quat('Z','Y').to_euler();key.data.angle=min(2*r,1.2)
    fr.location=Vector(e)+Vector((-1.2,-.6,1.6));fr.rotation_euler=(Vector(e)-d*0+Vector((0,4,-.2))-fr.location).to_track_quat('-Z','Y').to_euler();fr.data.energy=70 if C[18]>4 else 62
    sc.render.filepath=f'{OUT}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0,1),flush=True)
