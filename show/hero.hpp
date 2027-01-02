#pragma once
// Reusable actor: every pose value is a plain number, so an episode only writes numbers over time.
struct Look{V shirt,sleeve,pants,shoes,hair,skin;bool omar;int hat=0;V hatC{};};
const Look MUSTAFA{rgb(0xe03a2c),rgb(0xb3281f),rgb(0x2d4470),rgb(0xf4efe4),rgb(0x1d1719),rgb(0xd58358),false};
const Look TOWN[3]={{rgb(0xf0b13c),rgb(0xc4862a),rgb(0x4b5a44),rgb(0x5a3a2a),rgb(0x8a4a24),rgb(0xe8b08a),false,1,rgb(0xb5653a)},{rgb(0x7a5bb8),rgb(0x5b4193),rgb(0x37404f),rgb(0xe9e2d2),rgb(0x2a2024),rgb(0x9a6242),false,2,rgb(0xe9e2d2)},{rgb(0x5f9e58),rgb(0x44773f),rgb(0x6b5a48),rgb(0x3a2d28),rgb(0xb9b2aa),rgb(0xdba07a),true,1,rgb(0x3f5a52)}};
const Look OMAR{rgb(0x17908c),rgb(0x0f6a6b),rgb(0x3b3344),rgb(0x6b3b2a),rgb(0x33272a),rgb(0xc98058),true};
struct Pose{
 V hip{0,.99f,0};float yaw=0,pitch=0,roll=0;      // body
 float hy=0,hp=0,hr=0;                            // head relative to body
 V look{0,1.9f,6};                                // eyes target, world
 V hand[2]={{-.52f,-.08f,.22f},{.52f,-.08f,.22f}};// body space offset from hip
 V foot[2]={{-.2f,-.87f,.05f},{.2f,-.87f,.05f}};  // body space offset from hip
 float mouth=0,wide=0,smile=.2f,eyes=1,brow=0,worry=0,squash=1,teeth=1;
 V handW[2];bool world[2]={false,false};          // hands pinned to the world
};
inline float slim=0; // 0: old round bodies (ep049-052), 1: clear silhouette (from ep055): thin limbs, tapered torso, big hands, calm hair
inline float eyeK=1; // episodes may ask for smaller eyes
float s_band(float y){return s(.0f,.02f,y)*s(.13f,.11f,y)+s(-.06f,-.045f,y)*s(-.015f,-.03f,y);}
struct Out{V hand[2],face;M body,head,palm[2];};
Out actor(Stage& d,const Look& L,const Pose& a){
 using namespace kitchen;Out o;
 M R=ry(a.yaw)*rx(a.pitch)*rz(a.roll);V hip=a.hip;o.body=R;
 auto P=[&](float x,float y,float z){return hip+R*V{x,y,z};};
 int st=d.verts.size();
 auto S_=[&](float old,float now){return mix(old,now,slim);};float tp=S_(.10f,.20f);
 // torso: pear shape with a hem and a collar
 d.globe(CLOTH,44,60,[&](V q,float u,float v){
   float belly=S_(1-.17f*q.y+.05f*bell((q.y+.45f)*3),1+.16f*q.y);
   V l{S_(.372f,.285f)*q.x*belly,max(.5f*q.y,-.30f),S_(.268f,.205f)*q.z*belly};l+=V{0,0,.012f*sinf(q.y*17+q.x*3)*sat(-q.y)};
   V c=L.shirt;if(!L.omar){float k=s_band(l.y);c=mix(c,rgb(0xfff2dc),k);}return Vertex{P(0,.345f,0)+R*l,c,l};});
 d.ring(CLOTH,P(0,.80f,.0f),R*rx(pi*.5f),S_(.158f,.118f),S_(.045f,.034f),L.sleeve,30,9);
 d.globe(CLOTH,30,18,[&](V q,float u,float v){V l{S_(.335f,.232f)*q.x,.21f*q.y,S_(.262f,.19f)*q.z};return Vertex{P(0,-.02f,0)+R*l,L.pants,l};});
 d.grid(CLOTH,44,9,[&](float u,float v){float c=cosf(u*tau),n=sinf(u*tau),q=.034f*cosf(v*tau);return Vertex{P((S_(.318f,.232f)+q)*c,.05f+.045f*sinf(v*tau),(S_(.238f,.178f)+q)*n),L.sleeve,{c,v,n}};},true,true);
 if(L.omar){for(int i=0;i<3;i++)d.ell(METAL,P(0,.62f-.2f*i,S_(.262f,.212f)-.012f*i),{.024f,.024f,.014f},rgb(0xffd27a),R,12);}
 d.bar(SKIN,P(0,.70f,0),P(0,.95f,.01f),S_(.125f,.082f),L.skin,20);
 for(int k=0;k<2;k++){
   int j=k?1:-1;
   V ankle=P(a.foot[k].x,a.foot[k].y,a.foot[k].z),seat=P(S_(.165f,.118f)*j,-.02f,0);
   V dir=ankle-seat;if(len(dir)>1.0f)ankle=seat+norm(dir)*1.0f;
   V knee=knuckle(seat,ankle,.52f,.5f,R*V{.32f*j,.1f,1.f});
   d.ell(CLOTH,seat,mix(V{.2f,.19f,.2f},gray(.118f),slim),L.pants,R,18);
   d.bar(CLOTH,seat,knee,S_(.178f,.108f),L.pants,18,S_(.142f,.084f));d.ell(CLOTH,knee,gray(S_(.146f,.085f)),L.pants,R,16);
   d.bar(CLOTH,knee,ankle,S_(.139f,.084f),L.pants,18,S_(.098f,.064f));
   d.ring(CLOTH,ankle+norm(knee-ankle)*.045f,orient(knee-ankle),S_(.098f,.066f),S_(.03f,.02f),L.pants*.85f,20,7);
   M S=orient(R*V{.12f*j,0,1},norm(knee-ankle)*.7f+R.y*.6f);
   d.ell(MATTE,ankle+S*V{0,-.02f,.085f},{.128f,.105f,.235f},L.shoes,S,20);
   d.ell(MATTE,ankle+S*V{0,-.088f,.09f},{.138f,.042f,.25f},L.omar?ink:rgb(0xe03a2c),S,20);
   for(int i=0;i<3;i++)d.bar(CLOTH,ankle+S*V{-.06f,.075f-.012f*i,.10f+i*.045f},ankle+S*V{.06f,.075f-.012f*i,.10f+i*.045f},.011f,L.omar?custard:rgb(0x2d4470),7);
 }
 for(int k=0;k<2;k++){
   int j=k?1:-1;
   V sh=P(S_(.315f,.275f)*j,S_(.655f,.69f),.01f),h=a.world[k]?a.handW[k]:P(a.hand[k].x,a.hand[k].y-.0f,a.hand[k].z);
   V dd=h-sh;if(len(dd)>1.07f)h=sh+norm(dd)*1.07f;
   V elbow=knuckle(sh,h,.55f,.54f,R*V{j*.75f,-.62f,-.35f});V u=norm(h-elbow);
   d.ell(CLOTH,sh,mix(V{.172f,.168f,.158f},gray(.096f),slim),L.shirt,R,18);
   d.bar(CLOTH,sh,elbow,S_(.156f,.088f),L.shirt,18,S_(.13f,.070f));d.ell(CLOTH,elbow,gray(S_(.13f,.071f)),L.shirt,R,16);
   d.bar(CLOTH,elbow,h-u*.1f,S_(.128f,.070f),L.shirt,18,S_(.094f,.058f));
   d.ring(CLOTH,h-u*.1f,orient(u),S_(.088f,.062f),S_(.03f,.02f),L.sleeve,20,8);
   M B=orient(u,R*V{0,0,1});B=M{B.x*float(1),B.y,B.z};o.palm[k]=B;o.hand[k]=h+u*.05f;size_t h0=d.verts.size();
   d.ell(SKIN,h+u*.03f,{.092f,.066f,.105f},L.skin,B,18);
   for(int i=0;i<4;i++){float t=(i-1.5f);
     V r=h+B*V{t*.043f,0,.105f},m=r+B*V{t*.008f,.012f,.068f-.008f*abs(t)};
     d.bar(SKIN,r,m,.027f,L.skin,10,.024f);d.ell(SKIN,m,gray(.026f),L.skin,B,10);}
   V tb=h+B*V{-.08f*j,.012f,.02f};d.bar(SKIN,tb,tb+B*V{-.05f*j,.02f,.065f},.031f,L.skin,10,.026f);d.ell(SKIN,tb+B*V{-.05f*j,.02f,.065f},gray(.028f),L.skin,B,10);
   {float q=S_(1,1.18f);if(q!=1)for(size_t i=h0;i<d.verts.size();i++)d.verts[i].p=h+(d.verts[i].p-h)*q;}
 }
 // ---- head
 M B=R*ry(a.hy)*rz(a.hr)*rx(a.hp);V p=P(0,1.2f,.02f);o.face=p;o.head=B;
 int hs=d.verts.size();
 auto H=[&](float x,float y,float z){return p+B*V{x,y,z};};
 float jaw=a.mouth;
 d.globe(SKIN,52,34,[&](V q,float u,float v){
   float cheek=bell((q.y+.28f)*4.2f);
   V l{.452f*(1+tp*q.y+.05f*cheek)*q.x,.47f*q.y-.07f*jaw*sat(-q.y-.2f),.41f*q.z+.045f*sq(q.y)+.02f*cheek};
   float bl=s(.17f,.03f,sq(abs(q.x)-.6f)+sq(q.y+.27f))*sat(q.z*2);
   return Vertex{p+B*l,mix(L.skin,flush,.38f*bl),l};});
 // hair
 d.globe(HAIR,46,26,[&](V q,float u,float v){
   float front=s(-.1f,.75f,q.z),line=.18f+.42f*front;  // hair line
   float lift=s(line-.16f,line+.10f,q.y);
   V l{.452f*q.x,.47f*q.y,.41f*q.z-.012f};
   float r=mix(.93f,1.10f+(L.omar?0.f:.035f)*sinf(q.x*15+q.z*9),lift);if(q.z<.15f&&q.y>-.42f)r=max(r,1.07f);
   return Vertex{p+B*(l*r),L.hair,l};});
 if(L.hat){}
 else if(!L.omar&&slim>.5f){for(int i=0;i<4;i++){float x=(i-1.5f)*.19f,w=rnd(i+7);lobe(d,HAIR,H(x*.9f-.06f,.33f,-.14f),H(x*.95f-.02f,.57f+.03f*w,.02f),H(x+.05f,.58f+.03f*w,.26f),H(x*.95f+.17f,.34f+.05f*w,.40f-.5f*x*x),mix(L.hair,wood,.06f*w),.205f,.075f,B.z,.62f);}}
 else if(!L.omar){for(int i=0;i<9;i++){float x=(i-4)*.088f,w=.5f+.5f*rnd(i+7);
   lobe(d,HAIR,H(x*.8f,.40f,.02f),H(x*.9f+.02f,.52f+.05f*w,.16f),H(x+.05f,.47f+.04f*w,.36f),H(x*1.02f+.05f,.22f+.05f*w,.40f-.5f*x*x),mix(L.hair,wood,.18f*w),.088f,.07f,B.z,.55f);}}
 else for(int i=0;i<7;i++){float x=(i-3)*.105f;
   lobe(d,HAIR,H(x*1.0f,.31f-.25f*abs(x),.30f-.5f*x*x),H(x*1.05f+.03f,.55f-.35f*abs(x),.27f),H(x*1.1f+.05f,.58f-.4f*abs(x),.02f),H(x*1.0f+.03f,.42f,-.24f),mix(L.hair,rgb(0x8a7f80),i==5?.45f:.05f),.088f,.05f,B.z,.55f);}
 float shut=1-a.eyes;
 for(int j:{-1,1}){
   d.ell(SKIN,H(j*.445f,-.04f,-.01f),{.075f,.112f,.07f},L.skin,B*rz(-j*.22f),16);
   d.ell(SKIN,H(j*.468f,-.042f,.035f),{.04f,.066f,.02f},flush,B,12);
   V e=H(.168f*j,.035f,.362f);M E=B*ry(j*.2f);
   float h=.112f*max(.03f,a.eyes);
   size_t es=d.verts.size();
   d.ell(EYE,e,{.108f,h,.070f*sat(a.eyes+.25f)},white,E,26);
   V w=norm(B.inv(a.look-e));
   if(a.eyes>.12f){
     V q{clamp(w.x*1.05f,-.62f,.62f)*.09f,clamp(w.y*1.05f,-.6f,.6f)*.095f*a.eyes,0};
     q.x*=.72f;q.y*=.70f;q.z=.068f*sqrtf(max(.1f,1-sq(q.x/.115f)-sq(q.y/.125f)));
     d.ell(IRIS,e+E*q,{.064f,.068f*min(1.f,a.eyes),.022f},ink,E,24);
     d.ell(BRIGHT,e+E*(q+V{-.021f,.026f*a.eyes,.021f}),{.015f,.016f*min(1.f,a.eyes),.008f},{400,392,380},E,10);
     d.ell(BRIGHT,e+E*(q+V{.018f,-.021f*a.eyes,.021f}),{.007f,.009f,.005f},{330,322,310},E,8);
   }
   auto lid=[&](float t){float x=cosf(pi*t),y=sinf(pi*t);return e+E*V{j*.113f*x,h*y*1.02f-.014f*shut*y,.012f+.056f*y*sat(a.eyes+.2f)+.025f*shut*y};};
   d.tube(HAIR,20,8,lid,ink,.013f,.006f,B.z);
   if(a.eyes>.12f) // heavy upper lid
     d.globe(SKIN,20,10,[&](V q,float u,float v){float y=max(q.y,.97f-2.f*shut);return Vertex{e+E*V{.114f*q.x*sqrtf(max(0.f,1-y*y))/max(.001f,sqrtf(max(.000001f,1-q.y*q.y))),.118f*y,.074f*q.z},L.skin,q};});
   {float k=L.omar?mix(1.f,eyeK,.5f):eyeK;if(k!=1)for(size_t i=es;i<d.verts.size();i++)d.verts[i].p=e+(d.verts[i].p-e)*k;}
   float by=.182f+.065f*a.brow;
   lobe(d,HAIR,H(j*.055f,by-.02f+.085f*a.worry,.40f),H(j*.12f,by+.05f+.03f*a.worry,.415f),H(j*.23f,by+.045f-.03f*a.worry,.375f),H(j*.31f,by-.03f-.06f*a.worry,.30f),L.hair,L.omar?.043f:.036f,.028f,B.z,.55f);
 }
 d.ell(SKIN,H(0,-.082f,.43f),{L.omar?.088f:.07f,L.omar?.075f:.06f,.075f},mix(flush,L.skin,.62f),B,20);
 if(L.omar){
   for(int j:{-1,1}){
     lobe(d,HAIR,H(j*.005f,-.158f,.45f),H(j*.10f,-.135f,.47f),H(j*.17f,-.20f,.43f),H(j*.235f,-.155f+.02f*a.smile,.36f),mix(L.hair,wood,.25f),.062f,.05f,B.z,.55f);
     d.ring(METAL,H(j*.172f,.03f,.445f),B*ry(j*.13f),.135f,.0115f,rgb(0x1c1a22),40,8);
     d.bar(METAL,H(j*.32f,.05f,.42f),H(j*.445f,.03f,.05f),.011f,rgb(0x1c1a22),7);}
   d.bar(METAL,H(-.03f,.055f,.475f),H(.03f,.055f,.475f),.012f,rgb(0x1c1a22),7);
 }
 // mouth: dark cavity, teeth, tongue, soft lips
 float w=.105f+.055f*a.smile+.035f*a.wide-.03f*a.mouth,h=.010f+.098f*a.mouth,curve=.055f*a.smile-.03f*a.worry;
 V m=H(0,-.238f-.028f*a.mouth,.0f);
 auto surf=[&](float x,float y,float out){float yy=-.238f-.028f*a.mouth+y;
   float qy=clamp(yy/.47f,-.98f,.98f),c=bell((qy+.28f)*4.2f),qx=x/(.452f*(1+tp*qy+.05f*c));
   float qz=sqrtf(max(.02f,1-qx*qx-qy*qy));return H(x,yy,.41f*qz+.045f*qy*qy+.02f*c+out);};
 d.grid(MATTE,26,10,[&](float u,float v){float x=(2*u-1),y=(2*v-1),e=sqrtf(max(0.f,1-x*x));
   return Vertex{surf(w*x,h*y*e+curve*x*x,.006f),rgb(0x4a1018),{x,y,0}};});
 if(a.mouth>.12f){
   if(a.teeth>0)d.grid(GLAZE,22,4,[&](float u,float v){float x=(2*u-1)*.86f,e=sqrtf(max(0.f,1-x*x));
     return Vertex{surf(w*x,h*e*(.97f-.42f*v)+curve*x*x,.013f),white,{x,v,0}};});
   d.grid(SKIN,18,6,[&](float u,float v){float x=(2*u-1)*.62f,e=sqrtf(max(0.f,1-x*x/.4f));
     return Vertex{surf(w*x,-h*(.94f-.5f*v*e)+curve*x*x,.012f+.012f*sinf(pi*v)),rgb(0xd9515a),{x,v,0}};});
 }
 d.tube(SKIN,34,8,[&](float u){float t=tau*u,x=cosf(t),y=sinf(t);return surf(w*x*1.04f,(h+.006f)*y+curve*x*x,.010f);},mix(L.skin,lip,.42f),.0145f);
 if(L.hat){V hb=H(0,.30f,-.03f);
   if(L.hat==1){d.solid(CLOTH,hb,hb+B.y*.32f,.44f,L.hatC,.36f,34,B.z);d.solid(CLOTH,hb-B.y*.01f,hb+B.y*.03f,.68f,L.hatC,.66f,40,B.z);d.ring(CLOTH,hb+B.y*.07f,B*rx(pi*.5f),.435f,.03f,L.hatC*.6f,36,7);}
   else{d.globe(CLOTH,34,16,[&](V q,float u,float v){V l{.475f*q.x,.40f*max(q.y,-.05f),.45f*q.z};return Vertex{hb+B*l,L.hatC,l};});d.ring(CLOTH,hb,B*rx(pi*.5f),.45f,.045f,L.hatC*.82f,36,8);d.ell(CLOTH,hb+B.y*.42f,gray(.075f),L.hatC,B,14);}}
 {V nb=P(0,.84f,.01f);for(size_t i=hs;i<d.verts.size();i++)d.verts[i].p=nb+(d.verts[i].p-nb)*.90f;o.face=nb+(p-nb)*.90f;p=o.face;}
 // squash and stretch of the head
 if(a.squash!=1){float k=a.squash,q=1/sqrtf(k);for(size_t i=hs;i<d.verts.size();i++){auto&v=d.verts[i];V l=B.inv(v.p-p);v.p=p+B*V{l.x*q,l.y*k,l.z*q};}}
 (void)st;(void)m;
 return o;
}
