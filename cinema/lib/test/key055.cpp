// key055.cpp: first frame of ep055 "He Robbed Every Kid on the Beach"
#include "../lib.hpp"
void scene(Film& f){Stage& d=f.d;eyeK=.85f;light("day");G.key=6.5f;G.keyD=norm(V{-.7f,.62f,.42f});G.front=170;G.expo=.50f;G.clouds=.42f;G.cloudC=gray(2.2f);G.zen={.05f,.20f,.80f};G.mid={.14f,.42f,1.02f};G.fog=.0035f;G.fogC={.62f,.82f,1};G.env=0;
 beachWorld(d,f.t,.35f);
 parasol(d,{-3.1f,0,-4.2f},0);parasol(d,{2.9f,0,-4.8f},3,1.3f,2.6f,-.10f);parasol(d,{-5.6f,0,-7},1);parasol(d,{5.6f,0,-7.4f},6);parasol(d,{.3f,0,-8.2f},4,1.2f,2.4f);
 towel(d,{-3.3f,.05f,-3.5f},2,.3f);towel(d,{3.0f,.05f,-4.0f},5,-.25f);sandCastle(d,{-.95f,0,1.25f},.62f);bucket(d,{-.35f,0,1.75f},1);beachBall(d,{.42f,.20f,1.75f},.21f,.6f);
 palm(d,{-4.6f,0,-5.2f},5.0f,1.3f,1,f.t);palm(d,{4.7f,0,-5.6f},5.4f,-1.2f,3,f.t);rowBoat(d,{-1.6f,-.25f,-13},rz(.3f)*ry(.7f));
 crew(d,{-3.6f,0,-3.3f},0,.8f,"shock",{0,2,0});crew(d,{3.5f,0,-3.6f},1,-.7f,"angry",{0,2,0});crew(d,{-5.1f,0,-6.1f},2,.6f,"shock",{0,2,0});crew(d,{4.9f,0,-6.2f},0,-.5f,"fear",{0,2,0});crew(d,{.9f,0,-7.2f},1,0,"shock",{0,2,0});
 dust({.05f,.02f,-.3f},{.9f,.25f,.5f},f.t,.5f,{.85f,.68f,.45f});f.roll=-.045f;camPush(f,{.34f,1.50f,0},{.05f,1.30f,4.7f},{.05f,1.30f,4.7f},.72f);
 f.o.hip={-.28f,1.0f,.25f};run(f.o,.34f,.9f);f.o.yaw=.30f;f.o.pitch=.10f;f.o.roll=.05f;f.o.hand[1]={.46f,1.20f,.95f};f.o.hand[0]={-.62f,.42f,.40f};feel(f.o,"fear");f.o.mouth=.25f;f.o.look=f.ey;
 f.m.hip={1.62f,1.0f,-2.1f};run(f.m,.16f);f.m.yaw=-.55f;f.m.hand[0]={-.75f,1.05f,.35f};f.m.hand[1]={.70f,1.2f,.2f};feel(f.m,"shock");f.m.look={-.3f,2.1f,.3f};
 f.after=[&f,&d]{iceCone(d,f.oo.hand[1]-Y*.10f,V{.10f,1,.05f},4,1.15f,3);iceCone(d,f.oo.hand[0]-Y*.08f+X*.02f,V{-.35f,1,.15f},1,.9f,2);iceCone(d,f.oo.hand[0]-Y*.05f+X*.12f,V{.25f,1,.25f},7,.9f,2);swimRing(d,f.oo.hand[0]+V{-.12f,-.25f,-.20f},ry(.5f)*rx(.2f),3,.30f);
  Pose a;a.yaw=-.55f;a.hp=-.25f;a.hand[0]={-.55f,1.15f,.55f};a.hand[1]={.62f,.95f,.35f};a.foot[0]={-.2f,-.80f,.0f};a.look=f.oo.hand[1]+Y*.3f;feel(a,"sad");a.mouth=.8f;Out o=kid(d,{1.02f,0,1.15f},KIDS[0],a,.60f,true);tears(d,o);
  Pose b;b.yaw=.8f;b.hand[0]={-.6f,1.0f,.3f};b.hand[1]={.5f,.95f,.3f};b.look=f.oo.face;feel(b,"angry");b.mouth=.5f;kid(d,{-1.55f,0,-1.7f},KIDS[1],b,.58f);
  Pose c;c.yaw=-.3f;c.hand[0]={-.5f,1.1f,.3f};c.look=f.oo.face;feel(c,"sad");kid(d,{.55f,0,-3.3f},KIDS[2],c,.62f);};
 }
