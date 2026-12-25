#pragma once
// Common parts of every episode: timing, talking, blinking, idle motion, props.
#include "timeline.hpp"   // generated: FPS, NL, START[], DUR[], WHO[], ENV[], NF
struct Shot{V eye,target;float width=2;float ap=20,roll=0;float shake=0;};
float env(int f){return f<0||f>=NF?0:ENV[f];}
int lineAt(float t){int i=0;while(i+1<NL&&t>=START[i+1])i++;return i;}
float LT(int i,float t){return t-START[i];}
float LP(int i,float t){return sat((t-START[i])/DUR[i]);}
float blink(float t,float ph){float k=frac((t+ph)/2.7f)*2.7f;return 1-.97f*bell((k-.12f)/.055f)-.97f*(rnd(int((t+ph)/2.7f)+77)>.72f?bell((k-.38f)/.05f):0);}
float wob(float t,float f,float p){return sinf(t*f*tau+p)*.6f+sinf(t*f*tau*1.63f+p*2.1f)*.4f;}
void talk(Pose& p,int who,float t,int f){
 int i=lineAt(t);bool on=WHO[i]==who&&t<START[i]+DUR[i]+.05f;
 float e=on?.25f*env(f-1)+.5f*env(f)+.25f*env(f+1):0;
 p.mouth=max(p.mouth*(on?0.f:1.f),e);p.wide+=on?.5f*wob(t,3.1f,1):0;
 p.hp-=.07f*e;p.hr+=on?.035f*wob(t,.9f,who):.012f*wob(t,.3f,who);p.hy+=on?.05f*wob(t,.6f,who+2.f):.02f*wob(t,.25f,who);
 p.brow+=.35f*e;p.squash+=.035f*e;p.hip.y+=.006f*wob(t,.45f,who);
}
void look(Stage& d,const Shot& c,V focusOn,float t){
 V j=V{wob(t,.23f,0),wob(t,.19f,2),0}*.012f+V{wob(t,9,1),wob(t,11,3),0}*(.05f*c.shake);
 d.view(c.eye+j,c.target+j*.4f,c.width,focusOn,c.ap,c.roll+.02f*c.shake*wob(t,8,5));
}
// ---- props
void pan(Stage& d,V p,M B){using namespace kitchen;
 d.solid(METAL,p-B.y*.117f,p,.387f,rgb(0x4a4650),.461f,44);d.solid(METAL,p,p+B.y*.002f,.444f,ink,.444f,40);
 d.ring(METAL,p+B.y*.012f,B*rx(pi*.5f),.455f,.02f,rgb(0x8b8794),40,8);
 V u=B*norm(V{.42f,.05f,-.9f});d.bar(METAL,p+u*.42f,p+u*.72f,.04f,rgb(0x8b8794),12);d.solid(WOOD,p+u*.66f,p+u*1.12f,.052f,wood,.066f,16);}
V panHandle(V p,M B){return p+B*norm(V{.42f,.05f,-.9f})*.93f;}
void egg(Stage& d,V p,M B){d.globe(GLAZE,20,14,[&](V q,float u,float v){V l{.085f*q.x*(1-.18f*q.y),.112f*q.y,.085f*q.z*(1-.18f*q.y)};return Vertex{p+B*l,rgb(0xf6dcc0),l};});}
void tomato(Stage& d,V p,M B){d.globe(GLAZE,24,14,[&](V q,float u,float v){float r=1+.05f*cosf(u*tau*5)*(1-q.y*q.y);V l{.125f*q.x*r,.105f*q.y-.02f*bell(sqrtf(q.x*q.x+q.z*q.z)*4)*(q.y>0),.125f*q.z*r};return Vertex{p+B*l,rgb(0xdf2f22),l};});
 for(int i=0;i<5;i++){float a=i*tau/5;d.lens(LEAF,p+B*V{0,.09f,0},p+B*V{.085f*cosf(a),.10f,.085f*sinf(a)},.02f,.008f,rgb(0x3f8a3a),B.y);}}
void mug(Stage& d,V p,M B,V c){d.solid(GLAZE,p-B.y*.1f,p+B.y*.1f,.09f,c,.1f,24,B.z);d.ring(GLAZE,p+B.y*.1f,B*rx(pi*.5f),.096f,.012f,c,28,7);d.ell(MATTE,p+B.y*.102f,{.086f,.004f,.086f},rgb(0x7a3a1c),B,20);d.ring(GLAZE,p+B.x*.115f,B,.055f,.017f,c,22,7);}
void bowl(Stage& d,V p,M B,V c){d.grid(GLAZE,34,12,[&](float u,float v){float a=v*1.45f;V l{.2f*sinf(a)*cosf(tau*u),-.17f*cosf(a)+.05f,.2f*sinf(a)*sinf(tau*u)};return Vertex{p+B*l,c,l};},true);d.ring(GLAZE,p+B.y*.03f,B*rx(pi*.5f),.2f,.014f,rgb(0xfff4dc),32,7);}
void spoon(Stage& d,V p,M B){d.bar(WOOD,p-B.y*.28f,p+B.y*.12f,.018f,rgb(0xc98a4a),9);d.ell(WOOD,p+B.y*.2f,{.06f,.09f,.02f},rgb(0xc98a4a),B,16);}
void blob(Stage& d,V p,float r,float t,V c){d.globe(GLAZE,30,20,[&](V q,float u,float v){float k=1+.12f*wob(t,.5f,q.x*2.2f)+.10f*wob(t,.4f,q.y*2.6f+2);V l=q*(r*k);return Vertex{p+l,c,l};});}
void remote(Stage& d,V p,M B,float press){using namespace kitchen;
 d.box(GLAZE,p,{.105f,.235f,.034f},rgb(0x262431),B);d.box(METAL,p,{.112f,.225f,.026f},rgb(0x8f93a6),B);
 d.solid(METAL,p+B*V{0,.085f,.033f},p+B*V{0,.085f,.046f},.077f,rgb(0xc9ccd8),.072f,28,B.y);
 d.solid(GLAZE,p+B*V{0,.085f,.04f},p+B*V{0,.085f,.082f-.034f*press},.062f,rgb(0xff2a1a),.056f,28,B.y);
 for(int j=0;j<3;j++)for(int i=-1;i<2;i++)d.ell(GLAZE,p+B*V{i*.055f,-.04f-.058f*j,.036f},{.019f,.019f,.012f},(i+j)%3==0?rgb(0xffc53a):(i+j)%3==1?rgb(0x47b7ff):rgb(0xf4f0ff),B,12);}
// round=0 ordinary flame, round=1 weightless ball
void flame(Stage& d,V b,float round,float t,float k=1){
 V blue=rgb(0x2468ff),rim=rgb(0x6fd0ff)*1.25f,hot=rgb(0xffa02a),org=rgb(0xff4d10);
 for(int s0=0;s0<1;s0++){float in=s0?.55f:1.f;
  d.globe(GLOW,36,28,[&](V q,float u,float v){
   float y=q.y*.5f+.5f,lick=.10f*sinf(t*13+q.x*3)*y+.07f*sinf(t*19+q.z*4+1)*y;
   float r=.17f*powf(sat(1.0f-y),.85f)*(.75f+1.0f*bell((y-.22f)*2.4f));
   V tear{r*norm(V{q.x,0,q.z+.0001f}).x*in+lick*y,y*.62f*(1+.09f*sinf(t*11)+.05f*sinf(t*23))*in,r*norm(V{q.x,0,q.z+.0001f}).z*in};
   float br=1+.035f*sinf(t*2.4f);V ball=q*(.21f*in*br)+V{0,.30f,0};
   V p=b+mix(tear,ball,round)*k;
   V c=mix(mix(org,hot,sat(1-y*1.2f)),blue,round);
   return Vertex{p,c,mix(rgb(0xff7a1c)*1.1f,rim,round)};});}
 kitchen::flameP=b+V{0,.32f,.0f};kitchen::flameI=mix(1.1f,1.7f,round);kitchen::flameC=mix(V{1,.55f,.22f},V{.35f,.62f,1.15f},round);}
