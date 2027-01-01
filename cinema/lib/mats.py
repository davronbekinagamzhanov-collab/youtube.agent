# mats.py: extra materials, haze, clouds. Colour always comes from the mesh ("Col"), so C++ picks the tint.
import bpy,os
from fx import Nodes
NAMES="GLASS,WET,STONE,ICE,LEATHER,SNOW,SAND,RUST,OCEAN,FOAM,LAVAROCK,STAR,STEEL,EARTHSOIL,CLOUD,CLIFF"
FOG=[];ENVS=['apartment','lobby','sunset','night','city']
def base(k,rough=.5,metal=0.):
    M=bpy.data.materials.new(k);M.use_nodes=True;N=Nodes(M);p=N.new('BsdfPrincipled');o=N.new('OutputMaterial');N.put(p.outputs[0],o.inputs[0]);a=N.new('Attribute');a.attribute_name='Col'
    N.put(a.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;l=N.new('Attribute');l.attribute_name='Loc';pos=l.outputs['Vector'];return M,N,p,a.outputs['Color'],pos
def bump(N,p,h,st,di):
    b=N.new('Bump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;N.put(h,b.inputs['Height']);N.put(b.outputs[0],p.inputs['Normal'])
def tint(N,c,f,lo,hi): # colour * (lo..hi) by f
    k=N.m('MULTIPLY_ADD',f,hi-lo,lo);x=N.new('VectorMath');x.operation='SCALE';N.put(c,x.inputs[0]);N.put(k,x.inputs['Scale']);return x.outputs[0]
def mixc(N,f,a,b):
    x=N.new('Mix');x.data_type='RGBA';N.put(f,x.inputs['Factor']);N.put(a,x.inputs['A']);N.put(b,x.inputs['B']);return x.outputs['Result']
def voro(N,pos,sc,feature='F1'):
    v=N.new('TexVoronoi');v.feature=feature;v.inputs['Scale'].default_value=sc;N.put(pos,v.inputs[0]);return v
def glass():
    M,N,p,c,pos=base('GLASS',.02);p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.45
    lp=N.new('LightPath');t=N.new('BsdfTransparent');t.inputs[0].default_value=(.9,.95,.95,1);x=N.new('MixShader');N.put(lp.outputs['Is Shadow Ray'],x.inputs[0]);N.put(p.outputs[0],x.inputs[1]);N.put(t.outputs[0],x.inputs[2]);N.put(x.outputs[0],[n for n in N.T.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]);return M
def wet():
    M,N,p,c,pos=base('WET');pud=N.ss(.47,.60,N.noise(pos,.42,3));g=N.noise(pos,38,6,.7);N.put(tint(N,c,N.m('MULTIPLY',g,N.m('SUBTRACT',1.,N.m('MULTIPLY',pud,.6))),.35,1.35),p.inputs['Base Color'])
    N.put(N.m('MULTIPLY_ADD',pud,-.40,.44),p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.7;bump(N,p,N.m('MULTIPLY',g,N.m('SUBTRACT',1.,pud)),.55,.02);return M
def stone():
    M,N,p,c,pos=base('STONE',.82);n=N.noise(pos,2.2,9,.62);v=voro(N,pos,1.6).outputs['Distance'];h=N.m('ADD',n,N.m('MULTIPLY',v,.35));N.put(tint(N,c,n,.45,1.5),p.inputs['Base Color']);bump(N,p,h,.8,.14);return M
def ice():
    M,N,p,c,pos=base('ICE',.10);p.inputs['Transmission Weight'].default_value=.55;p.inputs['IOR'].default_value=1.31;p.inputs['Subsurface Weight'].default_value=.4;p.inputs['Subsurface Radius'].default_value=(.1,.25,.4)
    wv=N.new('VectorMath');wv.operation='ADD';nz=N.new('TexNoise');nz.inputs['Scale'].default_value=2;N.put(pos,nz.inputs['Vector']);N.put(pos,wv.inputs[0]);N.put(nz.outputs['Color'],wv.inputs[1]);cr=N.ss(.035,.0,voro(N,wv.outputs[0],1.7,'DISTANCE_TO_EDGE').outputs['Distance'])
    N.put(mixc(N,N.m('MULTIPLY',cr,.7),c,(1,1,1,1)),p.inputs['Base Color']);bump(N,p,N.m('ADD',N.noise(pos,3,6),N.m('MULTIPLY',cr,.3)),.35,.05);return M
def leather():
    M,N,p,c,pos=base('LEATHER',.36);v=voro(N,pos,75).outputs['Distance'];n=N.noise(pos,14,5);N.put(tint(N,c,n,.6,1.35),p.inputs['Base Color']);bump(N,p,N.m('ADD',N.m('MULTIPLY',v,-1.),N.m('MULTIPLY',n,.6)),.4,.012);p.inputs['Coat Weight'].default_value=.25;p.inputs['Coat Roughness'].default_value=.3;return M
def snow(): # packed snow: soft light inside, fine grain, a few tiny glints
    M,N,p,c,pos=base('SNOW',.62);p.inputs['Subsurface Weight'].default_value=.45;p.inputs['Subsurface Radius'].default_value=(.05,.09,.15);p.inputs['Subsurface Scale'].default_value=.6
    big=N.noise(pos,1.5,6,.6);mid=N.noise(pos,9,5,.62);fin=N.noise(pos,85,3,.7);N.put(tint(N,c,N.m('ADD',N.m('MULTIPLY',big,.6),N.m('MULTIPLY',mid,.4)),.86,1.10),p.inputs['Base Color'])
    bump(N,p,N.m('ADD',N.m('ADD',big,N.m('MULTIPLY',mid,.30)),N.m('MULTIPLY',fin,.07)),.55,.13);g=voro(N,pos,150);sc=N.new('SeparateColor');N.put(g.outputs['Color'],sc.inputs[0]);N.put(N.m('MULTIPLY_ADD',N.m('GREATER_THAN',sc.outputs[0],.93),-.45,.62),p.inputs['Roughness']);return M
def cloud(): # white body, edge dissolves into air, light goes through it
    M,N,p,c,pos=base('CLOUD',1.);p.inputs['Specular IOR Level'].default_value=0;p.inputs['Subsurface Weight'].default_value=.6;p.inputs['Subsurface Radius'].default_value=(.35,.38,.42);n=N.noise(pos,1.7,8,.62);bump(N,p,N.m('ADD',n,N.m('MULTIPLY',N.noise(pos,6,6,.65),.4)),.55,.16)
    N.put(c,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.16;lw=N.new('LayerWeight');lw.inputs[0].default_value=.5;f=N.m('ADD',lw.outputs['Facing'],N.m('MULTIPLY',N.m('SUBTRACT',N.noise(pos,2.6,8,.66),.5),.75));a=N.ss(.50,.98,f);t=N.new('BsdfTransparent');x=N.new('MixShader');o=[n_ for n_ in N.T.nodes if n_.type=='OUTPUT_MATERIAL'][0]
    N.put(a,x.inputs[0]);N.put(p.outputs[0],x.inputs[1]);N.put(t.outputs[0],x.inputs[2]);N.put(x.outputs[0],o.inputs[0]);return M
def cliff(): # rock in layers, snow lies only where it can lie: on ledges. Sharp at any distance
    M,N,p,c,pos=base('CLIFF',.86);mp=N.new('Mapping');mp.inputs['Scale'].default_value=(1,1,2.6);N.put(pos,mp.inputs[0]);q=mp.outputs[0];a=N.noise(q,.55,10,.62);b=N.noise(q,2.6,9,.66);e=voro(N,q,.55,'DISTANCE_TO_EDGE').outputs['Distance'];cr=N.ss(.0,.10,N.m('ADD',e,N.m('MULTIPLY',N.m('SUBTRACT',b,.5),.45)))
    sp=N.new('SeparateColor');N.put(c,sp.inputs[0]);given=N.ss(.30,.80,sp.outputs[0]);nm=N.new('SeparateXYZ');N.put(N.new('NewGeometry').outputs['Normal'],nm.inputs[0]);led=N.m('ADD',N.m('MULTIPLY',nm.outputs[2],.55),N.m('MULTIPLY',N.m('SUBTRACT',b,.5),1.0));sn=N.ss(.44,.54,N.m('ADD',N.m('MULTIPLY',given,.62),led))
    rk=N.new('VectorMath');rk.operation='SCALE';N.put(mixc(N,N.ss(.35,.65,a),(.085,.090,.135,1),(.27,.235,.255,1)),rk.inputs[0]);N.put(N.m('MULTIPLY',N.m('MULTIPLY_ADD',b,1.1,.50),N.m('MULTIPLY_ADD',cr,.22,.78)),rk.inputs['Scale']);N.put(mixc(N,sn,rk.outputs[0],(.88,.93,1,1)),p.inputs['Base Color']);N.put(N.m('MULTIPLY_ADD',sn,-.25,.88),p.inputs['Roughness'])
    bump(N,p,N.m('ADD',N.m('MULTIPLY',N.m('ADD',N.m('ADD',a,N.m('MULTIPLY',b,.55)),N.m('MULTIPLY',cr,.07)),N.m('MULTIPLY_ADD',sn,-.75,1.)),N.m('MULTIPLY',sn,.10)),.9,.30);return M
def sand():
    M,N,p,c,pos=base('SAND',.9);n=N.noise(pos,2.5,8,.65);w=N.new('TexWave');w.inputs['Scale'].default_value=1.3;w.inputs['Distortion'].default_value=5;w.inputs['Detail'].default_value=3;N.put(pos,w.inputs['Vector']);N.put(tint(N,c,n,.65,1.3),p.inputs['Base Color']);bump(N,p,N.m('ADD',N.m('MULTIPLY',w.outputs[1],.4),N.m('ADD',n,N.m('MULTIPLY',N.noise(pos,90,2),.15))),.5,.07);return M
def rust():
    M,N,p,c,pos=base('RUST');r=N.ss(.44,.62,N.noise(pos,2.4,8,.66));N.put(mixc(N,r,c,(.20,.058,.018,1)),p.inputs['Base Color']);N.put(N.m('SUBTRACT',1.,r),p.inputs['Metallic']);N.put(N.m('MULTIPLY_ADD',r,.55,.28),p.inputs['Roughness']);bump(N,p,N.m('MULTIPLY',r,N.noise(pos,30,5)),.5,.02);return M
def steel():
    M,N,p,c,pos=base('STEEL',.24,1.);N.put(N.m('MULTIPLY_ADD',N.noise(pos,6,6,.7),.28,.10),p.inputs['Roughness']);return M
def ocean():
    M,N,p,c,pos=base('OCEAN',.05);sp=N.new('SeparateColor');N.put(c,sp.inputs[0]);foam=N.ss(.35,.8,sp.outputs[0]);p.inputs['IOR'].default_value=1.33;p.inputs['Specular IOR Level'].default_value=.65
    h=N.m('ADD',N.noise(pos,1.3,8,.6),N.m('MULTIPLY',N.noise(pos,6.5,5,.6),.22));br=N.ss(.42,.56,N.m('ADD',N.m('MULTIPLY',foam,.62),N.m('MULTIPLY',N.noise(pos,5.5,8,.72),.42)));br=N.m('MULTIPLY',br,N.m('MULTIPLY_ADD',N.ss(.03,.16,voro(N,pos,4.5,'DISTANCE_TO_EDGE').outputs['Distance']),-.45,1.));N.put(mixc(N,br,c,(.85,.93,.96,1)),p.inputs['Base Color']);N.put(N.m('MULTIPLY_ADD',br,.6,.05),p.inputs['Roughness'])
    p.inputs['Subsurface Weight'].default_value=.12;p.inputs['Subsurface Radius'].default_value=(.05,.4,.5);bump(N,p,h,.6,.16);return M
def foam():
    M,N,p,c,pos=base('FOAM',.8);p.inputs['Subsurface Weight'].default_value=.5;p.inputs['Subsurface Radius'].default_value=(.1,.12,.14);bump(N,p,voro(N,pos,9).outputs['Distance'],.5,.05);return M
def lavarock():
    M,N,p,c,pos=base('LAVAROCK',.85);wv=N.new('VectorMath');wv.operation='ADD';nz=N.new('TexNoise');nz.inputs['Scale'].default_value=1.8;nz.inputs['Detail'].default_value=5;N.put(pos,nz.inputs['Vector']);N.put(pos,wv.inputs[0]);N.put(nz.outputs['Color'],wv.inputs[1])
    e=voro(N,wv.outputs[0],1.35,'DISTANCE_TO_EDGE').outputs['Distance'];g=N.m('POWER',N.ss(.07,.0,e),1.8);N.put((1,.20,.012,1),p.inputs['Emission Color']);N.put(N.m('MULTIPLY',g,3.2),p.inputs['Emission Strength']);bump(N,p,N.m('ADD',e,N.noise(pos,5,7)),.8,.12);return M
def star():
    M,N,p,c,pos=base('STAR');N.put(c,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=30;return M
def soil():
    M,N,p,c,pos=base('EARTHSOIL',.92);n=N.noise(pos,1.7,10,.66);v=voro(N,pos,4.2).outputs['Distance'];N.put(tint(N,c,n,.35,1.6),p.inputs['Base Color']);bump(N,p,N.m('ADD',n,N.m('MULTIPLY',v,.5)),.9,.16);return M
MAKE=dict(GLASS=glass,WET=wet,STONE=stone,ICE=ice,LEATHER=leather,SNOW=snow,SAND=sand,RUST=rust,OCEAN=ocean,FOAM=foam,LAVAROCK=lavarock,STAR=star,STEEL=steel,EARTHSOIL=soil,CLOUD=cloud,CLIFF=cliff)
make=lambda k:MAKE[k]()
def fog(M): # air between camera and thing: far things sink into the haze (costs nothing, no noise)
    N=Nodes.__new__(Nodes);N.T=M.node_tree;N.v={};o=[n for n in N.T.nodes if n.type=='OUTPUT_MATERIAL'][0];src=o.inputs[0].links[0].from_socket
    k=N.val('k');c=N.col('c');lp=N.new('LightPath');cd=N.new('CameraData');f=N.m('SUBTRACT',1.,N.m('EXPONENT',N.m('MULTIPLY',N.m('MULTIPLY',cd.outputs['View Distance'],k),-1.)));E=N.new('Emission');N.put(c,E.inputs[0]);x=N.new('MixShader')
    N.put(N.m('MULTIPLY',f,lp.outputs['Is Camera Ray']),x.inputs[0]);N.put(src,x.inputs[1]);N.put(E.outputs[0],x.inputs[2]);N.put(x.outputs[0],o.inputs[0]);FOG.append((N.v['k'],N.v['c']))
def fog_frame(C):
    for k,c in FOG:k.default_value=float(C[66]);c.default_value=(*[float(v) for v in C[67:70]],1)
def clouds(T,sky,tc,sp): # clouds painted on the sky dome, lit edge and dark belly
    N=Nodes.__new__(Nodes);N.T=T;N.v={};z=sp.outputs[2];am=N.val('am');t=N.val('t');lit=N.col('lit');dark=N.col('dark')
    q=N.m('ADD',N.m('MAXIMUM',z,0.),.16);x=N.m('ADD',N.m('DIVIDE',sp.outputs[0],q),t);y=N.m('DIVIDE',sp.outputs[1],q);v=N.comb(x,y,N.m('MULTIPLY',t,.6));n=N.noise(v,.62,10,.56);d=N.ss(N.m('MULTIPLY_ADD',am,-.42,.72),N.m('MULTIPLY_ADD',am,-.42,.90),n)
    v2=N.comb(N.m('ADD',x,.22),N.m('ADD',y,-.12),N.m('MULTIPLY',t,.6));n2=N.noise(v2,.62,10,.56);sh=N.ss(-.10,.14,N.m('SUBTRACT',n,n2));c=mixc(N,sh,dark,lit)
    a=N.m('MULTIPLY',N.m('MULTIPLY',d,N.ss(-.02,.10,z)),N.m('MINIMUM',N.m('MULTIPLY',am,6.),1.));N.v['out']=mixc(N,a,sky,c)
    # reflections of a real place for metal and glass, only seen by glossy rays
    bg=N.new('Background');im=N.new('TexEnvironment');N.put(tc,im.inputs[0]);N.put(im.outputs[0],bg.inputs[0]);es=N.val('es');N.put(es,bg.inputs[1]);N.v.update(bg=bg,im=im,T=T,on=False);return dict(N.v,N=N)
def sky_frame(S,C,T):
    S['am'].default_value=float(C[62]);S['t'].default_value=float(C[55])*.03*float(C[74]);l=[float(v) for v in C[63:66]];S['lit'].default_value=(*l,1);S['dark'].default_value=(*[v*.16 for v in l],1)
    e=int(C[71])
    if e and not S['on']:
        N=S['N'];o=[n for n in S['T'].nodes if n.type=='OUTPUT_WORLD'][0];src=o.inputs[0].links[0].from_socket;x=N.new('MixShader');lp=N.new('LightPath');N.put(lp.outputs['Is Glossy Ray'],x.inputs[0]);N.put(src,x.inputs[1]);N.put(S['bg'].outputs[0],x.inputs[2]);N.put(x.outputs[0],o.inputs[0]);S['on']=True;S['x']=x
    if S['on']:
        for l in list(S['T'].links):
            if l.to_node==S['x'] and l.to_socket==S['x'].inputs[0] and not e:S['T'].links.remove(l)
        if e:
            if not S['x'].inputs[0].is_linked:S['N'].put([n for n in S['T'].nodes if n.type=='LIGHT_PATH'][0].outputs['Is Glossy Ray'],S['x'].inputs[0])
            S['im'].image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hdri',ENVS[e-1]+'.exr'),check_existing=True);S['es'].default_value=float(C[72])
        else:S['x'].inputs[0].default_value=0
