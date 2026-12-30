// ep049, lines 1-2: the Moon at 400 km rises over the town. One scene, two outputs:
//  ./shot W H first count           -> raw rgb frames from our own engine
//  DUMP=dir ./shot W H first count  -> dir/NNNN.bin geometry for Blender (moon.py)
#include "../../show/studio.hpp"
#include "../../show/nib.hpp"
#include "../../show/place_kitchen.hpp"
#include "../../show/hero.hpp"
#include "../../show/film.hpp"
#include "../../show/place_street.hpp"
#include "../../show/lens.hpp"
#include <cstring>
using namespace kitchen;
const float CUT=START[1]-.04f, END=START[1]+DUR[1]+.35f; const int NSHOT=int(END*FPS);
struct MoonAt{V dir;float rad;float spin;};
// seen from the ground the Moon really is ~36 deg wide on the horizon and ~108 deg overhead; it grows while it climbs
MoonAt moonAt(float t){float k=sat(t/END);bool b=t>=CUT;float el=b?mix(.50f,.60f,(t-CUT)/(END-CUT)):mix(.30f,.50f,s(0,1,t/CUT)*.6f+.4f*t/CUT);
 float az=mix(.05f,-.03f,k);if(b)az=.10f;float r=b?mix(.56f,.64f,(t-CUT)/(END-CUT)):mix(.38f,.50f,t/CUT);return{norm(V{sinf(az)*cosf(el),sinf(el),-cosf(az)*cosf(el)}),r,-.5f+.10f*t};}
vector<float> TEX;const int TW=4096,TH=2048;
float tex(float u,float v,int ch){u=frac(u)*TW-.5f;v=clamp(v,0.f,1.f)*(TH-1);int a=floorf(u),b=min(TH-2,(int)v);float x=u-floorf(u),y=v-b;auto g=[&](int i,int j){return TEX[(ch*TH+j)*TW+((i+TW)%TW)];};return mix(mix(g(a,b),g(a+1,b),x),mix(g(a,b+1),g(a+1,b+1),x),y);}
void phone(Stage& d,V p,M B){d.box(GLAZE,p,{.085f,.165f,.012f},rgb(0x20222b),B);d.box(BRIGHT,p-B.z*.0135f,{.074f,.150f,.002f},rgb(0xbfd8ff),B);d.ell(GLAZE,p+B*V{-.045f,.12f,.013f},gray(.018f),ink,B,10);}
void Stage::run(int fi){
 float t=(fi+.5f)/FPS;frame=fi;verts.clear();faces.clear();prints[0]=prints[1]={9,9,9};bool B=t>=CUT;MoonAt mo=moonAt(t);V md=mo.dir*50;
 street::light(*this,V{0,1.5f,-1.5f},13);sun(norm(V{mo.dir.x+.25f,mo.dir.y+.35f,mo.dir.z}),{0,1.5f,-1.f},15);
 zenith=rgb(0x0b1838);horizon=rgb(0x35557f);fogC=rgb(0x3a5a86);fogK=.55f;key={.95f,1.05f,1.25f};edge={.8f,.95f,1.25f};sky=rgb(0x5f7fb0);ground=rgb(0x3b4660);ambient=.40f;fill=B?.34f:.20f;softness=.10f;
 Pose m,o;Shot c;V fo;float L=t-CUT,p=sat(L/(END-CUT)),q=sat(t/CUT);
 if(!B){ // both stand in the street, backs to us, the Moon climbs behind the clock tower
  m.hip={-.80f,.99f,.55f};m.yaw=pi-.05f;m.look=md;m.hp=-.34f*s(0,.5f,q);m.smile=.4f;m.brow=1;m.eyes=1.05f;
  float u=s(.42f,.72f,q);m.hand[0]=mix(V{-.5f,-.08f,.2f},V{-.70f,1.36f,.38f},u);m.hand[1]=mix(V{.5f,-.08f,.2f},V{.72f,.55f,.3f},s(.08f,.28f,q)*(1-u));
  o.hip={.74f,.99f,.35f};o.yaw=pi-.55f;o.hy=-.75f*(1-s(.55f,.9f,q));o.look=q<.55f?V{-.6f,2.1f,4.f}:md;o.hp=-.22f*s(.55f,.9f,q);o.smile=.4f;o.brow=.4f;o.hand[1]={.30f,.42f,.48f};
  // Omar presents the Moon with an open hand
  o.world[0]=false;o.hand[0]=mix(V{-.5f,-.05f,.2f},V{-.80f,1.22f,.40f},s(.12f,.35f,q)*(1-s(.8f,1.f,q)));
 }else{ // Mustafa's selfie: his arm holds the camera
  m.hip={-.46f,.99f,.75f};m.yaw=.12f;m.look={.25f,2.2f,6};m.smile=.95f;m.brow=1;m.eyes=1.05f;m.hr=.10f;m.hand[0]={-.62f,.62f+.03f*wob(t,2,0),1.0f};m.hand[1]=mix(V{.5f,.1f,.3f},V{.74f,1.26f,.0f},s(.05f,.3f,p));
  if(p>.12f&&p<.42f){m.look=md;m.hy=.5f*pulse(.12f,.2f,.34f,.42f,p);m.hp=-.25f*pulse(.12f,.2f,.34f,.42f,p);if(m.hy<.2f)m.look={.25f,2.2f,6};}
  o.hip={1.16f,.99f,-.60f};o.yaw=-.12f;o.look={.1f,2.1f,6};o.smile=.35f;o.brow=.3f+.5f*s(.5f,.7f,p);o.eyes=.8f;o.hand[1]={.28f,.42f,.46f};
 }
 size_t f0=faces.size();street::town(*this,t,.5f*sinf(t*5),false);
 for(int j=7;j<15;j++)for(int i=-7;i<8;i++){float r=rnd(i*31+j*97+500);box(DECOR,{i*.52f+.26f*(j%2),-.03f,j*.52f},{.245f,.05f,.245f},mix(rgb(0xd9bf98),rgb(0xc7a37d),r));}
 // night: roughly half of the windows are lit, the rest are dark
 for(size_t i=f0;i<faces.size();i++){auto&f=faces[i];if(f.m!=GLAZE)continue;Vertex&a=verts[f.a];V cl=a.col;bool lit=len(cl-rgb(0xffe29a))<2||len(cl-V{300,214,120})<2,dark=len(cl-rgb(0x5f8296))<2;if(!lit&&!dark)continue;
  int cell=int(floorf(a.p.z*.55f+40))*7+int(a.p.y*.55f)+(a.p.x>0?31:0);if(lit||rnd(cell+11)>.62f){for(int k:{f.a,f.b,f.c})verts[k].col=V{300,214,120};f.m=BRIGHT;}else for(int k:{f.a,f.b,f.c})verts[k].col=rgb(0x33475f);}
 struct F{V p;float y;int k;};for(F f:{F{{-1.0f,.99f,-4.6f},pi+.3f,0},F{{1.05f,.99f,-6.6f},pi-.2f,1}}){Pose a;a.hip=f.p;a.yaw=f.y;a.look=md;a.hp=-.3f;a.brow=.8f;if(f.k){a.hand[1]={.45f,1.05f+.05f*wob(t,2,f.k),.3f};}actor(*this,TOWN[f.k],a);}
 talk(m,0,t,fi);talk(o,1,t,fi);m.eyes*=blink(t,.9f);o.eyes*=blink(t,1.7f);
 Out om=actor(*this,MUSTAFA,m),oo=actor(*this,OMAR,o);
 if(!B){M R=orient(om.body.z*1.f+Y*.35f);phone(*this,om.hand[0]+Y*.15f+om.body.z*.05f,R);}
 mug(*this,oo.hand[1]+oo.body*V{-.02f,.05f,.10f},oo.body,rgb(0xffb63d));
 if(!B){V tg=mix(V{.02f,2.75f,.4f},V{.0f,3.35f,.4f},s(0,1,q));V e=mix(V{.25f,.95f,6.3f},V{-.05f,.75f,5.5f},s(0,1,q));c={e,tg,len(e-tg)*.93f,1.5f,.02f};fo={0,2,0};}
 else{V tg=om.face+V{.36f,.42f,0};V e=om.face+V{-.12f+.05f*wob(t,.7f,0),-.42f+.05f*wob(t,.6f,2),2.55f};c={e,tg,len(e-tg)*.98f,3.f,-.10f+.02f*wob(t,.8f,1)};fo=om.face;c.shake=.5f;}
 look(*this,c,fo,t);keep=1.1f;bloom=.10f;vignette=.25f;grain=1;exposure=1.05f;
 const char*D=getenv("DUMP");
 if(D){char nm[300];snprintf(nm,300,"%s/%04d.bin",D,fi);FILE*f=fopen(nm,"wb");int n=verts.size(),k=faces.size();fwrite(&n,4,1,f);fwrite(&k,4,1,f);
  for(auto&v:verts){float a[6]={v.p.x,v.p.y,v.p.z,v.col.x,v.col.y,v.col.z};fwrite(a,4,6,f);}for(auto&q:faces){int a[4]={q.a,q.b,q.c,q.m};fwrite(a,4,4,f);}
  V e=cam.eye;float x[19]={e.x,e.y,e.z,cam.axes.x.x,cam.axes.x.y,cam.axes.x.z,cam.axes.y.x,cam.axes.y.y,cam.axes.y.z,cam.axes.z.x,cam.axes.z.y,cam.axes.z.z,cam.focal/rw,mo.dir.x,mo.dir.y,mo.dir.z,mo.rad,mo.spin,len(fo-e)};fwrite(x,4,19,f);fclose(f);return;}
 // sky objects of our own engine: stars and a baked Moon
 V E0=cam.eye;for(int i=0;i<260;i++){float a=(rnd(i)-.5f)*2.6f,h=.1f+1.2f*rnd(i+900);V dr=norm(V{sinf(a)*cosf(h),sinf(h),-cosf(a)*cosf(h)});if(dot(dr,mo.dir)>cosf(mo.rad+.02f))continue;ell(BRIGHT,E0+dr*90,gray(.05f+.09f*rnd(i+40)),V{230,235,255},{},5);}
 float D0=70,R0=D0*sinf(mo.rad);V C=E0+mo.dir*D0;V sl=norm(V{-.75f,.55f,.62f});M sp=ry(mo.spin)*rx(.25f);
 globe(BRIGHT,900,450,[&](V n,float u,float v){float e=1.f/TW;V l=n;float U=atan2f(l.x,l.z)/tau+.5f,W=acosf(clamp(l.y,-1.f,1.f))/pi;
float a=tex(U,W,0),sn=max(.15f,sqrtf(1-l.y*l.y)),du=(tex(U+3*e,W,1)-tex(U-3*e,W,1))/(6*sn)*TW/tau*.03f,dv=(tex(U,W+6*e,1)-tex(U,W-6*e,1))/6*TW/tau*.03f;V tu=norm(V{l.z,0,-l.x}+V{1e-5f,0,0}),tv=cross(tu,l);V nn=norm(l-tu*du+tv*dv);
   V w=sp*nn;float lam=pow(sat(dot(w,sl)),.8f),alb=.35f+.85f*a;V col=V{262,256,244}*(alb*(.03f+1.05f*lam));float hz=s(.30f,-.05f,norm(sp*l*R0+C-E0).y);col=mix(col,V{95,125,175},.55f*hz);return Vertex{C+sp*l*R0,col,l};});
 raster<true>();raster<false>();resolve();finish();print();
}
int main(int c,char**v){FILE*f=fopen(getenv("MOON"),"rb");TEX.resize(2*TW*TH);if(!f||fread(TEX.data(),4,TEX.size(),f)!=TEX.size())return 1;
 if(c<2){printf("%d\n",NSHOT);return 0;}Stage d('b',atoi(v[1]),atoi(v[2]));int st=c>5?atoi(v[5]):1;for(int i=0;i<atoi(v[4]);i++)d.run(min(NSHOT-1,atoi(v[3])+i*st));return 0;}
