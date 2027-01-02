#pragma once
// lib.hpp: the film library. An episode writes only scene(): what happens. Everything else is one short command.
//   DUMP=dir ./film W H first count step -> dir/NNNN.bin for Blender (render.py);  without DUMP -> quick preview, raw rgb
#include "../../show/studio.hpp"
#include "../../show/nib.hpp"
#include "../../show/place_kitchen.hpp"
#include "../../show/hero.hpp"
#include "../../show/film.hpp"
#include "../../show/place_street.hpp"
#include "../../show/lens.hpp"
#include <functional>
#include <string>
using namespace kitchen;
const int WATER=PANE,LAVA=PITCH,GLASS=30,WET=31,STONE=32,ICE=33,LEATHER=34,SNOW=35,SAND=36,RUST=37,OCEAN=38,FOAM=39,LAVAROCK=40,STAR=41,STEEL=42,SOIL=43,CLOUD=44,CLIFF=45;
struct Mood{V dir{0,.5f,-1};float rad=.5f,spin=-.5f;V zen{.006f,.013f,.045f},mid{.022f,.052f,.15f},hor{.085f,.18f,.38f};float stars=1,expo=.88f,key=8,front=150;V keyC{.72f,.86f,1};V keyD{0,0,0};float lamps[4]={0,0,0,0};
 float crack=0,brk=0,rings=0,moon=0,space=0,fstop=11,lava=0;V earthC{0,-1000,0};float earthR=1000,earth=0;V pole{0,.374f,.927f};float haze=.75f;V frontC{1,.88f,.76f};
 float clouds=0;V cloudC{.6f,.65f,.75f};float fog=0;V fogC{.1f,.15f,.25f};float rim=1,env=0,envK=1,wind=1,sunlit=0,rich=0;}G; // rich: 0 = old soft colours, else exposure shift with pure bright colours (day -.55)
#include "places.hpp"
enum{APARTMENT=1,LOBBY,SUNSET,CITYNIGHT,CITY};
struct Film{Stage&d;float t,L,p;int i,fi;Pose m,o;bool M_=true,O_=true;V ey{0,1.5f,5},tg{0,2,0},fo{0,2,0};float kf=.95f,roll=0,shake=0,quake=0;Out om,oo;function<void()> after;};
// ================= effects: volumes and lights (drawn by fx.py) =================

struct FxR{float a[20];};inline vector<FxR> FX;
void fx(int k,V p,V size,float dens,float age,float seed,V col,float a0=0,float a1=0,float a2=0){FX.push_back({{float(k),p.x,p.y,p.z,size.x,size.y,size.z,dens,age,seed,col.x,col.y,col.z,a0,a1,a2,0,0,0,0}});}
// p = the source on the ground, h = height, w = width, k = how thick. lean = wind
void smoke(V p,float h,float w,float t,float k=1,V c={.20f,.19f,.20f},float lean=.25f,float seed=1){fx(1,p+Y*.03f,{w,h*.5f,w},7*k,t,seed,c,1.7f/w,lean);}
void steam(V p,float h,float w,float t,float k=1,float lean=.12f,float seed=1){fx(2,p+Y*.03f,{w,h*.5f,w},2.2f*k,t,seed,{.95f,.97f,1},1.7f/w,lean);}
void dust(V p,V size,float t,float k=1,V c={.62f,.50f,.38f},float seed=1){fx(3,p,size,2.2f*k,t,seed,c,1.6f/max(size.x,size.z));}
void mist(V p,V size,float t,float k=1,V c={.7f,.8f,.95f},float seed=1){fx(8,p,size,.35f*k,t,seed,c,2.f/max(size.x,size.z));}
void lamp(V p,V c,float watt,float size=.2f){fx(7,p,{size,0,0},watt,0,0,c);}
void fire(V p,float h,float w,float t,float k=1,float seed=1){fx(4,p+Y*.02f,{w,h*.5f,w},5.5f*k/max(.3f,w),t,seed,{1,1,1},1.6f/w,0,1);float f=1+.18f*noise(V{t*11,seed*7,0});lamp(p+Y*(h*.35f)+Z*(w*.5f),{1,.42f,.12f},75*k*h*f,w*.4f);}
// age 0..1: a flash, a ball of fire, dark smoke
void explosion(V p,float r,float age,float k=1,float seed=1){if(age<=0||age>=1)return;float g=1-powf(1-age,3.2f),h=sat(1.45f-age*1.7f);V c=mix(V{.10f,.085f,.08f},V{.24f,.22f,.21f},age);
 fx(5,p+Y*(r*.5f*age),gray(r*(.25f+.75f*g)),(16/r)*k*sat((1-age)*3),age*2.2f,seed,c,2.1f/r,0,h);lamp(p+Z*r*.6f,{1,.50f,.18f},(2600*powf(sat(1-age*2.2f),2)+260*h)*r*r*.35f,r*.4f);}
void beam(V a,V b,float r,float t,float k=1,V c={.7f,.85f,1},float seed=1){fx(6,a,b,1.1f*k,t,seed,c,r);}
void flash(V p,V c,float watt){lamp(p,c,watt,1.2f);}
#include "shapes.hpp"
// ================= effects: solid things (real geometry) =================
V ballistic(V p,V v,float a,float floor=0,float g=9.8f){V q=p+v*a-Y*(.5f*g*a*a);if(q.y<floor&&v.y>0){float ta=(v.y+sqrtf(v.y*v.y+2*g*max(0.f,p.y-floor)))/g,b=a-ta,vy=(g*ta-v.y)*.35f;q=p+v*ta;q.y=floor;q+=V{v.x,0,v.z}*(.45f*min(b,.7f));q.y+=max(0.f,vy*b-.5f*g*b*b);}return q;}
V burst(int n,float up){V r=norm(V{bipolar(n*3+1),bipolar(n*3+2),bipolar(n*3+3)});r.y=abs(r.y)*up+.15f*up;return r;}
void sparks(Stage& d,V p,float age,int n=120,float speed=5,V c={330,170,50},int seed=1,float floor=0){for(int k=0;k<n;k++){int h=seed*1009+k;float life=.35f+.75f*rnd(h+7);if(age>life||age<=0)continue;V v=burst(h,1.1f)*(speed*(.35f+rnd(h+9)));V a=ballistic(p,v,age,floor),b=ballistic(p,v,max(0.f,age-.035f),floor);float f=1-age/life;if(len(a-b)<.004f)continue;d.bar(STAR,b,a,.002f+.004f*f,c*(.25f+.75f*f),5,.007f*f+.002f);}}
void embers(Stage& d,V p,V box,float t,int n=60,V c={330,140,30}){for(int k=0;k<n;k++){float a=frac(rnd(k+31)+t*(.18f+.2f*rnd(k+5)));V q=p+V{bipolar(k+1)*box.x+.25f*sinf(t*2+k),a*box.y,bipolar(k+77)*box.z};d.ell(STAR,q,gray((.006f+.010f*rnd(k+3))*sinf(a*pi)+.001f),c,{},6);}}
void debris(Stage& d,V p,float age,int n=40,float speed=5,int mat=STONE,V c=rgb(0x8a8078),float size=.12f,int seed=1,float floor=0,float up=1.4f){if(age<=0)return;for(int k=0;k<n;k++){int h=seed*2003+k;float z=size*(.35f+1.1f*sq(rnd(h+4)));V v=burst(h,up)*(speed*(.4f+.8f*rnd(h+6)));V q=ballistic(p,v,age,floor+z*.6f);float w=min(age,1.1f)*(5+9*rnd(h+8));V e=V{z,z*(.6f+.5f*rnd(h+1)),z*(.6f+.6f*rnd(h+2))};if(mat==SNOW)clump(d,q,z,h,ry(w)*rx(w*.7f+k),c);else rock(d,q,e,h,c*(.75f+.5f*rnd(h+3)),ry(w)*rx(w*.7f+k),mat);}}
void shards(Stage& d,V p,float age,int n=50,float speed=4,int mat=GLASS,V c=rgb(0xdff4f2),float size=.13f,int seed=1,float floor=0){if(age<=0)return;for(int k=0;k<n;k++){int h=seed*3001+k;V v=burst(h,.9f)*(speed*(.3f+rnd(h+6)));V q=ballistic(p,v,age,floor+.01f);float z=size*(.3f+rnd(h+4)),w=min(age,.9f)*(6+10*rnd(h+8));M B=q.y<floor+.03f?ry(k*1.7f)*rx(pi*.5f):ry(w)*rx(w*.8f+k);int b=d.verts.size();
 V P[4]={{-z,-z*.5f,0},{z*(.4f+.6f*rnd(h+1)),-z*.7f*rnd(h+2),0},{z*bipolar(h+3)*.6f,z*(.5f+rnd(h+5)*.8f),0},{-z*.7f,z*.4f,0}};for(int s0:{-1,1})for(auto&u:P)d.verts.push_back({q+B*(u+Z*(.008f*s0)),c,u,B.z*float(s0)});
 auto Q=[&](int i,int j,int l){d.faces.push_back({b+i,b+j,b+l,mat});};Q(4,5,6);Q(4,6,7);Q(1,0,2);Q(2,0,3);for(int e=0;e<4;e++){int f=(e+1)%4;Q(e,f,4+e);Q(f,4+f,4+e);}}}
void splash(Stage& d,V p,float age,float r=1,V c=rgb(0x5fa9c4),int seed=1){if(age<=0||age>1.6f)return;float h=r*max(0.f,3.1f*age-3.6f*age*age),R=r*(.35f+.9f*sqrtf(age)),f=sat((1.0f-age)*2);
 if(h>.02f)d.grid(OCEAN,96,14,[&](float u,float v){float a=u*tau,j=.62f+.38f*noise(V{cosf(a)*3.3f,sinf(a)*3.3f,seed*3.f})+.18f*sinf(a*13);V q{cosf(a),0,sinf(a)};V l=q*(R*(1+.38f*v*v))+Y*(h*v*j);return Vertex{p+l,mix(c,rgb(0xf4fdff),v*v),l};},true);
 for(int k=0;k<220;k++){int q=seed*4001+k;float a=rnd(q)*tau,g=.5f+rnd(q+1);V v=V{cosf(a)*r*(1.1f+rnd(q+2)),r*4.6f*g,sinf(a)*r*(1.1f+rnd(q+2))};V e=p+V{cosf(a),0,sinf(a)}*(R*.5f)+v*age-Y*(4.9f*age*age);if(e.y<p.y)continue;float z=r*(.012f+.035f*sq(rnd(q+3)))*(.4f+.6f*f);d.ell(OCEAN,e,V{z,z*1.25f,z},c,{},7);}}
void rain(Stage& d,float t,int n=500,float k=1,V box={6,6,7},float slant=.12f){for(int i=0;i<n*k;i++){float u=frac(rnd(i+9)-t*(1.7f+.5f*rnd(i+4)));V q{bipolar(i+1)*box.x,u*box.y,1.5f-rnd(i+800)*box.z};d.bar(OCEAN,q,q+V{slant*.3f,.30f,0},.0035f,rgb(0xcfe6f2),4);}}
void snowfall(Stage& d,float t,int n=500,V box={6,6,7}){for(int i=0;i<n;i++){float u=frac(rnd(i+9)-t*(.10f+.09f*rnd(i+4)));d.ell(SNOW,{bipolar(i+1)*box.x+.25f*sinf(t*1.3f+i),u*box.y,1.5f-rnd(i+800)*box.z},gray(.012f+.018f*rnd(i+6)),rgb(0xffffff),{},6);}}
// a -> b, the shape is new for every seed; k 0..1 brightness
void lightning(Stage& d,V a,V b,int seed,float k=1,float w=.05f,int depth=3,V c={300,330,400}){if(k<=0)return;int N=depth==3?46:18;vector<V> q(N+1);float l=len(b-a);M B=orient(b-a);for(int i=0;i<=N;i++){float u=float(i)/N,e=sinf(pi*min(1.f,u*1.02f));V r{0,0,0};float A=.085f,f=2.3f;for(int o=0;o<5;o++){r+=V{noise(V{u*f,seed*7.3f,o*3.f}),noise(V{u*f,seed*5.1f,o*3.f+40}),0}*A;A*=.55f;f*=2.2f;}q[i]=mix(a,b,u)+B*r*(l*min(1.f,e*2.5f));}
 for(int i=0;i<N;i++){float u=float(i)/N,r=w*(depth==3?1:1-u*.85f);d.bar(STAR,q[i],q[i+1],r,c*k,6,w*(depth==3?1:1-(u+1.f/N)*.85f));}
 if(depth>0)for(int j=0;j<(depth==3?7:2);j++){int i=2+int(rnd(seed*31+j)*(N-4));V dir=norm(norm(b-a)+B*V{bipolar(seed*37+j),bipolar(seed*41+j),0}*.9f);lightning(d,q[i],q[i]+dir*(l*(.12f+.20f*rnd(seed*43+j))),seed*17+j+1,k,w*.42f,depth==3?1:0,c);}
 if(depth==3)flash(mix(a,b,.85f)+Z*1.2f,{.62f,.76f,1},900*k*l*.25f);}
// ground cracks spreading from p; g 0..1 growth; mat LAVA = glowing, INK = dark
void cracks(Stage& d,V p,float r,float g,int n=7,int mat=LAVA,V c=rgb(0x761804),int seed=1,float w=.045f){if(g<=0)return;function<void(V,float,float,float,int,float)> arm=[&](V q,float a,float l,float w,int id,float u0){int N=14;for(int i=0;i<N;i++){float u=u0+(1-u0)*(float(i)/N);if(u>g)return;float ww=w*(1-.8f*float(i)/N)*sat((g-u)*5);a+=.62f*bipolar(id*97+i);V e=q+V{cosf(a),0,sinf(a)}*(l/N),s1=norm(V{e.z-q.z,0,q.x-e.x});int b=d.verts.size();float wn=w*(1-.8f*float(i+1)/N)*sat((g-u)*5);
  for(int h=0;h<2;h++){float y=.004f+.003f*h,z=h?1.f:1.75f;V col=h?c:rgb(0x120c0a);int mm=h?mat:MATTE;b=d.verts.size();d.verts.push_back({q+s1*(ww*z)+Y*y,col,{},Y});d.verts.push_back({q-s1*(ww*z)+Y*y,col,{},Y});d.verts.push_back({e+s1*(wn*z)+Y*y,col,{},Y});d.verts.push_back({e-s1*(wn*z)+Y*y,col,{},Y});d.faces.push_back({b,b+2,b+1,mm});d.faces.push_back({b+1,b+2,b+3,mm});}
  q=e;if(w>.02f&&(i==4||i==8))arm(q,a+(rnd(id+i)>.5f?.9f:-.9f),l*.5f,w*.55f,id*7+i,u);}};for(int k=0;k<n;k++)arm(p,k*tau/n+.5f*bipolar(seed*53+k),r*(.7f+.5f*rnd(seed*59+k)),w,seed*61+k,0);if(mat==LAVA)lamp(p+Y*.5f,{1,.35f,.08f},60*g*r,.5f);}
void ground(Stage& d,int mat=WET,V c=rgb(0x3a3d44),float w=30,float y=0){d.grid(mat,40,40,[&](float u,float v){V q{(u-.5f)*w,y,8-v*w};return Vertex{q,c,q,Y};});}
void kitchenRoom(Stage& d,float watt=1){size_t f0=d.faces.size();room(d);for(size_t i=f0;i<d.faces.size();i++)if(d.faces[i].m==PANE)d.faces[i].m=WOOD;d.box(SET,{0,4.1f+.5f*(kitchen::roof-3.9f),-4.10f},{8,.5f*(kitchen::roof-3.9f)+.2f,.061f},rgb(0x638379));for(float x:{-1.7f,1.7f}){V q{x,3.05f,-1.2f};d.bar(METAL,q+Y*.25f,{x,kitchen::roof,-1.2f},.012f,ink,6);d.solid(METAL,q,q+Y*.26f,.34f,rgb(0xc4502e),.08f,30);d.ell(STAR,q+Y*.03f,gray(.10f),rgb(0xffc070)*.35f,{},18);lamp(q-Y*.12f,{1,.72f,.42f},150*watt,.12f);}lamp({-2.0f,2.3f,-3.0f},{1,.80f,.52f},130*watt,.7f);}
void sheet(Stage& d,V c0,float w,float dp,float amp,float t,V c=rgb(0x15607f)){d.grid(OCEAN,120,120,[&](float u,float v){float x=(u-.5f)*w,z=(v-.5f)*dp;V q=c0+V{x,amp*(sinf(x*1.1f+z*.9f+t*2.2f)+.6f*sinf(x*2.1f-z*1.6f+t*3.1f))*.5f,z};return Vertex{q,c,q};});}
#include "props.hpp"
// ================= light: one word =================
void light(const char*n,float k=1){string s=n;G=Mood{};
 if(s=="night"){G.zen={.006f,.013f,.045f};G.mid={.022f,.052f,.15f};G.hor={.085f,.18f,.38f};G.stars=1;G.keyC={.72f,.86f,1};G.keyD=norm(V{-.5f,.8f,.35f});G.key=2.6f*k;G.front=95;G.env=CITYNIGHT;G.envK=.4f;G.fog=.010f;G.fogC={.05f,.10f,.22f};for(auto&l:G.lamps)l=1.3f;}
 else if(s=="sunset"){G.zen={.05f,.08f,.25f};G.mid={.34f,.20f,.30f};G.hor={1.15f,.46f,.16f};G.stars=.1f;G.keyC={1,.60f,.32f};G.keyD=norm(V{-.85f,.30f,-.25f});G.key=5.5f*k;G.front=110;G.clouds=.55f;G.cloudC={1.3f,.46f,.26f};G.fog=.006f;G.fogC={.55f,.26f,.18f};G.env=SUNSET;G.envK=.8f;}
 else if(s=="storm"){G.zen={.012f,.017f,.030f};G.mid={.030f,.042f,.065f};G.hor={.075f,.10f,.13f};G.stars=0;G.keyC={.68f,.80f,1};G.keyD=norm(V{.4f,.9f,.25f});G.key=2.6f*k;G.front=130;G.frontC={.85f,.92f,1};G.clouds=1;G.cloudC={.17f,.21f,.28f};G.wind=3;G.fog=.030f;G.fogC={.045f,.062f,.085f};G.env=CITY;G.envK=.22f;}
 else if(s=="fire"){G.zen={.012f,.008f,.012f};G.mid={.06f,.022f,.014f};G.hor={.42f,.11f,.025f};G.stars=0;G.keyC={1,.42f,.14f};G.keyD=norm(V{.75f,.35f,-.5f});G.key=5*k;G.front=110;G.frontC={1,.62f,.36f};G.clouds=.9f;G.cloudC={.50f,.13f,.04f};G.fog=.035f;G.fogC={.22f,.060f,.018f};}
 else if(s=="space"){G.space=1;G.expo=.55f;G.fog=0;G.clouds=0;}
 else if(s=="day"){G.zen={.10f,.26f,.75f};G.mid={.24f,.46f,.95f};G.hor={.72f,.86f,1.05f};G.stars=0;G.keyC={1,.93f,.80f};G.keyD=norm(V{-.55f,.75f,.45f});G.key=5.5f*k;G.front=60;G.clouds=.45f;G.cloudC={1.25f,1.25f,1.25f};G.fog=.006f;G.fogC={.62f,.78f,1};G.env=CITY;G.envK=.8f;G.expo=.35f;
#ifndef OLD_BODY
  G.rich=-.55f;
#endif
 }
 else if(s=="room"){G.zen={.05f,.045f,.05f};G.mid={.09f,.075f,.07f};G.hor={.13f,.10f,.085f};G.stars=0;G.keyC={1,.86f,.66f};G.keyD=norm(V{-.55f,.62f,.55f});G.key=3.4f*k;G.front=210;G.env=APARTMENT;G.envK=.7f;G.expo=.85f;}
 else if(s=="deep"){G.zen={.004f,.02f,.03f};G.mid={.004f,.018f,.028f};G.hor={.004f,.014f,.022f};G.stars=0;G.keyC={.35f,.8f,1};G.keyD=norm(V{.1f,1,.1f});G.key=2.4f*k;G.front=80;G.frontC={.6f,.9f,1};G.fog=.10f;G.fogC={.006f,.05f,.075f};}
 else fprintf(stderr,"light(\"%s\")?\n",n);}
// ================= camera: one word, p = 0..1 =================
float ease(float p){return s(0,1,p);}
void camPush(Film& f,V target,V from,V to,float zoom=.95f){f.tg=f.fo=target;f.ey=mix(from,to,ease(f.p));f.kf=zoom;}
void camOrbit(Film& f,V target,float r,float h,float a0,float a1,float zoom=.95f){float a=mix(a0,a1,ease(f.p));f.tg=f.fo=target;f.ey=target+V{sinf(a)*r,h,cosf(a)*r};f.kf=zoom;}
void camPull(Film& f,V target,V dir,float d0,float d1,float zoom=.95f){f.tg=f.fo=target;f.ey=target+norm(dir)*(d0*powf(d1/d0,powf(f.p,.6f)));f.kf=zoom;} // fast start, soft stop
void camFly(Film& f,vector<V> q,vector<V> look,float zoom=.95f){auto at=[&](vector<V>&a,float p){float x=sat(p)*(a.size()-1);int i=min(int(x),int(a.size())-2);float u=x-i;V A=a[max(0,i-1)],B=a[i],C=a[i+1],D=a[min(int(a.size())-1,i+2)];return (B*2+(C-A)*u+(A*2-B*5+C*4-D)*(u*u)+(B*3-A-C*3+D)*(u*u*u))*.5f;};f.ey=at(q,f.p);f.tg=f.fo=at(look,f.p);f.kf=zoom;} // smooth path, may go through things
void camClose(Film& f,bool omar=false,float side=.05f,float dist=2.6f){auto old=f.after;f.after=[&f,omar,side,dist,old]{if(old)old();V h=(omar?f.oo:f.om).face;f.tg=h+V{.10f,-.10f,0};f.ey=h+V{side,-.35f,dist};f.fo=h;f.kf=.86f;};}
void camSelfie(Film& f){auto old=f.after;f.after=[&f,old]{if(old)old();V h=f.om.face;f.tg=h+V{.36f,.42f,0};f.ey=h+V{-.12f+.05f*wob(f.t,.7f,0),-.42f+.05f*wob(f.t,.6f,2),2.55f};f.fo=h;f.kf=.98f;f.roll+=-.10f;};}
// crash zoom: small step back, then 6 frames forward, hard stop with a short shake (use at most 3 in a film)
void camPunch(Film& f,V target,V from,V to,float at,float zoom=.95f){float a=f.L-at,k=a<-.25f?0:a<0?-.05f*s(-.25f,-.03f,a):a<.2f?powf(a/.2f,2.4f):1;f.tg=f.fo=target;f.ey=mix(from,to,k);f.kf=zoom;if(a>.2f)f.shake+=1.6f*expf(-(a-.2f)*12);}
void camPov(Film& f,V eye,V target,float zoom=.86f){f.M_=f.O_=false;f.ey=eye;f.tg=f.fo=target;f.kf=zoom;f.shake=max(f.shake,.6f);f.roll+=.02f*wob(f.t,.8f,1);}
void camShake(Film& f,float k){f.shake+=k;f.quake=max(f.quake,k);}
float hit(float age,float hard=9){return age<0?0:expf(-age*hard)*cosf(age*38);} // one blow: add to the camera height or pose
// ================= heroes: faces and moves. The look of the heroes is never changed here =================
void feel(Pose& a,const char*n,float k=1){string s=n;auto q=[&](float br,float wo,float sm,float ey,float mo){a.brow=mix(a.brow,br,k);a.worry=mix(a.worry,wo,k);a.smile=mix(a.smile,sm,k);a.eyes=mix(a.eyes,ey,k);a.mouth=max(a.mouth,mo*k);};
 if(s=="happy")q(.6f,0,1,.95f,.15f);else if(s=="proud")q(.7f,0,.7f,.75f,0);else if(s=="calm")q(.3f,0,.35f,.85f,0);else if(s=="fear")q(1.2f,1,0,1.15f,.35f);else if(s=="shock")q(1.4f,.6f,0,1.2f,.75f);else if(s=="sad")q(.2f,1,-.3f,.7f,0);else if(s=="angry")q(-.7f,-.6f,-.1f,.8f,.1f);else if(s=="think")q(.9f,.3f,.1f,.7f,0);else fprintf(stderr,"feel(\"%s\")?\n",n);}
void walk(Pose& a,float t,float k=1){runLegs(a,t*9,.55f*k);a.hand[0]={-.52f,-.05f,.25f*sinf(t*9)*k};a.hand[1]={.52f,-.05f,-.25f*sinf(t*9)*k};}
void run(Pose& a,float t,float k=1){runLegs(a,t*17,k);a.pitch+=.14f*k;for(int j=0;j<2;j++){float q=(j?-1:1)*sinf(t*17);a.hand[j]={j?.44f:-.44f,.36f+.12f*q,.22f+.36f*q};}}
void panic(Pose& a,float t){for(int k=0;k<2;k++)a.hand[k]={(k?1:-1)*.80f,.95f+.28f*sinf(t*13+k*2),.2f};a.roll+=.07f*wob(t,2.6f,2);}
void hold(Pose& a){a.hand[0]={-.46f,1.10f,.14f};a.hand[1]={.46f,1.10f,.14f};} // hands on the head
void point(Pose& a,int hand,V dir){V q=norm(dir)*.9f;a.hand[hand]=V{hand?.3f:-.3f,.66f,0}+q;}
void shrug(Pose& a,float k){a.hand[0]=mix(a.hand[0],V{-.78f,.42f,.38f},k);a.hand[1]=mix(a.hand[1],V{.78f,.42f,.38f},k);a.hr+=.10f*k;}
void tumble(Pose& a,V from,V vel,float age,float spin=5){a.hip=from+vel*age-Y*(4.9f*age*age);a.pitch+=spin*age;a.roll+=.6f*spin*age*.5f;for(int k=0;k<2;k++){a.hand[k]={(k?1:-1)*.85f,.8f+.2f*sinf(age*20+k),.1f};a.foot[k]={(k?.36f:-.36f),-.72f+.1f*sinf(age*18+k),.25f*(k?1:-1)};}} // thrown
void lie(Pose& a,V at){a.hip=at+Y*.28f;a.pitch=-pi*.5f+.12f;for(int k=0;k<2;k++){a.hand[k]={(k?1:-1)*.78f,.55f,-.05f};a.foot[k]={(k?1:-1)*.28f,-.85f,0};}}
void jump(Pose& a,float u,float h=.6f){float q=4*u*(1-u);a.hip.y+=h*q;a.squash+=.05f*q;for(int k=0;k<2;k++)a.foot[k].y+=.18f*q;}
void crew(Stage& d,V at,int look,float yaw,const char*mood,V see){Pose a;a.hip=at+Y*.99f;a.yaw=yaw;a.look=see;feel(a,mood);actor(d,TOWN[look%3],a);}
#include "alps.hpp"
#include "ocean.hpp"
#include "beach.hpp"
// ================= every frame =================
void scene(Film& f); // the episode writes this
void Stage::run(int fi){
 float t=(fi+.5f)/FPS;frame=fi;verts.clear();faces.clear();FX.clear();prints[0]=prints[1]={9,9,9};int i=lineAt(t+.04f);if(i<NL-1&&t+.04f>=START[i+1])i++;
 float end=i+1<NL?START[i+1]-.04f:NF/float(FPS),beg=i?START[i]-.04f:0,L=t-beg;G=Mood{};eyeK=.80f;
#ifdef OLD_BODY
 slim=0;
#else
 slim=1; // from ep055: thin limbs, clear poses
#endif
 Film f{*this,t,L,sat(L/(end-beg)),i,fi};f.m.look=f.o.look={0,2,7};f.o.smile=.35f;f.o.eyes=.85f;f.o.hand[1]={.30f,.42f,.48f};f.m.brow=.6f;street::light(*this,V{0,1.5f,-1.5f},13);
 scene(f);talk(f.m,0,t,fi);talk(f.o,1,t,fi);f.m.eyes*=blink(t,.9f);f.o.eyes*=blink(t,1.7f);
 if(f.quake>0){V q=V{noise(V{t*17,0,1}),noise(V{t*19,4,2}),0}*.05f*f.quake;f.m.hip+=q;f.o.hip+=q*-.6f;}
 if(f.M_)f.om=actor(*this,MUSTAFA,f.m);if(f.O_)f.oo=actor(*this,OMAR,f.o);if(f.after)f.after();
 Shot c;c.eye=f.ey;c.target=f.tg;c.width=len(f.ey-f.tg)*f.kf;c.roll=f.roll;c.shake=f.shake;look(*this,c,f.fo,t);if(faces.empty())box(MATTE,{0,-3000,4000},{1,1,1},ink);
 const char*D=getenv("DUMP");
 if(D){char nm[300];snprintf(nm,300,"%s/%04d.bin",D,fi);FILE*h=fopen(nm,"wb");int n=-int(verts.size()),k=faces.size();fwrite(&n,4,1,h);fwrite(&k,4,1,h);
  for(auto&v:verts){float a[9]={v.p.x,v.p.y,v.p.z,v.col.x,v.col.y,v.col.z,v.uv.x,v.uv.y,v.uv.z};fwrite(a,4,9,h);}for(auto&q:faces){int a[4]={q.a,q.b,q.c,q.m};fwrite(a,4,4,h);}
  V e=cam.eye;vector<float> x{e.x,e.y,e.z,cam.axes.x.x,cam.axes.x.y,cam.axes.x.z,cam.axes.y.x,cam.axes.y.y,cam.axes.y.z,cam.axes.z.x,cam.axes.z.y,cam.axes.z.z,cam.focal/rw,G.dir.x,G.dir.y,G.dir.z,G.rad,G.spin,len(f.fo-e)};
  auto v3=[&](V a){x.push_back(a.x);x.push_back(a.y);x.push_back(a.z);};v3(G.zen);v3(G.mid);v3(G.hor);for(float a:{G.stars,G.expo,G.key})x.push_back(a);v3(G.keyC);v3(G.keyD);x.push_back(G.front);v3(G.frontC);for(float a:G.lamps)x.push_back(a);
  for(float a:{G.crack,G.brk,G.rings,G.moon,G.space,G.fstop,G.lava,G.earth,G.earthR,G.haze,t})x.push_back(a);v3(G.earthC);v3(G.pole);
  x.push_back(G.clouds);v3(G.cloudC);x.push_back(G.fog);v3(G.fogC);x.push_back(G.rim);x.push_back(G.env);x.push_back(G.envK);x.push_back(G.sunlit);x.push_back(G.wind);x.resize(79);x.push_back(G.rich);fwrite(x.data(),4,80,h);int q=FX.size();fwrite(&q,4,1,h);fwrite(FX.data(),80,q,h);fclose(h);return;}
 // quick look: volumes are shown as plain balls
 for(auto&r:FX){auto a=r.a;int k=a[0];if(k==7||k==9||k==6||a[7]<=0)continue;V z{a[4],a[5],a[6]};V p{a[1],a[2],a[3]};if(k==1||k==2||k==4)p.y+=a[5];ell(k==4?BRIGHT:MATTE,p,z*.62f,k==4||(k==5&&a[15]>.3f)?rgb(0xff9a30):V{255*sqrtf(a[10]),255*sqrtf(a[11]),255*sqrtf(a[12])},{},14,.3f);}
 sun(norm((len2(G.keyD)>0?G.keyD:G.dir)+V{.25f,.35f,0}),{0,1.5f,-1.f},15);auto sr=[](V c){return V{255*powf(min(1.f,c.x),.45f),255*powf(min(1.f,c.y),.45f),255*powf(min(1.f,c.z),.45f)};};zenith=sr(G.zen);horizon=sr(G.hor);fogC=horizon;fogK=.4f;key={.95f,1.05f,1.25f};sky=rgb(0x7f9fd0);ground=rgb(0x4b5670);ambient=.5f;fill=.3f;softness=.1f;
 if(G.moon>0)ell(BRIGHT,cam.eye+G.dir*140,gray(140*sinf(G.rad)),rgb(0xc8c8c4),{},50);if(G.earth>0)ell(BRIGHT,cam.eye+G.earthC*.2f,gray(G.earthR*.2f),rgb(0x3f78c0),{},60);
 raster<true>();raster<false>();resolve();finish();keep=1.1f;bloom=.05f;vignette=.2f;grain=0;exposure=1.05f;print();
}
int main(int c,char**v){if(c<2){printf("%d\n",NF);return 0;}Stage d('b',atoi(v[1]),atoi(v[2]));int st=c>5?atoi(v[5]):1;for(int i=0;i<atoi(v[4]);i++)d.run(min(NF-1,atoi(v[3])+i*st));return 0;}
