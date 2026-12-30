#include "../show/studio.hpp"
#include "../show/nib.hpp"
#include "../show/place_kitchen.hpp"
#include "../show/hero.hpp"
#include "../show/film.hpp"
#include "../show/place_street.hpp"
#include "../show/lens.hpp"
const float OFF=START[2]+DUR[2]+.12f, ON=START[10]+DUR[10]+.18f, LAND=START[11]+DUR[11]+.32f;
const V STOVE{-1.62f,.94f,.62f},WIN{-2.09f,2.178f,-3.83f},HAY{-.35f,0,.35f};
void pancake(Stage& d,V p,M B,float size=1,float curl=0){size_t n=d.verts.size();kitchen::cake(d,1,p,B,1.05f,curl,0);if(size!=1)for(size_t i=n;i<d.verts.size();i++)d.verts[i].p=p+(d.verts[i].p-p)*size;}
void dangle(Pose& p,float t,float k,float ph){ // weightless limbs, always bent a little
 p.foot[0]=V{-.24f,-.78f,.12f}+V{.05f*wob(t,.5f,ph),.09f*wob(t,.6f,ph+1),.2f*wob(t,.55f,ph+2)}*k;p.foot[1]=V{.24f,-.74f,.02f}+V{.05f*wob(t,.45f,ph+3),.09f*wob(t,.5f,ph+4),-.2f*wob(t,.5f,ph+5)}*k;}
void flap(Pose& p,float t,float sp){for(int k=0;k<2;k++){float j=k?1:-1;p.hand[k]={j*(.74f+.08f*wob(t,sp,k)),.72f+.30f*sinf(t*sp*tau+k*2.2f),.28f};}}
// neighbours: they have done this every day of their lives
void folk(Stage& d,float t,float fl,bool bored,int only=-1){
 struct F{V p;int pole;float yaw;};const F f[3]={{{-1.05f,.99f,-1.0f},0,.25f},{{1.05f,.99f,-4.9f},3,-.1f},{{-1.1f,.99f,-4.6f},2,.2f}};
 for(int i=0;i<3;i++){if(only>=0&&i!=only)continue;Pose p;p.hip=f[i].p+Y*((.55f+.12f*i)*fl+.03f*wob(t,.25f,i)*fl);p.yaw=f[i].yaw;p.roll=(.16f*(i%2?-1:1)+.05f*wob(t,.2f,i))*fl;
  p.look=fl>.1f?V{0,2.2f,6}:V{0,6,-16};p.smile=.35f;p.eyes=bored?.72f:.95f;if(fl>.05f)dangle(p,t,fl,i*2.f);
  V pl=street::POLE[f[i].pole];p.world[f[i].pole%2]=true;p.handW[f[i].pole%2]=pl+Y*(1.3f+.5f*fl);p.eyes*=blink(t,i*.9f);
  Out o=actor(d,TOWN[i],p);street::rope(d,p.hip+o.body*V{0,.02f,-.2f},pl+Y*1.05f,.10f*(1-fl),t+i);}
}
void hay(Stage& d,float hit){using namespace kitchen;for(int i=0;i<150;i++){float a=rnd(i)*tau,r=sqrtf(rnd(i+200))*1.0f,h=(1-r*r)*.62f*(1-.35f*hit);V p=HAY+V{r*cosf(a),h*.6f+.05f,r*sinf(a)*.8f};V u=norm(V{bipolar(i+7),.35f*rnd(i+3),bipolar(i+5)});
   if(i<16)d.ell(CLOTH,HAY+V{.55f*r*cosf(a),.20f*(1-.3f*hit),.45f*r*sinf(a)},{.5f,.3f*(1-.3f*hit),.45f},rgb(0xe0b04a),ry(a),14,.3f);d.bar(CLOTH,p-u*.2f,p+u*.2f,.014f,mix(rgb(0xf4cf6b),rgb(0xc58f30),rnd(i+9)),5);}}
void Stage::run(int fi){
 float t=(fi+.5f)/FPS;frame=fi;verts.clear();faces.clear();prints[0]=prints[1]={9,9,9};
 int i=lineAt(t);float p=LP(i,t),L=LT(i,t);bool home=i>=3&&i<=5,sky=i==7||i==9||(i==11&&t<LAND-.16f);
 Pose m,o;Shot c;V fo;float bang=0;bool showO=!home&&!sky,showM=home||sky||i==0||i>=11;
 V ck;M cb;float cks=1;bool cake=false;
 // ---------- Omar
 float fl=i==0?1.f:s(OFF,OFF+1.2f,t)*(t<ON||i<10?1.f:0.f);if(t>ON)fl=max(0.f,1-6*sq(t-ON));
 o.hip={.95f,.99f+.42f*fl,.35f};o.yaw=-.2f;o.smile=.5f;o.eyes=.92f;o.look={0,2,7};o.roll=.08f*wob(t,.15f,2)*fl;if(fl>.02f){dangle(o,t,fl*.5f,1);o.foot[0]=mix(V{-.2f,-.87f,.05f},V{-.05f,-.45f,.6f},fl);o.foot[1]=mix(V{.2f,-.87f,.05f},V{.3f,-.5f,.5f},fl);}
 o.hand[0]={-.34f,.50f,.5f};o.hand[1]={.5f,.1f,.25f};bool tea=true,rem=false;
 // ---------- Mustafa
 m.smile=.6f;m.look={0,2,7};
 if(!home){
  street::light(*this,sky?V{0,9,0}:V{0,1.5f,-1.5f},sky?16:11);
  if(i==0){ // payoff first: he is already flying past
   m.hip={-.55f+.55f*p,2.35f-.12f*p,.75f};m.roll=2.75f+.55f*p;m.yaw=.2f;m.smile=.1f;m.worry=.55f;m.brow=.7f;dangle(m,t,1,0);flap(m,t,.55f);m.look={0,1.9f,7};
   ck={.35f-.12f*p,3.30f-.08f*p,.6f};cb=rx(.5f+t*1.1f)*rz(.5f);cake=true;cks=.85f;}
  if(i==2){o.hip.x=.55f;o.hand[1]=mix(V{.6f,.3f,.4f},V{.12f,.02f,.42f},s(0,.3f,p));o.brow=.8f*s(.1f,.3f,p);tea=true;}
  if(i==6||i==8){o.look={-.6f,6.5f,2.f};o.hp=-.30f;o.brow=.4f;o.hand[1]=i==6?V{.62f,.86f+.08f*wob(t,1.6f,0),.35f}:V{.5f,.55f,.5f};if(i==8&&p>.45f)o.look={0,2,7},o.hp=0;}
  if(i==10){rem=true;tea=false;o.hip.x=.62f;o.yaw=-.05f;float u=s(0,.28f,p);o.hand[0]=mix(V{-.30f,.1f,.35f},V{-.27f,.60f,.62f},u);o.hand[1]=mix(V{.12f,.93f,.55f},V{-.08f,.80f,.72f},s(.55f,.9f,p));o.look=p<.35f?V{-2.5f,2.f,3}:V{0,2.05f,7};o.smile=.95f;o.eyes=.82f;o.brow=.4f;o.hy=.15f*(1-s(.25f,.4f,p));}
  if(i>=11){rem=i==13;tea=!rem;o.hip.x=.98f;if(i==12)o.look=HAY+Y*1.4f;if(i==13){o.hip.x=.62f;o.yaw=-.05f;o.hand[0]={-.27f,.60f,.64f};o.hand[1]={.40f,.52f,.52f};o.smile=1;o.eyes=.85f;o.look={0,2,7};}else o.hand[0]={-.12f,.86f,.55f};}
  if(sky){float h=i==7?7.5f+.5f*L:i==9?11.f+.7f*L:16.f-7.f*L-5*L*L;m.hip={-.2f+.15f*wob(t,.2f,0),max(h,4.f),1.f};
   if(i==11){m.roll=.25f*wob(t,.9f,1);m.pitch=.25f;for(int k=0;k<2;k++){float j=k?1:-1;m.hand[k]={j*(.62f+.05f*wob(t,3,k)),1.12f+.08f*wob(t,4,k),.1f};m.foot[k]={j*.3f,-.72f+.05f*wob(t,4,k+3),-.15f};}m.worry=1;m.brow=1;m.smile=0;m.look=m.hip+V{0,-.3f,5};}
   else{dangle(m,t,1,0);flap(m,t,.7f);m.roll=.22f*wob(t,.22f,0)+(i==9?.5f:0);m.look=i==7?m.hip+V{.1f,2.4f,5}:m.hip+V{.3f,1,6};m.smile=i==7?.8f:0;m.worry=i==7?.45f:1;m.brow=.8f;}
   ck=m.hip+V{.75f,1.6f+(i==11?.5f:0.f),-.1f};cb=rx(.5f+t*1.2f)*rz(.4f);cake=true;}
  if(i>=11&&!sky){float g=t-LAND,y=max(.62f,.62f+9.f*max(0.f,-g));m.hip={HAY.x,y,HAY.z};bang=bell((g-.03f)/.07f);
   m.foot[0]={-.32f,-.18f,.80f};m.foot[1]={.32f,-.18f,.80f};m.pitch=-.10f;m.hand[0]={-.62f,.02f,.35f};m.hand[1]={.62f,.02f,.35f};if(g<0){m.hand[0]={-.6f,1.1f,.1f};m.hand[1]={.6f,1.1f,.1f};}
   m.squash=1-.25f*bell((g-.05f)/.06f)+.08f*bell((g-.2f)/.06f);m.worry=.25f;m.smile=.05f;m.eyes=i==12?.62f:1.f;m.look=g<.45f&&i==11?V{HAY.x,5,1}:V{0,1.7f,7};}
 }else{
  street::indoor(*this);kitchen::winOpen=true;float a=max(0.f,t-START[4]),up=1.0f*(1-expf(-max(0.f,a-DUR[4]*.45f)/1.1f));
  m.hip={-.45f,.99f+min(.62f,up),.5f};m.yaw=.12f;float FL=START[3]+DUR[3]*.86f,dip=pulse(FL-.35f,FL-.1f,FL-.05f,FL+.05f,t),kick=pulse(FL-.05f,FL+.06f,FL+.5f,FL+.9f,t);
  V pp=m.hip+V{-.62f,.50f-.12f*dip+.28f*kick,.42f};M pb=rx(-.22f*kick)*rz(.05f);m.hip.y-=.12f*dip;m.foot[0].y=m.foot[1].y=-.87f+.12f*dip;
  if(i==5){float q=s(.25f,1.f,(t-START[5])/(START[6]-START[5]));q=q*q;m.hip=mix(V{-.5f,1.62f,.2f},WIN+V{.1f,-.55f,-.6f},q);m.pitch=-.75f*s(.2f,.8f,q);m.roll=.25f*q;pp=m.hip+V{.9f,.6f-.2f*q,.3f};pb=rz(t)*rx(.6f);}
  if(i==3){m.look=t<FL-.4f?V{.1f,2,7}:pp+Y;m.smile=.85f;m.brow=.4f;}
  if(i>=4){dangle(m,t,s(0,.4f,up),0);m.worry=.6f;m.brow=.9f;m.smile=0;m.eyes=1.05f;m.hand[1]={.72f,.6f+.25f*sinf(t*5),.3f};m.look=p<.45f&&i==4?pp+Y*1.2f:V{0,2,7};if(i==5){flap(m,t,1.6f);m.look=p<.5f?WIN:V{0,2,7};m.hy=p<.5f?-.5f:0;}}
  if(i<5){m.world[0]=true;m.handW[0]=panHandle(pp,pb);}
  ck=t<FL?pp+Y*.07f:V{pp.x,min(3.6f,1.62f+1.5f*(1-expf(-2.f*(t-FL)))+.38f*a),pp.z};if(i==4)ck.x=-1.02f;cb=t<FL?pb:rx(3.f*sinf(min(1.5f,(t-FL)*1.6f))+.4f*a);cake=true;
  if(i==5){float q=s(.1f,.8f,p);ck=mix(V{-1.05f,3.2f,.3f},WIN+V{-.2f,.2f,-.4f},q*q);cb=rx(t*3);}
  kitchen::room(*this);
  box(GLAZE,STOVE-Y*.49f,{.46f,.45f,.44f},rgb(0xe9dcc0));box(METAL,STOVE-Y*.025f,{.48f,.028f,.46f},rgb(0x55525e));box(GLAZE,STOVE+V{0,-.52f,.445f},{.33f,.25f,.012f},rgb(0x2b2a35));
  bar(METAL,STOVE+V{-.3f,-.22f,.49f},STOVE+V{.3f,-.22f,.49f},.02f,kitchen::custard);ring(METAL,STOVE+Y*.03f,rx(pi*.5f),.2f,.022f,rgb(0x22212a),32,8);for(int k=-1;k<2;k++)solid(METAL,STOVE+V{k*.2f,-.11f,.44f},STOVE+V{k*.2f,-.11f,.48f},.045f,rgb(0xe03a2c),.04f,18);
  flame(*this,STOVE+Y*.06f,s(0,.6f,a)*(a>0),t);kitchen::flameI*=.35f;
  for(int k=0;k<7;k++){float e=a*a/(a+.7f);V h{.35f+.16f*k,1.17f,-3.35f+.1f*(k%3)};V q=h+V{-.05f*k,.26f+.05f*(k%4),.34f+.06f*(k%3)}*e;if(i==5){float w=s(.05f+.05f*k,.7f+.04f*k,p);q=mix(q,WIN+Z*-.5f,w*w);}M B=ry(k+e)*rx(e*1.3f);if(k%3==0)egg(*this,q,B);else if(k%3==1)tomato(*this,q,B);else mug(*this,q,B,k%2?rgb(0x3fa7a0):rgb(0xffb63d));}
  ::pan(*this,pp,pb);
  key={1.2f,1.0f,.78f};edge={1.2f,.72f,.4f};this->sky=rgb(0x9fc0d6);ground=rgb(0xe28158);ambient=.40f;fill=.24f;softness=.12f;sun({-.75f,1.05f,.75f},{-.5f,1.6f,-.8f},8.5f);
 }
 if(!home){
  float sw=i==1?sinf(L*7.5f)*s(0,.3f,L):i<=2?.6f*sinf(t*7.5f)*(i==2):0;
  street::town(*this,t,sw,sky);
  if(!sky){folk(*this,t,fl,i==0,i==10||i==13?0:-1);if(i>=11)hay(*this,s(0,.1f,t-LAND));}
  else for(int k=0;k<7;k++)street::cloud(*this,{(k-3)*3.4f+.5f*(k%2),(i==11?m.hip.y+3.f-frac(L*1.5f+k*.23f)*9.f:(i==9?13.2f:9.6f)+1.2f*(k%3)),-6.f-1.6f*(k%4)},.9f+.2f*(k%2));
 }
 talk(m,0,t,fi);talk(o,1,t,fi);m.eyes*=blink(t,.4f);o.eyes*=blink(t,1.7f);
 Out om,oo;if(showM)om=actor(*this,MUSTAFA,m);
 if(showO){oo=actor(*this,OMAR,o);if(i!=10&&i<11||i==0)street::rope(*this,o.hip+oo.body*V{.1f,.02f,-.2f},street::POLE[1]+Y*1.1f,.1f*(1-fl),t);
  // belt with a big buckle: the running joke of the series
  ring(CLOTH,o.hip+oo.body*V{0,.03f,0},oo.body*rx(pi*.5f),.325f,.045f,rgb(0x6b3b2a),36,8);box(GOLD,o.hip+oo.body*V{0,.03f,.345f},{.085f,.065f,.02f},rgb(0xffc447),oo.body);
  if(tea){V h=oo.hand[0]+oo.body*V{.02f,.05f,.10f};mug(*this,h,oo.body*rx(i>=11?-.25f:0),rgb(0xffb63d));}
  if(rem){M B=oo.body*ry(-.1f)*rx(-.38f);float pr=i==10?pulse(ON-.09f,ON-.01f,ON+.1f,ON+.3f,t):0;remote(*this,oo.hand[0]+B*V{0,.10f,.05f},B,sat(pr));}}
 if(i>=11&&!sky){V hd=om.face+om.head*V{0,.53f,.04f};float ld=LAND+.42f;cake=true;cks=1.35f;if(t<ld){ck=hd+Y*(6.f*(ld-t));cb=rx((ld-t)*6);}else{ck=hd;cb=om.head;}}
 if(cake)pancake(*this,ck,cb,cks,i>=12||(i==11&&!sky&&t>LAND+.42f)?-.16f:.04f);
 // ---------- camera
 V mf=om.face,of=oo.face;
 switch(i){
  case 0:{V tg=mix(V{.05f,2.0f,.4f},V{.1f,1.95f,.3f},p);c={tg+mix(V{-.4f,-.55f,6.0f},V{.2f,-.35f,5.3f},s(0,1,p)),tg,mix(3.3f,3.0f,p),9,.05f};fo=mf;}break;
  case 1:{V tg=mix(V{0,7.4f,-16.f},V{0,6.6f,-16.f},p);c={V{.35f-.3f*p,1.5f,3.2f},tg,mix(5.4f,8.6f,s(.35f,1.f,p)),3,.02f};fo={0,3,-8};}break;
  case 2:{V tg=of+V{-.05f,-.42f,0};c={tg+V{-.35f,.02f,4.f},tg,1.75f-.22f*s(0,.4f,p),18};fo=of;c.shake=.4f*bell((t-START[2]-.12f)/.1f);}break;
  case 3:{V tg=mix(V{-.72f,1.72f,.5f},V{-.75f,1.95f,.5f},s(.75f,1,p));c={tg+V{-.5f+.3f*p,.05f,4.3f},tg,2.05f,20};fo=mf;}break;
  case 4:{V tg=mix(V{-.75f,2.35f,.5f},mf+V{-.05f,-.4f,0},s(.42f,.6f,p));c={tg+V{.2f,-.6f,4.2f},tg,mix(2.1f,2.4f,p),18,.05f};fo=mf;}break;
  case 5:{V tg=mix(V{-.55f,1.75f,.2f},V{-1.7f,2.05f,-3.f},s(.15f,.7f,p));c={V{.35f,1.85f,4.6f},tg,mix(2.5f,3.5f,p),8};fo=mf;}break;
  case 6:{V tg=of+V{-.12f,-.26f,0};c={tg+V{-.4f,-.15f,4.f},tg,1.7f-.1f*p,18};fo=of;}break;
  case 7:{V tg=m.hip+V{.05f,.75f,0};c={tg+V{.5f,2.6f,3.6f},tg,2.5f+.3f*p,6,.05f*sinf(t)};fo=mf;}break;
  case 8:{V tg=of+V{-.08f,-.22f,0};c={tg+V{-.3f,.0f,3.8f},tg,1.55f-.14f*p,18};fo=of;}break;
  case 9:{V tg=m.hip+V{0,.7f,0};c={tg+V{-.6f,2.1f,5.2f},tg,2.6f+1.5f*p,4,-.08f};fo=mf;}break;
  case 10:{V tg=mix(of,oo.hand[0],.30f)+V{.04f,-.02f,0};c={tg+V{-.15f,.0f,3.6f},tg,1.5f-.16f*p,22};fo=of;}break;
  case 11:if(sky){V tg=m.hip+V{0,.85f,0};c={tg+V{.15f,-.9f,3.9f},tg,2.15f,12,.1f*sinf(t*5)};fo=mf;c.shake=.7f;}
          else{V tg{.12f,1.2f,.2f};c={tg+V{0,.25f,5.4f},tg,2.9f,10};fo=mf;c.shake=1.3f*bang+.4f*bell((t-LAND-.45f)/.07f);}break;
  case 12:{V tg=mf+V{.03f,-.10f,0};c={tg+V{.1f,.0f,3.6f},tg,1.6f-.12f*p,20};fo=mf;}break;
  default:{V tg=mix(of,oo.hand[0],.32f)+V{.02f,.02f,0};c={tg+V{-.12f,.0f,3.7f},tg,1.6f-.14f*sat(p),20};fo=of;}
 }
 look(*this,c,fo,t);keep=1.1f;bloom=.07f;vignette=home?.4f:.22f;grain=1.f;exposure=1+.7f*bell((t-ON-.02f)/.03f);
 if(getenv("DUMP")){FILE*f=fopen(getenv("DUMP"),"wb");int n=verts.size(),m=faces.size();fwrite(&n,4,1,f);fwrite(&m,4,1,f);for(auto&v:verts){float a[6]={v.p.x,v.p.y,v.p.z,v.col.x,v.col.y,v.col.z};fwrite(a,4,6,f);}for(auto&q:faces){int a[4]={q.a,q.b,q.c,q.m};fwrite(a,4,4,f);}V e=cam.eye;float c[13]={e.x,e.y,e.z,cam.axes.x.x,cam.axes.x.y,cam.axes.x.z,cam.axes.y.x,cam.axes.y.y,cam.axes.y.z,cam.axes.z.x,cam.axes.z.y,cam.axes.z.z,cam.focal/rw};fwrite(c,4,13,f);fclose(f);}
 raster<true>();raster<false>();resolve();finish();print();
}
int main(int c,char**v){Stage d('b',atoi(v[1]),atoi(v[2]));int st=c>5?atoi(v[5]):1;for(int i=0;i<atoi(v[4]);i++)d.run(min(NF-1,atoi(v[3])+i*st));return 0;}
