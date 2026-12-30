import bpy, numpy as np, struct, sys, math, time
from mathutils import Matrix, Vector
b=open((sys.argv[4] if len(sys.argv)>4 else '/tmp/bl/s.bin'),'rb').read(); n,m=struct.unpack('2i',b[:8]); o=8
V=np.frombuffer(b,np.float32,n*6,o).reshape(n,6); o+=n*24
F=np.frombuffer(b,np.int32,m*4,o).reshape(m,4); o+=m*16
C=np.frombuffer(b,np.float32,13,o)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
T=lambda p:np.stack([p[:,0],-p[:,2],p[:,1]],1)
NM="SET,PANE,SKY,BRIGHT,LAMP,DECOR,INK,MATTE,GLAZE,EYE,METAL,WOOD,CLOTH,SKIN,HAIR,PAINT,SILK,CHIN,PITCH,HATCH,PORE,GLOW,IRIS,SPECK,PLEAT,FOLD,STRIPE,GOLD,LEAF,PASTE".split(',')
R=dict(METAL=(.32,.8),GOLD=(.22,1),GLAZE=(.18,0),EYE=(.05,0),IRIS=(.05,0),SKIN=(.42,0),HAIR=(.45,0),CLOTH=(.85,0),WOOD=(.55,0),DECOR=(.75,0),LEAF=(.6,0))
def mat(k):
    M=bpy.data.materials.new(k); M.use_nodes=True; N=M.node_tree; p=N.nodes['Principled BSDF']; a=N.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'
    N.links.new(a.outputs['Color'],p.inputs['Base Color']); r,me=R.get(k,(.6,0)); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=me
    if k in('SKIN',): p.inputs['Subsurface Weight'].default_value=.18; p.inputs['Subsurface Radius'].default_value=(.12,.05,.03); p.inputs['Coat Weight'].default_value=.15
    if k in('CLOTH',): p.inputs['Sheen Weight'].default_value=.06
    if k in('BRIGHT','SPECK'): p.inputs['Emission Color'].default_value=(1,.95,.8,1); p.inputs['Emission Strength'].default_value=2
    if k in('CLOTH','DECOR','WOOD','LEAF','SKIN'):
        nz=N.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value={'CLOTH':90,'DECOR':14,'WOOD':20,'LEAF':25,'SKIN':160}[k]; nz.inputs['Detail'].default_value=6
        g=N.nodes.new('ShaderNodeNewGeometry'); N.links.new(g.outputs['Position'],nz.inputs['Vector'])
        bp=N.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value={'CLOTH':.35,'DECOR':.5,'WOOD':.4,'LEAF':.6,'SKIN':.06}[k]; bp.inputs['Distance'].default_value=.02; N.links.new(nz.outputs[0],bp.inputs['Height']); N.links.new(bp.outputs[0],p.inputs['Normal'])
        if k in('DECOR','WOOD','LEAF'):
            mx=N.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.55; N.links.new(a.outputs['Color'],mx.inputs['A']); N.links.new(nz.outputs[0],mx.inputs['B']); N.links.new(mx.outputs['Result'],p.inputs['Base Color'])
    return M
me=bpy.data.meshes.new('s'); me.from_pydata(T(V[:,:3]).tolist(),[],F[:,:3].tolist()); 
col=(np.clip(V[:,3:],0,255)/255.)**2.2; col=np.concatenate([np.minimum(col,1),np.ones((n,1))],1).astype(np.float32)
at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',col.ravel())
us=sorted(set(F[:,3])); ix={u:i for i,u in enumerate(us)}
for u in us: me.materials.append(mat(NM[u]))
me.polygons.foreach_set('material_index',np.array([ix[u] for u in F[:,3]],np.int32)); me.polygons.foreach_set('use_smooth',np.ones(m,bool)); me.validate(); me.update()
ob=bpy.data.objects.new('s',me); sc.collection.objects.link(ob); md=ob.modifiers.new('w','WELD'); md.merge_threshold=.0005
es=ob.modifiers.new('e','EDGE_SPLIT'); es.split_angle=math.radians(38)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
ax=C[3:12].reshape(3,3); ax=T(ax); e=T(C[None,:3])[0]
co.matrix_world=Matrix([[ax[0][i],ax[1][i],ax[2][i],e[i]] for i in range(3)]+[[0,0,0,1]])
cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=36*float(C[12]); cam.dof.use_dof=True; cam.dof.focus_distance=5.4; cam.dof.aperture_fstop=1.4
# giant moon
bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=34,location=(-6,95,40)); mo=bpy.context.object; bpy.ops.object.shade_smooth()
M=bpy.data.materials.new('moon'); M.use_nodes=True; N=M.node_tree; p=N.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=1
tc=N.nodes.new('ShaderNodeTexCoord'); n1=N.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.05; n1.inputs['Detail'].default_value=8; N.links.new(tc.outputs['Object'],n1.inputs['Vector'])
rp=N.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.40; rp.color_ramp.elements[0].color=(.16,.17,.19,1); rp.color_ramp.elements[1].position=.60; rp.color_ramp.elements[1].color=(.72,.70,.66,1); N.links.new(n1.outputs[0],rp.inputs[0]); N.links.new(rp.outputs[0],p.inputs['Base Color'])
prev=None
for sca,st in((.12,1.),(.35,.7),(1.,.5)):
    v=N.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sca; N.links.new(tc.outputs['Object'],v.inputs['Vector']); cr=N.nodes.new('ShaderNodeValToRGB'); E=cr.color_ramp.elements; E[0].position=.0; E[0].color=(.2,.2,.2,1); E[1].position=.34; E[1].color=(.5,.5,.5,1); q=E.new(.25); q.color=(1,1,1,1); q=E.new(.17); q.color=(.25,.25,.25,1); N.links.new(v.outputs[0],cr.inputs[0])
    bp=N.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=1.2/sca*.12; N.links.new(cr.outputs[0],bp.inputs['Height'])
    if prev: N.links.new(prev.outputs[0],bp.inputs['Normal'])
    prev=bp
N.links.new(prev.outputs[0],p.inputs['Normal']); mo.data.materials.clear(); mo.data.materials.append(M)
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; wn=W.node_tree; bg=wn.nodes.get('Background') or wn.nodes.new('ShaderNodeBackground'); sk=wn.nodes.new('ShaderNodeTexSky')
sk.sun_elevation=math.radians(14); sk.sun_rotation=math.radians(215); sk.sun_disc=False; wn.links.new(sk.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=float(sys.argv[3]) if len(sys.argv)>3 else .12
if not bg.outputs[0].links: wn.links.new(bg.outputs[0],(wn.nodes.get('World Output') or wn.nodes.new('ShaderNodeOutputWorld')).inputs[0])
L=bpy.data.lights.new('sun','SUN'); L.energy=5.0; L.angle=math.radians(2.5); L.color=(1,.78,.52); lo=bpy.data.objects.new('sun',L); sc.collection.objects.link(lo); lo.rotation_euler=(math.radians(58),0,math.radians(-38))
A=bpy.data.lights.new('rim','AREA'); A.energy=260; A.size=4; A.color=(.55,.72,1); ao=bpy.data.objects.new('rim',A); sc.collection.objects.link(ao); ao.location=(-3.2,4.5,4.6); ao.rotation_euler=(Vector((0,-.4,1.6))-Vector(ao.location)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=int(sys.argv[2]); sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.max_bounces=5; sc.render.resolution_x=int(sys.argv[1]); sc.render.resolution_y=int(sys.argv[1])*16//9
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.55; sc.render.filepath=sys.argv[5] if len(sys.argv)>5 else '/tmp/bl/new.png'
t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',time.time()-t)
