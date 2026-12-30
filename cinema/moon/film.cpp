// ep049: the whole film. Geometry + camera + mood of every frame.
//  DUMP=dir ./film W H first count step -> dir/NNNN.bin for Blender (film.py);  without DUMP -> quick preview, raw rgb
#include "../../show/studio.hpp"
#include "../../show/nib.hpp"
#include "../../show/place_kitchen.hpp"
#include "../../show/hero.hpp"
#include "../../show/film.hpp"
#include "../../show/place_street.hpp"
#include "../../show/lens.hpp"
using namespace kitchen;
const int WATER=PANE,LAVA=PITCH;
struct Mood{V dir{0,.5f,-1};float rad=.5f,spin=-.5f;V zen{.006f,.013f,.045f},mid{.022f,.052f,.15f},hor{.085f,.18f,.38f};float stars=1,expo=.88f,key=8,front=150;V keyC{.72f,.86f,1};V keyD{0,0,0};float lamps[4]={0,0,0,0};
 float crack=0,brk=0,rings=0,moon=1,space=0,fstop=11,lava=0;V earthC{0,-1000,0};float earthR=1000,earth=0;V pole{0,.374f,.927f};float haze=.75f;V frontC{1,.88f,.76f};}G;
V sky3(float az,float el){return norm(V{sinf(az)*cosf(el),sinf(el),-cosf(az)*cosf(el)});}
void phone(Stage& d,V p,M B){d.box(GLAZE,p,{.085f,.165f,.012f},rgb(0x20222b),B);d.box(BRIGHT,p-B.z*.0135f,{.074f,.150f,.002f},rgb(0x9fc0f0),B);d.ell(GLAZE,p+B*V{-.045f,.12f,.013f},gray(.018f),ink,B,10);}
void runLegs(Pose& p,float ph,float k=1){for(int j=0;j<2;j++){float a=ph+j*pi;p.foot[j]={j?.17f:-.17f,-.84f+.30f*k*max(0.f,sinf(a)),.10f+.42f*k*cosf(a)};}p.hip.y+=.07f*k*abs(sinf(ph));}
// ---------- places
void nightTown(Stage& d,float t,float swing){
 size_t f0=d.faces.size();street::town(d,t,swing,false);
 for(int j=7;j<15;j++)for(int i=-7;i<8;i++){float r=rnd(i*31+j*97+500);d.box(DECOR,{i*.52f+.26f*(j%2),-.03f,j*.52f},{.245f,.05f,.245f},mix(rgb(0xd9bf98),rgb(0xc7a37d),r));}
 for(size_t i=f0;i<d.faces.size();i++){auto&f=d.faces[i];if(f.m!=GLAZE)continue;Vertex&a=d.verts[f.a];V cl=a.col;bool lit=len(cl-rgb(0xffe29a))<2||len(cl-V{300,214,120})<2,dark=len(cl-rgb(0x5f8296))<2;if(!lit&&!dark)continue;
  int cell=int(floorf(a.p.z*.55f+40))*7+int(a.p.y*.55f)+(a.p.x>0?31:0);if(lit||rnd(cell+11)>.62f){for(int k:{f.a,f.b,f.c})d.verts[k].col=V{300,204,110};f.m=BRIGHT;}else for(int k:{f.a,f.b,f.c})d.verts[k].col=rgb(0x33475f);}
}
// the sea is pulled up under the Moon into a standing mountain of water
struct Sea{float A,z0,level;float bx=1.f;};
float seaY(const Sea& S,float x,float z,float t){float u=s(S.z0,S.z0-7.f-S.A*.25f,z),far=1-.35f*s(-22,-60,z);
 return S.level+S.A*bell((x-S.bx)/17.f)*powf(u,1.35f)*far+(.05f+.10f*u*sat(S.A*.2f))*(sinf(x*1.1f+z*.9f+t*2.6f)+.6f*sinf(x*2.3f-z*1.7f+t*3.7f)+.4f*sinf(z*3.1f+t*5));}
void sea(Stage& d,const Sea& S,float t){V deep=rgb(0x0d5f86),teal=rgb(0x2aa3ad),foam=rgb(0xf2fbff);
 d.grid(WATER,150,170,[&](float u,float v){float z=4-10*v-58*v*v*v,x=(u-.5f)*(26+60*v);float y=seaY(S,x,z,t),k=(y-S.level)/max(.5f,S.A);
  float n=noise(V{x*.9f,y*.9f-t*1.6f,z*.4f})*.5f+.5f*noise(V{x*2.7f,y*2.4f-t*2.6f,z});float crest=s(.60f,1.02f,k+.28f*n)*sat(S.A*.4f),streak=s(.16f,.50f,n)*s(.10f,.45f,k)*.9f;
  float edge=bell((z-S.z0+.7f)/.5f)*.6f;V c=mix(deep,teal,sat(k*1.1f));return Vertex{V{x,y,z},mix(c,foam,sat(max(max(crest,streak),edge))),{x,y,z}};});}
void beach(Stage& d,float t){
 d.grid(DECOR,70,70,[&](float u,float v){float x=(u-.5f)*46,z=9-22*v;float y=z>0?0.f:.13f*z;y+=.03f*noise(V{x*1.7f,0,z*1.7f});return Vertex{V{x,y,z},mix(rgb(0xe9cf98),rgb(0xcfae76),.5f+.5f*noise(V{x*.8f,3,z*.8f})),{x,y,z}};});
 for(int i=0;i<24;i++){float x=bipolar(i+3)*6,z=3.5f-rnd(i+60)*4;d.ell(i%3?MATTE:CLOTH,{x,.02f,z},{.05f+.05f*rnd(i),.03f,.05f},i%3?rgb(0xb9a98c):rgb(0xffb7a0),ry(i),10);}}
void umbrella(Stage& d,V p,M B){d.bar(WOOD,p,p+B.y*2.5f,.035f,rgb(0xf3e2c0),10);
 d.grid(CLOTH,48,10,[&](float u,float v){float a=v*1.12f,r=1.25f*sinf(a);V l{r*cosf(u*tau),2.5f-.75f+.75f*cosf(a)+.03f*cosf(u*tau*8)*v,r*sinf(u*tau)};return Vertex{p+B*l,int(u*7.999f)%2?rgb(0xfff4de):rgb(0xe2483a),l};},true);}
void boat(Stage& d,V p,M B){d.globe(WOOD,30,16,[&](V q,float u,float v){V l{.42f*q.x*(1-.35f*q.z*q.z),.34f*min(q.y,.15f),1.05f*q.z};l.y+=.14f*q.z*q.z;return Vertex{p+B*l,q.y>-.1f?rgb(0xfff2dc):rgb(0xd8402f),l};});
 d.bar(WOOD,p,p+B.y*2.1f,.03f,rgb(0x8d5533),8);d.grid(CLOTH,8,12,[&](float u,float v){V l{.20f*sinf(u*pi)*(1-v),.3f+1.7f*v,.05f+.95f*u*(1-v)};return Vertex{p+B*l,rgb(0xfff6e6),l};});d.grid(CLOTH,8,12,[&](float u,float v){V l{.02f+.20f*sinf(u*pi)*(1-v),.3f+1.7f*v,.05f+.95f*u*(1-v)};return Vertex{p+B*l,rgb(0xfff6e6),l};});}
void wall(Stage& d,float z,float rows,float crackK,float t){const float bh=.33f,bw=.78f;
 for(int r=0;r<int(ceilf(rows));r++)for(int i=-6;i<7;i++){float pop=sat((rows-r)*1.6f-rnd(r*17+i+90)*.6f);if(pop<=0)continue;float x=(i+(r%2?.5f:0.f))*bw;float over=1+.22f*sinf(pop*pi);
  V p{x,.12f+bh*(r+.5f)+(1-pop)*.9f,z+.02f*bipolar(r*31+i)};d.box(DECOR,p,V{bw*.485f,bh*.46f,.24f}*(.3f+.7f*pop)*mix(over,1.f,pop),mix(rgb(0xb8543c),rgb(0xd98560),rnd(r*13+i+500)),rz(.03f*bipolar(r*7+i))*rx((1-pop)*1.2f));}
 float top=.12f+bh*floorf(rows);d.box(DECOR,{0,top*.5f+.05f,z-.03f},{6*bw,max(.02f,top*.5f-.08f),.17f},rgb(0xd8cdbd));}
float crackX(float z){return .10f+.42f*sinf(z*.9f+.6f)+.26f*sinf(z*2.3f)+.12f*sinf(z*5.1f);}
void splitTown(Stage& d,float g,float t){ // g 0..1: the street opens along a zigzag
 size_t v0=d.verts.size(),f0=d.faces.size();nightTown(d,t,1.2f*sinf(t*9)*sat(g*3));float w=1.05f*g;
 vector<signed char> side(d.verts.size()-v0);
 for(size_t i=f0;i<d.faces.size();i++){} // boxes keep whole: side by their own centre
 for(size_t i=v0;i<d.verts.size();i++)side[i-v0]=d.verts[i].p.x>crackX(d.verts[i].p.z)?1:-1;
 size_t out=f0;for(size_t i=f0;i<d.faces.size();i++){auto f=d.faces[i];int a=side[f.a-v0],b=side[f.b-v0],c=side[f.c-v0];if((a!=b||b!=c)&&d.verts[f.a].p.z>-14.5f&&d.verts[f.a].p.y<.2f)continue;d.faces[out++]=f;}d.faces.resize(out);
 for(size_t i=v0;i<d.verts.size();i++){auto&v=d.verts[i];float k=side[i-v0],nr=s(-15.f,-10.f,v.p.z);float x=v.p.x;if(v.p.z<-14.5f){v.p=V{0,0,-16.5f}+rz(-.13f*g)*(v.p-V{0,0,-16.5f});continue;}
  v.p.x+=k*w*.5f*nr;v.p.y+=(k>0?.22f*g:-.30f*g)*nr;float tl=k*.085f*g;v.p.y+=(abs(x)-1.f)*(-abs(tl))*.0f;if(abs(x)>2.4f){V o{2.4f*k,0,v.p.z};v.p=o+rz(tl)*(v.p-o);}}
 // torn walls and glow below
 for(int k:{-1,1})d.grid(DECOR,140,10,[&](float u,float v){float z=8-23*u,nr=s(-15.f,-10.f,z);float y0=(k>0?.22f*g:-.30f*g)*nr;V q{crackX(z)+k*(w*.5f*nr)-k*.22f*v*nr+.10f*noise(V{z*3,v*5,float(k)})*v,y0-1.6f*v-.02f,z};return Vertex{q,mix(rgb(0x5d4433),rgb(0x1d1210),v),q};});
 for(int k:{-1,1})d.grid(DECOR,8,140,[&](float u,float v){float z=8-23*v,nr=s(-15.f,-10.f,z);float x0=crackX(z)+k*(w*.5f*nr);V q{mix(x0,7.f*k,u),(k>0?.22f*g:-.30f*g)*nr-.055f+(u>.02f?k*0.f:0.f),z};if(abs(q.x)>2.4f)q.y-=.3f;return Vertex{q,rgb(0x6d5a48),q};});
 d.grid(LAVA,120,6,[&](float u,float v){float z=8-23*u;V q{crackX(z)+(v-.5f)*(w*1.3f+.1f),-1.05f+.05f*sinf(z*3+t*3),z};float n=noise(V{q.x*3,t*.8f,z*2.2f});return Vertex{q,mix(rgb(0xff5a12),rgb(0xffc04a),sat(.4f+n)),q};});
}
float ridge(float x,float z,float f){float a=0,k=1;for(int i=0;i<5;i++){a+=k*(1-abs(noise(V{x*f,7.f*i,z*f}))*2.f);k*=.5f;f*=2.07f;}return a*.5f;}
void rockGrid(Stage& d,int nu,int nv,float x0,float x1,float z0,float z1,auto h,float snow){
 d.grid(MATTE,nu,nv,[&](float u,float v){float x=mix(x0,x1,u),z=mix(z0,z1,v),y=h(x,z);float e=.25f,sl=abs(h(x+e,z)-y)/e+abs(h(x,z+e)-y)/e;float sn=s(1.55f,.75f,sl+.35f*noise(V{x*2,1,z*2}))*s(snow-1.5f,snow+.8f,y);
  V c=mix(rgb(0x6e6672),rgb(0x4a4552),.5f+.5f*noise(V{x*1.3f,y*3,z*1.3f}));return Vertex{V{x,y,z},mix(c,rgb(0xf3f7ff),sn),{x,y,z}};});}
void mountain(Stage& d,float t,float slope,bool flood,float fy=-9.6f){
 auto h=[&](float x,float z){float base=slope*z,edge=max(0.f,abs(x+.2f*sinf(z))-2.0f)+max(0.f,-z-3.4f)*(slope>0?.0f:1.f);float r=ridge(x,z,.35f);return base-edge*(.80f+.35f*r)+.16f*r*sat(edge*2)+.05f*noise(V{x*2.5f,0,z*2.5f})*(slope>0?1.f:.6f);};
 rockGrid(d,150,130,-13,13,7,-16,h,-3.5f);
 for(int k=0;k<9;k++){float x=(k%2?1:-1)*(2.0f+1.0f*rnd(k+5)),z=2.2f-k*.85f;float r=.22f+.3f*rnd(k+9);d.ell(MATTE,{x,h(x,z)+r*.3f,z},{r*1.1f,r*.8f,r},rgb(0x625b68),ry(k),16,.35f);d.ell(MATTE,{x,h(x,z)+r*.62f,z},{r*.85f,r*.5f,r*.8f},rgb(0xf3f7ff),ry(k),14,.25f);}
 auto far=[&](float zc,float amp,float seed){return [=](float x,float z){float c=bell((z-zc)/7.f);return -15+c*(11+amp*(ridge(x+seed,z,.075f))+3*sinf(x*.13f+seed));};};
 rockGrid(d,130,34,-52,52,-28,-48,far(-38,9,3),-4.f);rockGrid(d,130,30,-80,80,-52,-76,far(-64,15,21),-2.f);
 if(flood){d.grid(WATER,70,60,[&](float u,float v){float x=(u-.5f)*110,z=-3-68*v;V q{x,fy+.12f*sinf(x*.8f+z*.5f+t*1.6f),z};return Vertex{q,rgb(0x1f7fa0),q};});}
}
void floatHouse(Stage& d,V p,float t){size_t v0=d.verts.size();street::house(d,{0,0,0},{1.55f,1.75f,1.6f},rgb(0xf0c48a),rgb(0xb9503c),1,2);M B=ry(-1.25f+.04f*sinf(t))*rz(.13f*sinf(t*1.7f))*rx(.08f*sinf(t*1.3f+1));for(size_t i=v0;i<d.verts.size();i++)d.verts[i].p=p+B*(d.verts[i].p-Y*1.2f)*1.15f+Y*(.15f*sinf(t*1.9f));}
void suitcase(Stage& d,V p,M B){d.box(CLOTH,p-B.y*.30f,{.30f,.21f,.10f},rgb(0x8a5a2c),B);for(int j:{-1,1})d.box(CLOTH,p-B.y*.30f+B.x*(.17f*j),{.025f,.215f,.106f},rgb(0x5d3a1c),B);d.ring(CLOTH,p-B.y*.06f,B,.07f,.018f,rgb(0x3a2412),20,6);
 d.box(CLOTH,p-B.y*.52f+B.x*.2f+B.z*.05f,{.05f,.10f,.02f},rgb(0xfff4de),B*rz(.3f));d.box(CLOTH,p-B.y*.12f-B.x*.33f,{.07f,.045f,.02f},rgb(0x2b8f86),B*rz(-.4f));}
bool pov(float t){return (t>=START[3]-.04f&&t<START[3]+1.30f)||(t>=START[9]-.04f&&t<START[10]-.04f);}
void Stage::run(int fi){
 float t=(fi+.5f)/FPS;frame=fi;verts.clear();faces.clear();prints[0]=prints[1]={9,9,9};int i=lineAt(t+.04f);if(i<NL-1&&t+.04f>=START[i+1])i++;
 float end=i+1<NL?START[i+1]-.04f:NF/float(FPS),beg=i?START[i]-.04f:0,L=t-beg,p=sat(L/(end-beg));
 G=Mood{};eyeK=.80f;Pose m,o;Shot c;V fo{0,2,0},tg;bool M_=true,O_=true,tea=true,ph=false;int phh=0;float kf=.95f;V ey;V mdl;
 street::light(*this,V{0,1.5f,-1.5f},13);
 m.look=o.look={0,2,7};o.smile=.35f;o.eyes=.85f;o.hand[1]={.30f,.42f,.48f};m.brow=.6f;
 auto lampsOn=[&](float k){for(int q=0;q<4;q++){float f=1;if(k>0){float n=noise(V{t*13,q*5.f,0});f=n>-.25f?1.f:.12f;}G.lamps[q]=f;}};
 float quake=0;
 switch(i){
 case 0:{ // town, the Moon climbs; neighbours burst out, point, lamps tremble
  G.dir=sky3(mix(.05f,-.02f,p),mix(.34f,.52f,p));G.rad=mix(.40f,.52f,p);G.spin=-.5f+.05f*t;lampsOn(1);mdl=G.dir*50;quake=.18f;
  m.hip={-.80f,.99f,.55f};m.yaw=pi-.05f;m.look=mdl;m.hp=-.34f*s(0,.3f,p);float u=s(.42f,.72f,p);m.hand[0]=mix(V{-.5f,-.08f,.2f},V{-.70f,1.36f,.38f},u);m.hand[1]=mix(V{.5f,-.08f,.2f},V{.72f,.55f,.3f},s(.02f,.2f,p)*(1-u));ph=true;
  o.hip={.78f,.99f,.35f};o.yaw=pi-.55f;o.hy=-.75f*(1-s(.6f,.9f,p));o.look=p<.6f?V{-.6f,2.1f,4.f}:mdl;o.hp=-.22f*s(.6f,.9f,p);o.hand[0]=mix(V{-.5f,-.05f,.2f},V{-.80f,1.22f,.40f},s(.12f,.35f,p)*(1-s(.8f,1.f,p)));
  struct F{float x0,x1,z,d;int k;};for(F f:{F{-2.2f,-.05f,-2.9f,-.12f,0},F{2.35f,1.75f,-1.9f,.02f,1},F{-2.3f,-1.95f,-1.5f,.15f,2},F{2.3f,.62f,-5.6f,.0f,2},F{-2.3f,-.75f,-6.4f,.10f,1}}){float r=s(f.d-.35f,f.d+.42f,p);bool run=r<.97f;Pose a;a.hip={mix(f.x0,f.x1,r),.99f,f.z+.5f*(1-r)};float dirx=f.x1>f.x0?1:-1;
   a.yaw=run?mix(dirx*1.5f,pi*dirx,s(.6f,1,r)):pi;if(run)runLegs(a,t*17+f.k*2,1-s(.8f,1.f,r));a.look=mdl;a.hp=-.3f*s(.5f,1,r);a.brow=1;a.mouth=.5f+.3f*wob(t,3,f.k);float pt=s(.62f,.95f,r);int hn=f.k%2;a.hand[hn]=mix(V{hn?.5f:-.5f,.35f,.4f},V{hn?.45f:-.45f,1.35f+.05f*wob(t,3,f.k),.45f},pt);a.hand[1-hn]=mix(V{hn?-.5f:.5f,.35f,-.1f},V{hn?-.40f:.40f,1.15f,.12f},pt*(f.k==2));actor(*this,TOWN[f.k],a);}
  tg=mix(V{.02f,2.75f,.4f},V{0,3.35f,.4f},s(0,1,p));ey=mix(V{.25f,.95f,6.3f},V{-.05f,.75f,5.5f},s(0,1,p));kf=.93f;fo={0,2,0};nightTown(*this,t,.7f*sinf(t*7));G.front=230;}break;
 case 1:{ // selfie through his own phone
  G.dir=sky3(.10f,mix(.50f,.60f,p));G.rad=mix(.56f,.64f,p);G.spin=-.35f+.04f*t;lampsOn(0);mdl=G.dir*50;
  m.hip={-.46f,.99f,.75f};m.yaw=.12f;m.look={.25f,2.2f,6};m.smile=.95f;m.brow=.8f;m.hr=.10f;m.hand[0]={-.62f,.62f+.03f*wob(t,2,0),1.0f};m.hand[1]=mix(V{.5f,.1f,.3f},V{.70f,1.22f,.0f},s(.05f,.3f,p));
  {float g=pulse(.12f,.2f,.34f,.42f,p);m.hy=.5f*g;m.hp=-.25f*g;if(g>.3f)m.look=mdl;}
  o.hip={1.12f,.99f,-.60f};o.yaw=-.12f;o.look={.1f,2.1f,6};o.brow=.3f+.5f*s(.5f,.7f,p);
  nightTown(*this,t,.5f*sinf(t*5));G.front=170;kf=.98f;c.roll=-.10f+.02f*wob(t,.8f,1);c.shake=.5f;}break;
 case 2:{ // the Moon rushes over the roofs, both follow it
  float a=mix(-.62f,.66f,s(-.15f,1.1f,p));G.dir=sky3(a,.66f+.10f*sinf(p*pi));G.rad=.50f;G.spin=-1.2f+.12f*t;lampsOn(0);mdl=G.dir*50;
  o.hip={.72f,.99f,.55f};o.yaw=-.25f;o.look=p>.62f?mdl:V{0,1.4f,6};o.hand[0]=mix(V{-.42f,.75f,.5f},V{-.72f,1.22f,-.05f},s(.35f,.6f,p));o.hand[1]={.34f,.40f,.44f};o.brow=.5f;
  m.hip={-.80f,.99f,-.1f};m.yaw=pi-a*1.1f;m.look=mdl;m.hp=-.30f;m.hand[0]={-.42f,1.42f,.48f};m.hand[1]={.45f,1.30f,.45f};ph=true;m.mouth=.35f;
  tg=V{0,2.75f,0};ey=V{-.15f+.3f*p,.72f,4.7f};kf=1.0f;fo={.7f,2,.5f};nightTown(*this,t,.4f*sinf(t*5));G.front=190;}break;
 case 3:{ // ocean climbs after the Moon
  G.dir=sky3(.08f,.62f);G.rad=.42f;G.spin=-.8f;mdl=G.dir*50;Sea S{mix(1.5f,6.2f,s(0,1,p)),mix(-5.f,-4.2f,p),-.42f};sea(*this,S,t);beach(*this,t);float bz=-15;V b{1.2f,seaY(S,1.2f,bz,t),bz};boat(*this,b+Y*.15f,ry(.9f)*rz(.12f*sinf(t*2))*rx(-.25f*p));
  umbrella(*this,{1.75f,0,-.3f},rz(-.12f+.04f*wob(t,2,0)));O_=false;
  if(pov(t)){M_=false;tg={.3f,2.9f+.6f*L,-8};ey={-.1f,1.75f,2.4f};kf=.86f-.10f*L;fo={0,2,-9};c.shake=.6f;c.roll=.03f*wob(t,.7f,1);}
  else{m.hip={-.35f,.99f,.3f};m.yaw=.35f;m.look={.2f,2.0f,6};m.worry=.9f;m.smile=0;m.brow=.8f;m.hand[0]={-.42f,.42f,.42f};ph=true;m.hand[1]=mix(V{.5f,.1f,.2f},V{.80f,1.12f,-.25f},s(.52f,.66f,p));m.hy=.35f*pulse(.55f,.65f,.78f,.88f,p);tg={.10f,2.45f,.1f};ey={-.25f,1.55f,3.9f};kf=.80f;fo={-.4f,2.1f,.3f};}
  G.front=200;G.mid={.030f,.072f,.19f};}break;
 case 4:{ // Omar has tea while a mountain of water grows behind him
  G.dir=sky3(-.05f,.72f);G.rad=.40f;G.spin=-.8f;mdl=G.dir*50;Sea S{mix(6.5f,10.5f,p),mix(-4.4f,-2.9f,p),mix(-.40f,.10f,p),.3f};sea(*this,S,t);beach(*this,t);float bz=-13;boat(*this,{-1.7f,seaY(S,-1.7f,bz,t)+.15f,bz},ry(-.7f)*rz(.15f*sinf(t*2.2f))*rx(-.3f));
  o.hip={.50f,.99f,.6f};o.yaw=-.18f;o.look={0,1.9f,6};o.hand[0]=mix(V{-.42f,.72f,.5f},V{-.90f,.98f,-.15f},s(.12f,.3f,p));o.brow=.4f;
  m.hip={-.72f,.95f,-.4f};m.yaw=.35f;m.hy=0;m.look=p<.55f?V{-1,9,-12}:V{0,2,6};m.worry=1;m.smile=0;m.brow=1;m.eyes=1.05f;m.hand[0]={-.42f,1.10f,.12f};m.hand[1]={.42f,1.10f,.12f};{float k=s(.46f,.62f,p);m.yaw=mix(2.6f,.35f,k);m.hp=-.3f*(1-k);}
  tg=V{0,3.0f,0};ey=mix(V{.1f,1.0f,5.2f},V{-.1f,.85f,4.6f},p);kf=.95f;fo={.4f,2,.6f};G.front=230;G.mid={.030f,.072f,.19f};quake=.12f;}break;
 case 5:{ // bricks fly into a wall, water already looks over it
  G.dir=sky3(.15f,.80f);G.rad=.40f;G.spin=-.8f;mdl=G.dir*50;Sea S{mix(6.f,7.6f,p),mix(-3.0f,-2.35f,p),-.2f,0};sea(*this,S,t);beach(*this,t);wall(*this,-1.5f,mix(1.5f,8.4f,s(0,.72f,p)),0,t);O_=false;
  float hit=abs(sinf(t*11));m.hip={-.35f,.99f,.1f};bool turn=p>.58f;float tk=s(.50f,.68f,p);m.yaw=mix(pi-.7f,.15f,tk);m.look=turn?V{0,2,6}:V{.4f,1.8f,-1.5f};m.hy=-.55f*(1-tk);m.smile=mix(.4f,1.f,tk);m.brow=.6f;m.hand[0]=mix(V{-.42f,.75f+.35f*hit*(1-tk),.62f},V{-.55f,.12f,.12f},tk);m.hand[1]=mix(V{.42f,.55f,.60f},V{.72f,.85f,-.15f},tk);
  if(p>.70f)for(int k=0;k<5;k++){float x=(k<2?-2.05f+.55f*k:.55f+.55f*(k-2)),g=sat((p-.64f-.05f*k)*5);float yy=1.35f+.5f*((k*2)%3);for(int n=0;n<150;n++){float q=frac(rnd(n+k*97)+t*2.1f)*g;V r{bipolar(n*3+k),bipolar(n*5+k),bipolar(n*7+k)};ell(WATER,V{x,yy+.18f*q-1.5f*q*q,-1.28f+1.9f*q}+r*(.03f+.15f*q),V{.038f,.040f+.05f*q,.038f}*(.4f+.8f*rnd(n+9)),rgb(0x9fdcec),{},8);}}
  tg={0,2.05f,-.3f};ey={.35f,1.35f,4.4f};kf=.92f;fo=m.hip+Y;G.front=230;}break;
 case 6:{ // the street tears open
  G.dir=sky3(-.12f,.60f);G.rad=.46f;G.spin=-.8f;lampsOn(1);mdl=G.dir*50;float g=.10f+.90f*s(.05f,.72f,p);quake=.9f*(1-.5f*p);splitTown(*this,g,t);G.lava=g;
  float w=.52f*g;o.hip={.98f+w,1.0f+.22f*g,.5f};o.yaw=-.3f;o.look={0,1.6f,6};o.hand[0]=mix(V{-.40f,.35f,.45f},V{-.62f,1.05f+.12f*sinf(t*11),.35f},s(.55f,.68f,p));o.brow=.3f;o.roll=.03f*wob(t,5,1);
  m.hip={-.82f-w,.99f-.30f*g,.3f};m.yaw=.5f;m.look={.2f,-.6f,1.2f};m.worry=1;m.smile=0;m.brow=1;m.mouth=.45f;m.roll=.10f*wob(t,2.6f,2);for(int k=0;k<2;k++){float j=k?1:-1;m.hand[k]={j*.80f,.75f+.25f*sinf(t*13+k*2),.2f};}
  tg={0,1.75f,0};ey=mix(V{.15f,1.75f,6.0f},V{0,2.25f,5.4f},p);kf=.90f;fo={.8f,2,.4f};G.front=230;}break;
 case 7:{ // up the mountain with a suitcase, still filming
  G.dir=sky3(-.35f,.42f);G.rad=.30f;G.spin=-.6f;mdl=G.dir*50;G.zen={.03f,.028f,.10f};G.mid={.14f,.075f,.20f};G.hor={.62f,.24f,.17f};G.stars=.7f;mountain(*this,t,.20f,true);O_=false;
  float z=mix(-2.7f,.9f,p);m.hip={.05f+.12f*sinf(t*5),.99f+.20f*z,z};m.pitch=.16f;m.yaw=.10f*sinf(t*8.5f);runLegs(m,t*17);m.smile=.2f;m.worry=.6f;m.brow=.9f;m.look={0,m.hip.y+1.f,6};m.hand[1]={.52f,-.10f+.08f*sinf(t*17),.15f};m.hand[0]={-.55f,.95f,.55f};ph=true;
  tg={-.10f,m.hip.y+.95f,z-.4f};ey={.35f,m.hip.y+.35f,z+3.9f};kf=.88f;fo=m.hip+Y;c.shake=.7f;G.front=210;}break;
 case 8:{ // summit: Omar shows the first cracks
  G.dir=sky3(-.10f,.52f);G.rad=.46f;G.spin=-.35f;mdl=G.dir*50;G.zen={.02f,.022f,.085f};G.mid={.085f,.060f,.19f};G.hor={.42f,.20f,.24f};mountain(*this,t,0,true);G.crack=.42f*s(.35f,1.f,p);
  o.hip={.72f,.99f,.5f};bool up=p>.52f;float uk=s(.44f,.62f,p);o.yaw=mix(-.2f,-.75f,uk);o.look=up?mdl:V{0,2,6};o.hy=-.55f*uk;o.hand[0]=mix(V{-.42f,.60f,.5f},V{-.70f,1.32f,-.12f},s(.44f,.60f,p));
  m.hip={-.80f,.99f,.0f};m.yaw=mix(.3f,2.75f,uk);m.look=up?mdl:V{.8f,2,1};m.hp=-.28f*uk;m.brow=.8f;ph=true;m.hand[0]=mix(V{-.5f,.2f,.35f},V{-.40f,1.38f,.45f},uk);
  tg={0,2.75f,0};ey={.12f-.2f*p,.95f,5.0f};kf=.95f;fo={0,2,.4f};G.front=210;quake=.25f*s(.5f,.7f,p);}break;
 case 9:{ // his phone zooms in on the cracking Moon
  G.dir=sky3(-.10f,.52f);G.rad=.50f;G.spin=-.35f;G.crack=mix(.45f,1.f,s(0,.9f,p));G.zen={.02f,.022f,.085f};G.mid={.085f,.060f,.19f};G.hor={.42f,.20f,.24f};mountain(*this,t,0,true);M_=O_=false;
  ey={0,1.7f,1};tg=ey+sky3(-.10f,mix(.44f,.55f,s(.15f,.6f,p)))*10;kf=mix(1.15f,.62f,s(.15f,.62f,p));fo=tg;c.shake=.9f;c.roll=.02f*wob(t,1,0);}break;
 case 10:{ // space: tides rip it apart
  G.space=1;G.dir=sky3(mix(.10f,.04f,p),mix(.26f,.20f,p));G.rad=mix(.30f,.27f,p);G.spin=-.35f;G.crack=1;G.brk=.04f+.96f*powf(p,1.25f);G.earth=1;G.earthR=1000;G.earthC={-120,-1210,-560};G.pole=norm(V{-.85f,.25f,-.45f});M_=O_=false;ey={0,0,0};tg={0,.02f,-10};kf=.88f;fo=tg;G.expo=.55f;c.shake=.25f;}break;
 case 11:{ // his face
  G.dir=sky3(.30f,.40f);G.rad=.50f;G.spin=-.35f;mdl=G.dir*50;G.crack=1;G.brk=mix(.22f,.40f,p);G.zen={.02f,.022f,.085f};G.mid={.085f,.060f,.19f};G.hor={.42f,.20f,.24f};mountain(*this,t,0,true);O_=false;
  m.hip={-.25f,.99f,.6f};m.yaw=.1f;m.look={0,2.2f,6};m.worry=1;m.smile=0;m.brow=1.2f;m.eyes=1.15f;m.hand[0]={-.50f,1.12f,.14f};m.hand[1]={.50f,1.12f,.14f};tg={.10f,2.45f,.6f};ey=V{.05f,1.75f,mix(3.7f,3.0f,s(0,.35f,p))};kf=.86f;fo={-.2f,2.1f,.7f};G.front=170;c.shake=.6f*(1-p);}break;
 case 12:{ // space: rings
  G.space=1;G.moon=0;G.earth=1;G.earthR=100;G.earthC=mix(V{0,-6,-255},V{0,4,-385},s(0,1,p));G.rings=s(-.05f,.50f,p);G.pole=norm(V{.34f,.90f,.27f});M_=O_=false;ey={0,0,0};tg={0,0,-10};kf=1.02f;fo=tg;G.expo=.55f;}break;
 case 13:case 14:{ // sunrise under the rings
  G.moon=0;G.rings=1;G.pole={0,.374f,.927f};G.zen={.045f,.075f,.22f};G.mid={.26f,.20f,.36f};G.hor={.95f,.44f,.22f};G.stars=.35f;G.keyC={1,.70f,.45f};G.keyD=norm(V{-.75f,.38f,-.35f});G.key=6.5f;G.haze=0;mountain(*this,t,0,true,-2.3f);
  floatHouse(*this,{mix(-3.6f,.2f,(t-START[13])/4.9f),-.9f,-9.5f},t);
  if(i==13){m.hip={-.42f,.99f,.75f};m.yaw=.12f;m.look={.25f,2.2f,6};m.smile=p>.6f?1.f:.1f;m.worry=p>.6f?0.f:.35f;m.hr=.08f;m.hand[0]={-.62f,.62f+.03f*wob(t,2,0),1.0f};m.hand[1]=mix(V{.5f,.1f,.3f},V{.66f,.92f,.42f},s(.60f,.72f,p));o.hip={1.05f,.99f,-.55f};o.yaw=-.12f;o.look={.1f,2.1f,6};kf=1.05f;c.roll=-.09f+.02f*wob(t,.8f,1);c.shake=.4f;G.front=130;}
  else{o.hip={.62f,.99f,.6f};o.yaw=-.2f;o.look=p<.72f?V{0,1.9f,6}:V{-2,9,-9};o.brow=.3f+.8f*s(.6f,.8f,p);o.smile=.8f;o.hand[0]=mix(V{-.42f,.60f,.5f},V{-.62f,1.36f,.05f},s(.45f,.65f,p));m.hip={-.72f,.99f,.25f};m.yaw=.45f;m.look=p<.6f?V{.5f,2.05f,.8f}:V{0,1.9f,6};m.hy=.4f*(1-s(.54f,.68f,p));m.worry=.8f;m.smile=.1f;m.brow=.9f;m.hand[0]={-.35f,.45f,.45f};ph=true;
   tg={0,2.55f,0};ey=mix(V{.1f,1.35f,4.9f},V{0,1.25f,4.5f},p);kf=.95f;fo={.5f,2,.6f};G.front=170;}}break;
 }
 if(len2(mdl)==0)mdl=G.dir*50;
 talk(m,0,t,fi);talk(o,1,t,fi);m.eyes*=blink(t,.9f);o.eyes*=blink(t,1.7f);
 if(quake>0){V q=V{noise(V{t*17,0,1}),noise(V{t*19,4,2}),0}*.05f*quake;m.hip+=q;o.hip+=q*-.6f;c.shake+=quake;}
 Out om,oo;if(M_){om=actor(*this,MUSTAFA,m);if(ph){M R=orient(om.body.z+Y*.35f);if(i==7||i==3&&!pov(t)||i==14)R=orient(om.body.z*-.2f+Y*.5f+Z);if(i==7)R=orient(Z*-1.f+Y*.2f);phone(*this,om.hand[phh]+Y*.15f+om.body.z*.05f,R);}if(i==7)suitcase(*this,om.hand[1],om.body);if(i==5){M B=om.palm[0];bar(WOOD,om.hand[0]-B.z*.02f,om.hand[0]+B.z*.16f,.025f,rgb(0x8d5533));box(METAL,om.hand[0]+B.z*.30f,{.085f,.008f,.14f},rgb(0xc9ccd8),B);}}
 if(O_){oo=actor(*this,OMAR,o);if(tea)mug(*this,oo.hand[1]+oo.body*V{-.02f,.05f,.10f},oo.body,rgb(0xffb63d));}
 if(i==1){tg=om.face+V{.36f,.42f,0};ey=om.face+V{-.12f+.05f*wob(t,.7f,0),-.42f+.05f*wob(t,.6f,2),2.55f};fo=om.face;}
 if(i==13){tg=om.face+V{.38f,.36f,0};ey=om.face+V{-.10f+.05f*wob(t,.7f,0),.05f+.04f*wob(t,.6f,2),2.55f};fo=om.face;}
 c.eye=ey;c.target=tg;c.width=len(ey-tg)*kf;look(*this,c,fo,t);
 if(faces.empty())box(MATTE,{0,-3000,4000},{1,1,1},ink);
 const char*D=getenv("DUMP");
 if(D){char nm[300];snprintf(nm,300,"%s/%04d.bin",D,fi);FILE*f=fopen(nm,"wb");int n=verts.size(),k=faces.size();fwrite(&n,4,1,f);fwrite(&k,4,1,f);
  for(auto&v:verts){float a[6]={v.p.x,v.p.y,v.p.z,v.col.x,v.col.y,v.col.z};fwrite(a,4,6,f);}for(auto&q:faces){int a[4]={q.a,q.b,q.c,q.m};fwrite(a,4,4,f);}
  V e=cam.eye;vector<float> x{e.x,e.y,e.z,cam.axes.x.x,cam.axes.x.y,cam.axes.x.z,cam.axes.y.x,cam.axes.y.y,cam.axes.y.z,cam.axes.z.x,cam.axes.z.y,cam.axes.z.z,cam.focal/rw,G.dir.x,G.dir.y,G.dir.z,G.rad,G.spin,len(fo-e)};
  auto v3=[&](V a){x.push_back(a.x);x.push_back(a.y);x.push_back(a.z);};v3(G.zen);v3(G.mid);v3(G.hor);for(float a:{G.stars,G.expo,G.key})x.push_back(a);v3(G.keyC);v3(G.keyD);x.push_back(G.front);v3(G.frontC);for(float a:G.lamps)x.push_back(a);
  for(float a:{G.crack,G.brk,G.rings,G.moon,G.space,G.fstop,G.lava,G.earth,G.earthR,G.haze,t})x.push_back(a);v3(G.earthC);v3(G.pole);x.resize(80);fwrite(x.data(),4,80,f);fclose(f);return;}
 // quick look
 sun(norm(G.dir+V{.25f,.35f,0}),{0,1.5f,-1.f},15);auto sr=[](V c){return V{255*powf(c.x,.45f),255*powf(c.y,.45f),255*powf(c.z,.45f)};};zenith=sr(G.zen);horizon=sr(G.hor);fogC=horizon;fogK=.4f;key={.95f,1.05f,1.25f};sky=rgb(0x7f9fd0);ground=rgb(0x4b5670);ambient=.5f;fill=.3f;softness=.1f;
 if(G.moon>0)ell(BRIGHT,cam.eye+G.dir*140,gray(140*sinf(G.rad)),rgb(0xc8c8c4),{},50);if(G.earth>0)ell(BRIGHT,cam.eye+G.earthC*.2f,gray(G.earthR*.2f),rgb(0x3f78c0),{},60);
 raster<true>();raster<false>();resolve();finish();keep=1.1f;bloom=.05f;vignette=.2f;grain=0;exposure=1.05f;print();
}
int main(int c,char**v){if(c<2){printf("%d\n",NF);return 0;}Stage d('b',atoi(v[1]),atoi(v[2]));int st=c>5?atoi(v[5]):1;for(int i=0;i<atoi(v[4]);i++)d.run(min(NF-1,atoi(v[3])+i*st));return 0;}
