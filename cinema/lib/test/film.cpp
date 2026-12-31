// the catalogue: line i = one shelf of the library. blend.sh lib/test 360 "20 50 80 ..." 10   (frame = line*30+20)
#include "../lib.hpp"
void scene(Film& f){Stage& d=f.d;float t=f.t,p=f.p,L=f.L;f.m.hip={-.75f,.99f,.4f};f.o.hip={.75f,.99f,.4f};f.m.yaw=.25f;f.o.yaw=-.25f;camPush(f,{0,2.2f,0},{0,1.5f,6.2f},{0,1.4f,5.6f});
 auto street=[&]{nightTown(d,t,0);};
 switch(f.i){
 case 0:light("night");street();smoke({.2f,0,-2.6f},6,1.7f,t+3);feel(f.m,"fear");panic(f.m,t);break;
 case 1:light("fire");street();fire({-1.6f,0,-1.6f},3.2f,1.f,t,1,1);fire({1.5f,0,-2.6f},3.6f,1.1f,t,1,2);smoke({1.5f,2.6f,-2.7f},6,1.9f,t+4,1,{.13f,.11f,.11f});embers(d,{0,0,-1},{2.5f,5,2},t);feel(f.m,"shock");hold(f.m);f.O_=false;f.m.hip={0,.99f,.4f};break;
 case 2:light("storm");street();ground(d,WET,rgb(0x2c2f36),16,.03f);rain(d,t);lightning(d,{.6f,11,-8},{-.3f,.1f,-5.5f},3);feel(f.m,"fear");f.m.look={0,5,-8};f.m.yaw=2.6f;break;
 case 3:light("sunset");ground(d,SAND,rgb(0xd9b27c),40);f.M_=f.O_=false;explosion({0,1.7f,-3},2.4f,.30f);debris(d,{0,.6f,-4},.35f,60,9);dust({0,.5f,-4},{4.5f,.9f,2},t,1);sparks(d,{0,1,-4},.22f,160,11);feel(f.o,"calm");break;
 case 4:light("day");f.M_=f.O_=false;sheet(d,{0,.3f,-8},40,30,.10f,t);splash(d,{0,.3f,-1},.38f,1.3f);camPush(f,{0,1.4f,-1},{0,1.6f,5},{0,1.6f,5},1.1f);break;
 case 5:light("room");kitchenRoom(d);beam({-2.4f,4.2f,-3.4f},{.6f,0,.8f},1.1f,t,1,{1,.8f,.5f});steam({1.6f,1.1f,-3.2f},1.6f,.35f,t);feel(f.m,"happy");break;
 case 6:light("night");ground(d,STONE,rgb(0x77706c),30);cracks(d,{0,0,0},3.6f,.95f);f.m.hip={-1.1f,.99f,-.4f};feel(f.m,"fear");dust({0,.2f,-1.5f},{4,.5f,1.5f},t,.5f);camPush(f,{0,1.0f,-.3f},{0,3.2f,5.2f},{0,3.2f,5.2f},1.f);break;
 case 7:{light("room");kitchenRoom(d);f.M_=f.O_=false;int k=0;V w[]={rgb(0xbfe8ea),rgb(0x34373f),rgb(0x8d8580),rgb(0xa9dcf0),rgb(0x6b3a22),rgb(0xffffff),rgb(0xd9b27c),rgb(0x9aa0aa),rgb(0x146080),rgb(0xf6fbff),rgb(0x2a2422),rgb(0xfff0c0),rgb(0xd0d4dc),rgb(0x7a5638)};
  ground(d,WOOD,rgb(0x6b4630),12,.02f);for(int m=30;m<44;m++,k++)d.ell(m,V{(k%4-1.5f)*.95f,.45f+(k/4)*.95f,-.6f*(k/4)},gray(.41f),w[k],{},40,m==STONE||m==ICE||m==LAVAROCK?.12f:0);camPush(f,{0,1.9f,-.5f},{0,2.1f,6},{0,2.1f,6},.80f);}break;
 case 8:light("room");kitchenRoom(d);shards(d,{0,1.8f,-.6f},.28f,90,5);feel(f.m,"shock");tumble(f.m,{-.9f,1.2f,.2f},{-.8f,3,0},.3f);break;
 case 9:{light("night");ground(d,WET,rgb(0x2c2f36));const char*e[]={"happy","fear","shock","sad","angry","think"};for(int k=0;k<6;k++){Pose a;a.hip={(k%3-1)*1.15f,.99f+(k/3)*1.55f,-(k/3)*1.6f};a.look={0,2,6};feel(a,e[k]);if(k==1)hold(a);if(k==5)a.look={-2,4,3};actor(d,k%2?OMAR:MUSTAFA,a);}f.M_=f.O_=false;camPush(f,{0,2.6f,0},{0,2.3f,6.5f},{0,2.3f,6.5f},.62f);}break;
 case 10:{light("sunset");ground(d,SAND,rgb(0xd9b27c),40);Pose a;a.hip={-1.5f,.99f,0};a.yaw=1.2f;run(a,.13f);actor(d,MUSTAFA,a);Pose b;tumble(b,{0,1.4f,-.6f},{.2f,3,0},.22f);feel(b,"fear");actor(d,MUSTAFA,b);Pose c;lie(c,{1.1f,0,.6f});c.yaw=.5f;feel(c,"sad");actor(d,OMAR,c);f.M_=f.O_=false;camPush(f,{0,1.5f,0},{0,1.7f,6.4f},{0,1.7f,6.4f},.85f);}break;
 case 11:light("sunset");street();ground(d,WET,rgb(0x4a3c38),16,.03f);mist({0,.5f,-4},{3,.6f,3},t,1.2f,{1,.7f,.5f});feel(f.m,"happy");break;
 case 12:light("night");street();f.m.hip={-.6f,.99f,0};walk(f.m,t);feel(f.m,"happy");f.O_=false;camOrbit(f,{-.6f,1.4f,0},4.5f,.4f,.9f,.2f);break;
 case 13:light("day");street();f.m.look={0,2,6};feel(f.m,"fear");camClose(f);break;
 case 14:light("day");street();camPov(f,{0,1.75f,3},{0,2.4f,-6});break;
 case 15:light("sunset");street();camFly(f,{{0,2,7},{.3f,1.9f,2},{0,3.5f,-5},{0,6,-12}},{{0,2,0},{0,2.5f,-5},{0,4,-12},{0,7,-30}});break;
 case 16:light("day");beach(d,t);{Sea S{2.f,-5.f,-.4f};sea(d,S,t);}umbrella(d,{1.6f,0,-.4f},{});jump(f.o,.5f);break;
 case 17:light("sunset");mountain(d,t,0,true);shrug(f.m,1);point(f.o,0,{-.4f,.6f,.5f});break;
 case 18:light("room");kitchenRoom(d);steam({.0f,1.0f,-.6f},2.4f,.6f,t+3,1.6f);camPush(f,{0,1.9f,0},{0,1.6f,5},{0,1.6f,5});break;
 case 19:light("day");ground(d,STONE,rgb(0x8a8480));d.box(CLOTH,{-1.4f,1.2f,-1},{.5f,.7f,.1f},rgb(0xc4502e),ry(.3f));d.box(LEATHER,{0,1.2f,-1},{.5f,.7f,.1f},rgb(0x6b3a22),ry(.3f));d.box(ICE,{1.4f,1.2f,-1},{.5f,.7f,.3f},rgb(0xa9dcf0),ry(.3f));f.M_=f.O_=false;break;
 }}
