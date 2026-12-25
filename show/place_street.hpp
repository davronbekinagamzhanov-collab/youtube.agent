#pragma once
// Little town street, noon. x left-right, z goes away from us to the bell tower.
namespace street{
 using namespace kitchen;
 const V POLE[4]={{-1.55f,0,-1.1f},{1.75f,0,-.25f},{-1.75f,0,-5.f},{1.7f,0,-5.6f}};
 const V WALLS[6]={rgb(0xf0c48a),rgb(0xe58f74),rgb(0x8fc1b5),rgb(0xf3e2b8),rgb(0xd9a5b0),rgb(0x9db7d9)};
 void window(Stage& d,V p,V n,float w,float h,V frame,bool lit){ // n = outward x or z axis
  M B=abs(n.x)>.5f?ry(n.x*pi*.5f):M{};
  d.box(GLAZE,p+B.z*.02f,{w,h,.03f},lit?rgb(0xffe29a):rgb(0x5f8296),B);
  for(int i:{-1,1}){d.box(WOOD,p+B*V{i*w,0,.05f},{.05f,h+.05f,.05f},frame,B);d.box(WOOD,p+B*V{0,i*h,.05f},{w+.08f,.05f,.06f},frame,B);d.box(WOOD,p+B*V{i*(w+.24f),0,.04f},{.17f,h,.03f},frame*.72f,B);}
  d.box(WOOD,p+B.z*.05f,{.025f,h,.03f},frame,B);d.box(WOOD,p+B.z*.05f,{w,.025f,.03f},frame,B);
  d.box(WOOD,p+B*V{0,-h-.13f,.17f},{w,.09f,.13f},rgb(0x8d5533),B);
  for(int i=0;i<6;i++){V q=p+B*V{w*(i-2.5f)*.34f,-h+.02f,.18f};d.ell(LEAF,q,gray(.085f),rgb(0x4d8f46),{},10);d.ell(CLOTH,q+V{0,.075f,0}+B.z*.05f,gray(.05f),i%2?rgb(0xff5d5d):rgb(0xffd24d),{},8);}
 }
 void house(Stage& d,V c,V half,V wall,V roofC,int side,int k){ // side +-1: which way the facade looks
  d.box(CLOTH,c+Y*half.y,half,wall);
  float ry0=2*half.y;V e{half.x+.18f,0,half.z+.12f};
  for(int s0:{-1,1})d.grid(PLEAT*0+WOOD,6,14,[&](float u,float v){V q{c.x+s0*e.x*(1-v),ry0-.06f+1.0f*v,c.z+(2*u-1)*e.z};q.y+=.02f*sinf(v*46);return Vertex{q,roofC*(1+.06f*sinf(v*46)),q};});
  for(int s0:{-1,1})d.grid(CLOTH,2,1,[&](float u,float v){return Vertex{V{c.x+(2*u-1)*half.x*(1-v),ry0+.95f*v,c.z+s0*half.z},wall,{}};});
  d.box(MATTE,c+V{half.x*.4f,ry0+.9f,0},{.17f,.4f,.17f},rgb(0xa85f48));
  float fx=c.x+side*half.x;V n{float(side),0,0};
  for(int r=0;r<2;r++)for(int j:{-1,1})if(!(r==0&&j==(k%2?1:-1)))window(d,{fx,1.25f+1.75f*r,c.z+j*half.z*.5f},n,.32f,.42f,k%2?rgb(0xfff4de):rgb(0x3f6b73),(k+r+j)%3==0);
  V dp{fx,.85f,c.z+(k%2?1:-1)*half.z*.5f};d.box(WOOD,dp,{.05f,.85f,.42f},rgb(0x7a4630));d.ell(METAL,dp+V{side*.07f,0,.3f},gray(.05f),custard,{},10);
  // striped awning over the door
  d.grid(CLOTH,20,6,[&](float u,float v){V q{fx+side*(.05f+.75f*v),2.05f-.30f*v,dp.z+(2*u-1)*.75f};return Vertex{q,int(u*7.99f)%2?rgb(0xfff4de):(k%2?rgb(0xe2483a):rgb(0x2b8f86)),q};});
 }
 void pole(Stage& d,V p){
  d.solid(METAL,p,p+Y*.35f,.13f,rgb(0x2f4247),.08f,18);d.bar(METAL,p+Y*.3f,p+Y*3.2f,.05f,rgb(0x2f4247),12);
  d.solid(BRIGHT,p+Y*3.2f,p+Y*3.55f,.13f,rgb(0xfff0c0),.18f,16);d.solid(METAL,p+Y*3.55f,p+Y*3.72f,.25f,rgb(0x2f4247),.04f,18);
 }
 void tree(Stage& d,V p,float r,float t){d.bar(WOOD,p,p+Y*(1.5f*r),.12f*r,wood,10,.08f*r);for(int i=0;i<6;i++){float a=i*2.4f;d.ell(LEAF,p+V{.45f*r*cosf(a),(1.75f+.32f*(i%3))*r+.02f*wob(t,.3f,i),.45f*r*sinf(a)},gray(.52f*r),mix(rgb(0x5c9d4c),rgb(0x86b957),rnd(i+3)),{},16,.12f);}}
 void clockTower(Stage& d,V p,float t,float swing){
  d.box(CLOTH,p+Y*3.2f,{1.15f,3.2f,1.15f},rgb(0xf3ddb2));for(float y:{2.2f,4.5f,6.4f})d.box(WOOD,p+Y*y,{1.28f,.10f,1.28f},rgb(0xc77f57));
  V c=p+V{0,5.45f,1.17f};d.solid(GLAZE,c,c+Z*.08f,.78f,rgb(0xfffaf0),.78f,40);d.ring(METAL,c+Z*.08f,{},.8f,.07f,rgb(0x2f4247),40,8);
  for(int i=0;i<12;i++){float a=i*pi/6;d.box(INK,c+V{.64f*sinf(a),.64f*cosf(a),.1f},{.025f,.06f,.01f},ink,rz(-a));}
  d.bar(INK,c+Z*.12f,c+V{0,.55f,.12f},.035f,ink,8);d.bar(INK,c+Z*.13f,c+V{.02f,.38f,.13f},.05f,rgb(0xe03a2c),8);
  for(int i:{-1,1})for(int j:{-1,1})d.box(WOOD,p+V{i*.95f,7.2f,j*.95f},{.13f,.8f,.13f},rgb(0xf3ddb2));
  M B=rz(.55f*swing);V bp=p+Y*7.85f;d.solid(GOLD,bp-B.y*.95f,bp-B.y*.25f,.55f,rgb(0xffc447),.26f,30);d.ell(GOLD,bp-B.y*.28f,{.27f,.2f,.27f},rgb(0xffc447),B,18);d.ell(METAL,bp-B.y*1.0f+B.x*.1f*swing,gray(.12f),ink,{},10);
  for(int s0=0;s0<4;s0++){float a=s0*pi*.5f+pi*.25f;d.grid(WOOD,3,3,[&](float u,float v){V q=mix(V{1.75f*cosf(a),0,1.75f*sinf(a)},V{1.75f*cosf(a+pi*.5f),0,1.75f*sinf(a+pi*.5f)},u)*(1-v);return Vertex{p+Y*(8.0f+1.7f*v)+q,rgb(0xc9503c),q};});}
 }
 void hills(Stage& d){for(int i=0;i<7;i++)d.ell(LEAF,{(i-3)*8.f,-2.f,-27.f-3*(i%2)},{7.f,5.f+1.5f*(i%3),4.f},i%2?rgb(0x86b957):rgb(0x6fa85a),{},22);}
 void town(Stage& d,float t,float swing=0,bool wide=false){
  d.grid(DECOR,30,60,[&](float u,float v){V q{(u-.5f)*60,-.02f,8-50*v};return Vertex{q,rgb(0x8fbd62),q};});
  for(int j=-22;j<7;j++)for(int i=-4;i<5;i++){float r=rnd(i*31+j*97+500);d.box(DECOR,{i*.52f+.26f*(j%2),-.03f,j*.52f},{.245f,.05f,.245f},mix(rgb(0xd9bf98),rgb(0xc7a37d),r));}
  for(int s0:{-1,1}){for(int k=0;k<4;k++){int q=k+(s0>0?3:0);house(d,{s0*(4.05f+.15f*(k%2)),0,-1.9f-3.7f*k},{1.55f,1.75f+.25f*(q%3),1.6f},WALLS[q%6],q%2?rgb(0xb9503c):rgb(0x8c4a3a),-s0,q);}
   d.box(DECOR,{s0*2.42f,.03f,-6.5f},{.12f,.07f,10.f},rgb(0xf3e2c0));}
  for(auto p:POLE)pole(d,p);
  tree(d,{-2.15f,0,-8.6f},1.f,t);tree(d,{2.2f,0,-9.2f},1.1f,t);
  clockTower(d,{0,0,-16.5f},t,swing);hills(d);
  if(wide)for(int i=0;i<26;i++){float x=(rnd(i)-.5f)*44,z=6-rnd(i+50)*30;if(abs(x)<7.2f)x+=copysignf(7.f,x);if(i%3)house(d,{x,0,z},{1.5f,1.3f+.4f*rnd(i+9),1.5f},WALLS[i%6],i%2?rgb(0xb9503c):rgb(0x8c4a3a),1,i);else tree(d,{x,0,z},1.3f,t);}
 }
 void cloud(Stage& d,V p,float r){for(int i=0;i<6;i++)d.ell(MATTE,p+V{(i-2.5f)*.55f*r,.18f*r*sinf(i*1.9f),.2f*r*cosf(i*2.3f)},V{.62f,.46f,.5f}*(r*(.75f+.4f*rnd(i+4))),rgb(0xffffff),{},16);}
 void rope(Stage& d,V waist,V pole,float slack,float t){
  V c=(waist+pole)*.5f-Y*slack;d.tube(CLOTH,22,8,[&](float u){return bez(waist,c+V{.05f*wob(t,.4f,1),0,0},pole,u);},rgb(0xd8b06a),.032f);
  d.ring(CLOTH,pole,rx(pi*.5f),.075f,.04f,rgb(0xd8b06a),20,8);}
 void light(Stage& d,V at,float span){
  sunbeam=0;fogC=rgb(0xb9dcef);fogK=.62f;fogA=5.f;fogB=26.f;flameI=0;cool=0;
  d.zenith=rgb(0x3f9fe0);d.horizon=rgb(0xc9ecf7);
  d.sun({-.62f,1.1f,.62f},at,span);d.key={1.32f,1.14f,.88f};d.edge={.9f,.8f,.6f};d.sky=rgb(0xa9d3f2);d.ground=rgb(0xd9b98a);d.ambient=.46f;d.fill=.20f;d.softness=.05f;}
 void indoor(Stage& d){d.zenith=rgb(0x4c716e);d.horizon=rgb(0xe7ca79);sunbeam=1;fogC=rgb(0xc77f57);fogK=.246f;fogA=1.03f;fogB=6.31f;}
}
