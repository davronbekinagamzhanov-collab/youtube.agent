// body.cpp: the same poses with old and new bodies. Scene N, even = old, odd = new
#include "../lib.hpp"
void scene(Film& f){Stage& d=f.d;slim=f.i%2;eyeK=.85f;light("day");G.front=150;G.key=7;G.keyD=norm(V{-.75f,.55f,.35f});G.expo=.55f;G.fog=.002f;G.clouds=.5f;ground(d,MATTE,rgb(0xf0c987),60);d.grid(OCEAN,90,60,[&](float u,float v){V q{(u-.5f)*90,.05f+.05f*sinf(u*90+v*30),-5-v*70};return Vertex{q,rgb(0x1d8fb0),q};});
 auto cone=[&](V p,V up){d.solid(MATTE,p,p+up*.30f,.02f,rgb(0xd99a4e),.10f,20);d.ell(MATTE,p+up*.36f,gray(.125f),rgb(0xff9fbe),{},20);};
 switch(f.i/2){
 case 0:f.m.hip={.55f,1.02f,-.9f};run(f.m,.16f);f.m.yaw=-.75f;f.m.pitch=.28f;f.m.hand[0]={-.55f,.75f,.75f};f.m.hand[1]={.60f,.95f,.55f};feel(f.m,"angry");f.m.mouth=.75f;f.m.look={-2,1.8f,4};
        f.o.hip={-.75f,1.0f,.5f};run(f.o,.34f);f.o.yaw=-.65f;f.o.pitch=.24f;f.o.hand[0]={-.72f,.98f,.25f};f.o.hand[1]={.52f,.52f,.55f};feel(f.o,"fear");f.o.look={2,1.8f,6};f.after=[&f,cone]{for(int k=0;k<2;k++)cone(f.oo.hand[k]-Y*.08f,norm(Y+X*(k?.25f:-.25f)));};f.roll=.05f;camPush(f,{-.30f,1.38f,0},{-.50f,.62f,4.5f},{-.50f,.62f,4.5f},.90f);break;
 default:f.O_=false;f.m.hip={0,1.0f,0};f.m.hand[0]={-.78f,1.15f,.25f};f.m.hand[1]={.80f,1.02f,.25f};f.m.foot[0]={-.42f,-.86f,.1f};f.m.foot[1]={.38f,-.84f,-.1f};f.m.roll=.06f;feel(f.m,"shock");f.m.look={0,2,7};camPush(f,{0,1.42f,0},{0,.80f,4.2f},{0,.80f,4.2f},.86f);}
}
