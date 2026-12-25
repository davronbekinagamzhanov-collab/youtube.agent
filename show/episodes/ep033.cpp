#include "../studio.hpp"
#include "../nib.hpp"
#include "../place_kitchen.hpp"
#include "../hero.hpp"
#include "../film.hpp"
#include "../lens.hpp"
const float FLIP=START[0]+DUR[0]*.80f;                 // toss
const float OFF =START[1]+DUR[1]*.90f;                 // gravity off
const float ON  =START[12]+DUR[12]+.28f;               // gravity back
const V STOVE{-1.62f,.94f,.62f},TABLE{.12f,.80f,-1.05f};
float fallOf(float t){float a=max(0.f,t-ON);return 7.5f*a*a;}
struct Item{int kind;V home;V vel;V spin;};
const vector<Item> ITEMS={
 {0,{-.18f,.92f,-1.0f},{-.05f,.155f,.16f},{.9f,.4f,.7f}},{0,{.02f,.92f,-.86f},{.03f,.205f,.13f},{-.6f,.9f,.3f}},{0,{.16f,.92f,-1.05f},{.075f,.13f,.19f},{.4f,-.8f,.9f}},
 {1,{.36f,.91f,-.92f},{.06f,.175f,.10f},{.5f,.7f,-.4f}},{1,{.5f,.91f,-1.12f},{.10f,.225f,.05f},{-.7f,.5f,.6f}},{1,{-.33f,.91f,-1.18f},{-.09f,.21f,.09f},{.6f,-.6f,.4f}},
 {2,{-.02f,.92f,-1.3f},{.0f,.24f,.02f},{.5f,.4f,.6f}},{3,{.62f,.93f,-.82f},{.07f,.145f,.12f},{.4f,.6f,-.5f}},{4,{.28f,.86f,-.72f},{-.03f,.19f,.15f},{.8f,.5f,1.0f}},
 {5,{-.9f,1.2f,-3.0f},{.02f,.10f,.10f},{.3f,.4f,.2f}},{5,{1.3f,1.2f,-3.0f},{-.02f,.12f,.12f},{-.3f,.3f,.3f}}};
void items(Stage& d,float t){
 using namespace kitchen;float a=max(0.f,min(t,ON)-OFF);
 for(size_t i=0;i<ITEMS.size();i++){auto&q=ITEMS[i];
  float e=a*a/(a+.8f);V p=q.home+q.vel*V{1.f,1.15f,.30f}*e;p.y=min(p.y,3.25f-.13f*(i%4))+.03f*wob(t,.2f,i)*sat(a);p.y=max(p.y-fallOf(t),q.home.y>.0f&&t>ON+.8f?.1f:.1f);
  V s=q.spin*(e*.9f);M B=ry(s.y)*rx(s.x)*rz(s.z);
  if(q.kind==0)egg(d,p,B);if(q.kind==1)tomato(d,p,B);if(q.kind==2)bowl(d,p,B,rgb(0x3fa7a0));if(q.kind==3)mug(d,p,B,rgb(0xffb63d));if(q.kind==4)spoon(d,p,B*rx(1.5f*(a<.01f)));
  if(q.kind==5)pot(d,p-B.y*.2f,B,.27f,i%2?copper:cream);}
 // milk leaves the bowl as wobbling balls
 if(a>0&&t<ON)for(int i=0;i<4;i++){float e=a*a/(a+.8f);V p=V{-.02f,.98f,-1.2f}+V{(i-1.5f)*.05f,.2f+.04f*i,.02f+.012f*i}*e;p.y=min(p.y,2.9f);blob(d,p,(.045f+.016f*i)*s(0,.6f,a),t+i,rgb(0xfffaf0));}
}
V cakePos(float t){ // the hero pancake
 if(t<FLIP)return{};float a=max(0.f,t-OFF);
 float y=t<OFF?1.62f+1.5f*(1-expf(-1.6f*(t-FLIP))):2.45f+.36f*a;y=min(y,3.60f+.02f*wob(t,.25f,1));
 float x=-1.15f+.40f*s(0,9,a),z=.95f-.30f*s(0,9,a);return{x,y,z};}
void set(Stage& d,float t){
 using namespace kitchen;room(d);
 d.box(GLAZE,STOVE-Y*.49f,{.46f,.45f,.44f},rgb(0xe9dcc0));d.box(METAL,STOVE-Y*.025f,{.48f,.028f,.46f},rgb(0x55525e));
 d.box(GLAZE,STOVE+V{0,-.52f,.445f},{.33f,.25f,.012f},rgb(0x2b2a35));d.bar(METAL,STOVE+V{-.3f,-.22f,.49f},STOVE+V{.3f,-.22f,.49f},.02f,custard);
 for(int i=-1;i<2;i++)d.solid(METAL,STOVE+V{i*.2f,-.11f,.44f},STOVE+V{i*.2f,-.11f,.48f},.045f,rgb(0xe03a2c),.04f,18);
 d.ring(METAL,STOVE+Y*.03f,rx(pi*.5f),.2f,.022f,rgb(0x22212a),32,8);d.solid(METAL,STOVE,STOVE+Y*.05f,.12f,rgb(0x22212a),.10f,24);
 d.box(WOOD,TABLE+Y*.0f,{.86f,.035f,.46f},rgb(0xb77046));for(int i:{-1,1})for(int j:{-1,1})d.bar(WOOD,TABLE+V{i*.76f,-.03f,j*.38f},TABLE+V{i*.76f,-.8f,j*.38f},.045f,wood,10);
 float w=s(OFF,OFF+.9f,t)*(t<ON?1:0);if(lineAt(t)==9)w=s(.56f,.66f,LP(9,t));flame(d,STOVE+Y*.06f,w,t);
}
int CUT;
void Stage::run(int fi){
 float t=(fi+.5f)/FPS;frame=fi;verts.clear();faces.clear();prints[0]=prints[1]={9,9,9};
 kitchen::cool=.55f*s(OFF,OFF+.25f,t)*(t<ON?1:0);
 ::set(*this,t);items(*this,t);
 int i=lineAt(t);float a=max(0.f,min(t,ON)-OFF),fl=fallOf(t);bool off=t>OFF&&t<ON;
 Pose m,o;
 // --- Mustafa
 float up=.64f*(1-expf(-a/2.2f));m.hip={-.55f,.99f+up,.5f};m.yaw=.12f;
 float dip=pulse(FLIP-.42f,FLIP-.12f,FLIP-.06f,FLIP+.05f,t),kick=pulse(FLIP-.06f,FLIP+.06f,FLIP+.4f,FLIP+.8f,t);
 V panP;M panB=rx(-.25f*kick)*rz(.05f);
 m.hip.y+=-.13f*dip+.04f*kick;m.squash=1-.07f*dip+.08f*kick;m.foot[0].y=m.foot[1].y=-.87f+.13f*dip-.04f*kick;
 V flail0{-.75f+.12f*wob(t,.7f,0),.65f+.28f*wob(t,.9f,1),.25f},flail1{.75f+.12f*wob(t,.6f,3),.6f+.3f*wob(t,.8f,4),.25f};
 bool holds=i<5;panP=m.hip+V{-.62f,.50f-.12f*dip+.30f*kick,.42f};
 if(holds){m.world[0]=true;m.handW[0]=panHandle(panP,panB);m.hand[1]={.5f,.1f,.25f};}
 V ck=cakePos(t);M cb=rx(2.f*pi*s(FLIP,FLIP+.8f,t)*(t<OFF)+.35f*a)*rz(.2f*sinf(a));
 if(t<FLIP){ck=panP+Y*.07f;cb=panB;}
 if(i==0){m.look=t<FLIP-.5f?V{.2f,2.2f,7}:ck;m.smile=.95f;m.brow=.6f;m.hp=-.12f*kick;}
 if(i==1){m.look=ck;m.smile=.6f;m.hp=-.35f;}
 if(i==2){m.look=ck;m.smile=1;m.brow=.9f;m.hp=-.42f;m.hand[1]={.62f,1.02f+.08f*wob(t,2,0),.3f};}
 if(i==3){m.look=ck;m.smile=.7f;m.hp=-.3f;}
 if(off){float k=s(0,1.5f,a);m.foot[0]=V{-.24f,-.80f,.05f}+V{.05f*wob(t,.5f,0),.10f*wob(t,.6f,1),.22f*wob(t,.55f,2)}*k;m.foot[1]=V{.24f,-.80f,.05f}+V{.05f*wob(t,.45f,3),.10f*wob(t,.5f,4),-.24f*wob(t,.5f,5)}*k;m.roll=.10f*wob(t,.16f,1)*k;m.pitch=.08f*wob(t,.2f,3)*k;}
 if(i==4){m.look=t<START[4]+DUR[4]*.4f?V{0,2.4f,7}:m.hip+V{.1f,-1.5f,.9f};m.brow=1;m.worry=.8f;m.smile=0;m.eyes=1.12f;m.hand[1]=flail1;m.roll+=.16f*wob(t,.5f,0);m.hp=.12f*s(.35f,.5f,LP(4,t));}
 if(i>=5&&t<ON){m.hand[0]=flail0;m.hand[1]=flail1;m.smile=0;m.worry=.7f;m.brow=.8f;}
 if(i==6){ // swims in the air and stays in place
  float c=frac(LT(6,t)*1.35f),st=s(0,.45f,c)*(1-s(.55f,1,c));
  m.pitch=1.02f;m.hp=-.92f;m.hip.y+=-.12f+.05f*sinf(t*7);m.look={0,2.1f,7};m.worry=.1f;m.smile=.3f;m.brow=.2f;m.eyes=.8f;m.roll=.1f*sinf(t*4);
  for(int k=0;k<2;k++){float j=k?1:-1;m.hand[k]={j*(.25f+.72f*st),1.25f-.75f*st,.25f+.10f*st};m.foot[k]={j*(.16f+.22f*st),-.82f,.05f+.24f*sinf(t*15+k*pi)};}}
 if(i==8){m.hip={-.80f,2.65f,.12f};m.roll=pi+.12f*wob(t,.3f,0);m.look=STOVE+Y*.35f;m.eyes=1.15f;m.yaw=-.35f;m.hy=-.2f;m.hand[0]={-.5f,1.0f,.5f};m.hand[1]={.52f,1.05f,.45f};}
 if(i==5||i==7||i==11||i==3)m.hand[1]={.50f,.0f,.25f};
 if(i==10){m.hand[0]={-.42f,.95f+.05f*wob(t,3,0),.55f};m.hand[1]={.42f,.95f+.05f*wob(t,3,2),.55f};m.look={0,2.4f,7};m.worry=1;}
 if(i>=11){m.look=ck+Y*.2f;m.hp=-.5f;m.worry=1;}
 if(i==12){m.eyes=1.12f;m.smile=.15f;}
 if(t>ON){float g=t-ON;m.hip.y=max(.99f+up-fl,.42f);float sit=m.hip.y<.6f?1:0;
  m.hand[0]={-.8f,.2f+.9f*(1-sit),.3f};m.hand[1]={.8f,.2f+.9f*(1-sit),.3f};
  if(sit>0){m.foot[0]={-.35f,-.30f,.82f};m.foot[1]={.35f,-.30f,.82f};m.pitch=-.14f;m.hand[0]={-.62f,-.32f,.25f};m.hand[1]={.62f,-.32f,.25f};}
  if(i==13){m.look={0,1.6f,7};m.smile=.75f;m.worry=.1f;m.eyes=.62f;m.brow=0;m.hp=.05f;float u=s(.35f,.6f,LP(13,t));m.hand[1]=mix(m.hand[1],V{.50f,.72f,.55f},u);}
  m.squash=1-.28f*bell((g-.56f)/.06f)+.10f*bell((g-.70f)/.06f);}
 // --- Omar: never surprised
 float ou=.52f*(1-expf(-a/3.f));o.hip={.72f,.99f+ou,.35f};o.yaw=-.18f;o.smile=.45f;o.eyes=.86f;o.look={0,2.1f,7};
 if(off){float k=s(.3f,2.f,a);o.foot[0]=mix(V{-.2f,-.87f,.05f},V{-.05f,-.42f,.62f},k);o.foot[1]=mix(V{.2f,-.87f,.05f},V{.30f,-.50f,.50f},k);o.roll=.07f*wob(t,.12f,2);o.pitch=-.12f*k;}
 if(t>ON)o.hip.y=max(.99f+ou-fl,.99f);
 o.hand[0]={-.40f,.42f,.52f};o.hand[1]={.46f,.05f,.3f};
 M rb=ry(-.1f)*rx(-.45f);float press=pulse(OFF-.12f,OFF-.02f,OFF+.15f,OFF+.3f,t)+pulse(ON-.10f,ON-.01f,ON+.2f,ON+.4f,t);
 if(i==1){o.hand[0]={-.18f,.62f,.62f};o.hand[1]=mix(V{.38f,.70f,.62f},V{-.02f,.80f,.72f},s(OFF-.45f,OFF-.05f,t));o.look=t>OFF-.5f&&t<OFF?o.hip+V{-.1f,.7f,.8f}:V{0,2.1f,7};o.brow=.3f;}
 if(i==3){o.brow=.35f;o.look=LP(3,t)>.55f?m.hip+Y:V{0,2.1f,7};o.hand[1]={.55f,.75f,.45f};}
 if(i==5){o.hand[1]={.55f,.62f+.1f*wob(t,1,0),.5f};}
 if(i==7){o.look=LP(7,t)>.62f?STOVE+Y*.4f:V{0,2.1f,7};o.hand[1]=LP(7,t)>.6f?V{-.10f,.55f,.85f}:V{.55f,.6f,.45f};o.hy=-.3f*s(.55f,.7f,LP(7,t));}
 if(i==11){o.hand[0]={-.18f,.62f,.62f};o.hand[1]={-.02f,.84f,.74f};o.smile=.8f;o.eyes=.72f;o.brow=.5f;}
 if(i==14){float u=s(0,.25f,LP(14,t));o.hand[0]=mix(V{-.30f,.45f,.5f},V{-.30f,.72f,.80f},u);o.hand[1]={.5f,.3f,.45f};o.smile=.9f;o.brow=.5f;o.yaw=-.05f;}
 talk(m,0,t,fi);talk(o,1,t,fi);
 m.eyes*=blink(t,.4f);o.eyes*=blink(t,1.7f);
 // pancake after the fall lands on his head
 bool showM=true,showO=true;
 Out om=actor(*this,MUSTAFA,m);
 if(t>ON){V hd=om.face+om.head*V{0,.60f,.05f};float land=ON+.56f,k=1;
  if(t<land+.08f){ck.y=max(ck.y-fallOf(t)*.86f,hd.y);k=1;}else{ck=hd;cb=om.head;k=1-.35f*bell((t-land-.12f)/.07f);}
  size_t n0=verts.size();kitchen::cake(*this,1,ck,cb,k*1.1f,t>land+.08f?-.16f:.05f,0);for(size_t q=n0;q<verts.size();q++)verts[q].p=ck+(verts[q].p-ck)*1.45f;
 }else kitchen::cake(*this,1,ck,cb,1.1f,.05f*sinf(t*3),0);
 Out oo=actor(*this,OMAR,o);
 M rm=oo.body*rb;remote(*this,oo.hand[0]+rm*V{0,.10f,.05f},rm,sat(press));
 if(!holds){float e=max(0.f,min(t,ON)-START[5]);V p{-1.25f,1.95f+.12f*e,.35f};p.y=min(p.y,2.9f);p.y=max(p.y-fl,.12f);M B=t>ON+.5f?rz(.1f):rz(.35f*e)*rx(.25f*e);::pan(*this,p,B);}
 else ::pan(*this,panP,panB);
 // --- camera
 float p=LP(i,t),L=LT(i,t);Shot c;V fo;
 V mf=om.face,of=oo.face;kitchen::flameI*=(i==8||i==9)?1.f:.35f;
 key={1.2f,1.0f,.78f};edge={1.2f,.72f,.4f};sky=rgb(0x9fc0d6);ground=rgb(0xe28158);ambient=.40f;fill=.24f;
 switch(i){
  case 0:{float k=s(0,1,p);V tg=mix(V{-.75f,1.72f,.5f},V{-.80f,1.98f,.5f},s(.7f,.95f,p));c={tg+mix(V{-.55f,.10f,4.4f},V{-.35f,-.55f,4.0f},k),tg,mix(2.05f,1.95f,k),20};fo=mf;}break;
  case 1:{V tg=mix(V{of.x-.02f,1.92f,.4f},V{of.x-.12f,1.80f,.6f},s(.55f,.95f,p));c={tg+V{-.35f,.05f,3.9f},tg,mix(1.55f,1.18f,s(.5f,.95f,p)),24};fo=t>OFF-.4f?oo.hand[0]:of;c.shake=t>OFF?expf(-(t-OFF)*7):0;}break;
  case 2:{V tg=mix(mf,ck,.55f)+Y*.05f;c={V{-.35f+.12f*p,1.05f,3.1f},tg,2.05f,18,.06f};fo=mf;}break;
  case 3:if(p<.56f){V tg=of+V{-.05f,-.28f,0};c={tg+V{-.45f,.0f,4.f},tg,1.72f-.12f*p,24};fo=of;}
         else{float q=(p-.56f)/.44f;V tg{-.55f,m.hip.y-.98f+.02f,.55f};c={tg+V{.45f,.05f,3.2f},tg,1.25f+.15f*q,20};fo=tg;}break;
  case 4:{V tg=mf+V{.12f,-.42f,0};c={tg+V{.25f,-.45f,4.6f},tg,mix(2.0f,2.5f,s(0,1,p)),18,.05f*sinf(t*2)};fo=mf;c.shake=.15f;}break;
  case 5:if(p<.52f){V tg{-.55f,m.hip.y-1.02f,.55f};c={tg+V{-.5f,-.12f,3.3f},tg,1.5f,20};fo=tg;}
         else{V tg=of+V{-.05f,-.30f,0};c={tg+V{-.35f,.1f,4.f},tg,1.66f-.08f*p,24};fo=of;}break;
  case 6:{V tg=mf+V{0,-.12f,-.1f};c={tg+V{.55f,.12f,4.4f},tg,2.35f-.1f*p,16,.04f};fo=mf;}break;
  case 7:{float q=s(.66f,.86f,p);V tg=mix(of+V{-.08f,-.28f,0},STOVE+V{0,.35f,0},q);c={tg+mix(V{-.35f,.1f,4.f},V{.1f,.2f,3.4f},q),tg,mix(1.66f,1.5f,q),24};fo=tg;}break;
  case 8:{V tg=mix(STOVE+Y*.36f,mf,.50f)+V{.0f,.02f,0};c={V{-1.25f,1.55f,3.6f},tg,1.62f-.16f*p,16,-.05f};fo=mix(mf,STOVE,.5f);}break;
  case 9:{float r=s(.50f,.68f,p);V b=STOVE+Y*.06f;/* same burner, before and after */
     V tg=STOVE+V{.02f,.42f,0};c={tg+V{.3f-.6f*p,.18f,3.0f},tg,1.22f-.18f*p,26};fo=STOVE+Y*.3f;(void)r;(void)b;}break;
  case 10:{V tg=mf+V{.0f,-.10f,0};c={tg+V{.1f,-.1f,3.4f},tg,1.35f-.15f*p,24,.07f*sinf(t*3)};fo=mf;c.shake=.25f;}break;
  case 11:if(p<.56f){V tg=of+V{-.10f,-.22f,.1f};c={tg+V{-.3f,-.1f,3.6f},tg,1.42f-.12f*p,24};fo=of;}
          else{V tg{-.55f,2.95f,.4f};c={V{-.25f,1.75f,3.6f},tg,2.3f,14,.04f};fo=ck;}break;
  case 12:if(t<ON){V tg=mf+V{0,.02f,0};c={tg+V{.05f,-.25f,3.2f},tg,1.22f-.1f*p,24};fo=mf;}
          else{V tg{-.35f,1.25f,.4f};c={V{-.1f,1.5f,5.2f},tg,2.7f,14};fo=tg;c.shake=1.2f*bell((t-ON-.58f)/.09f)+.5f*bell((t-ON-.75f)/.12f);}break;
  case 13:{V tg=mf+V{.02f,-.12f,0};c={tg+V{.12f,.0f,3.6f},tg,1.62f-.14f*p,20};fo=mf;}break;
  default:{V tg=mix(of,oo.hand[0],.42f)+V{.04f,.02f,0};c={tg+V{-.12f,.0f,3.8f},tg,1.62f-.16f*sat(p),20};fo=of;}
 }
 if(i==9){}
 look(*this,c,fo,t);(void)L;(void)showM;(void)showO;
 sun({-.75f,1.05f,.75f},{-.3f,1.6f,0},7.2f);
 keep=(i==9||i==8)?.8f:1.1f;softness=.12f;bloom=.08f;vignette=.42f;grain=1.1f;
 exposure=1+.9f*bell((t-OFF-.03f)/.035f)+.6f*bell((t-ON-.02f)/.03f);
 raster<true>();raster<false>();resolve();finish();print();
}
int main(int c,char**v){ // w h first count [step]
 Stage d('b',atoi(v[1]),atoi(v[2]));int st=c>5?atoi(v[5]):1;for(int i=0;i<atoi(v[4]);i++)d.run(min(NF-1,atoi(v[3])+i*st));return 0;}
