// beach.hpp: a rich summer beach (from ep055). One call = one thing, colours never repeat side by side
const V SUMMER[8]={rgb(0xff5a4f),rgb(0xffc53d),rgb(0x22b8a8),rgb(0x3f7df0),rgb(0xff8fc0),rgb(0x8e5be8),rgb(0xff8a2b),rgb(0x6cc644)};
void parasol(Stage& d,V p,int c=0,float r=1.25f,float h=2.5f,float lean=.12f){M B=rz(lean)*ry(c*1.3f);d.bar(WOOD,p,p+B*V{0,h,0},.035f,rgb(0xf6ead6),12);V a=SUMMER[c%8],w=rgb(0xfff6e6);
 d.grid(CLOTH,96,14,[&](float u,float v){float g=u*8,k=g-floorf(g),sc=.10f*sinf(pi*k);V l{cosf(u*tau)*r*v,h+.10f-.52f*powf(v,1.7f)+sc*v*v*.8f,sinf(u*tau)*r*v};return Vertex{p+B*l,int(g)%2?a:w,l};},true);
 d.ell(GLAZE,p+B*V{0,h+.13f,0},gray(.06f),a,{},12);}
void towel(Stage& d,V p,int c=0,float yaw=0){M B=ry(yaw);d.grid(CLOTH,40,60,[&](float u,float v){V l{(u-.5f)*.95f,.025f+.018f*noise(V{u*5,v*7,c*3.f}),(v-.5f)*2.0f};return Vertex{p+B*l,int(v*9)%2?SUMMER[(c+2)%8]:SUMMER[c%8],l};});}
void beachBall(Stage& d,V p,float r=.26f,float spin=0){M B=rz(spin)*rx(.5f);d.globe(GLAZE,48,24,[&](V q,float u,float v){int k=int(u*6)%6;return Vertex{p+B*(q*r),k%2?rgb(0xfff8ec):SUMMER[(k*2+1)%8],q};});}
void swimRing(Stage& d,V p,M B,int c=0,float r=.36f){d.grid(GLAZE,60,16,[&](float u,float v){float a=u*tau,b=v*tau;V l{(r+.12f*cosf(b))*cosf(a),(r+.12f*cosf(b))*sinf(a),.12f*sinf(b)};return Vertex{p+B*l,int(u*10)%2?SUMMER[c%8]:rgb(0xfff8ec),l};},true,true);}
// up = direction of the cone; melt 0..1 drips
void iceCone(Stage& d,V p,V up,int c=4,float k=1,int balls=2,float melt=0){up=norm(up);M B=orient(up);d.grid(WOOD,30,12,[&](float u,float v){V l{cosf(u*tau)*(.015f+.105f*v)*k,.34f*v*k,sinf(u*tau)*(.015f+.105f*v)*k};float w=sat(fabsf(sinf((u*9+v*3)*pi))*fabsf(sinf((u*9-v*3)*pi))*4);return Vertex{p+up*l.y+(B.x*l.x+B.y*l.z),mix(rgb(0xa8642a),rgb(0xe3a65a),w),l};},true);
 V tip[3]={SUMMER[c%8],rgb(0xfff1dc),SUMMER[(c+3)%8]};for(int i=0;i<balls;i++){float r=(.155f-.018f*i)*k;V q=p+up*((.40f+.185f*i)*k);d.globe(GLAZE,34,22,[&](V n,float u,float v){float w=1+.05f*noise(n*4.f+gray(i*5.f))+(n.y<-.2f?.10f*fabsf(sinf(u*tau*4)):0);return Vertex{q+(B.x*n.x+up*(n.y*.9f)+B.y*n.z)*(r*w),tip[i],n};});}
 d.ell(GLAZE,p+up*((.40f+.185f*(balls-1)+.15f)*k),gray(.042f*k),rgb(0xd8152b),{},12);for(int i=0;i<4*melt;i++)d.ell(GLAZE,p+up*(.30f*k)+V{.1f*cosf(i*2.f),-.05f*i*melt,.1f*sinf(i*2.f)}*k,V{.025f,.05f,.025f}*k,tip[0],{},8);}
void sandCastle(Stage& d,V p,float k=1){V c=rgb(0xd9a860);auto tower=[&](V q,float r,float h){d.bar(SAND,q,q+Y*h,r,c,24,r*.86f);for(int i=0;i<6;i++){float a=i*tau/6;d.box(SAND,q+V{cosf(a)*r*.78f,h+.05f*k,sinf(a)*r*.78f},gray(.045f*k),c);}};tower(p,.24f*k,.62f*k);tower(p+V{-.42f,0,.1f}*k,.17f*k,.40f*k);tower(p+V{.42f,0,.1f}*k,.17f*k,.40f*k);d.box(SAND,p+V{0,.13f,.08f}*k,V{.42f,.13f,.08f}*k,c);
 d.bar(WOOD,p+Y*.62f*k,p+Y*1.0f*k,.012f*k,rgb(0xf6ead6),6);d.box(CLOTH,p+V{.10f,.92f,0}*k,V{.10f,.06f,.006f}*k,SUMMER[0]);}
void bucket(Stage& d,V p,int c=1){d.bar(GLAZE,p,p+Y*.30f,.13f,SUMMER[c%8],24,.18f);d.ring(GLAZE,p+Y*.30f,rx(pi*.5f),.18f,.02f,SUMMER[(c+2)%8],24,8);}
void palm(Stage& d,V p,float h=5,float lean=.9f,int seed=1,float t=0){V q=p;int N=14;for(int i=0;i<N;i++){float u=(i+1.f)/N;V e=p+V{lean*u*u,h*u,0};d.bar(WOOD,q,e,.17f-.07f*u+.02f,mix(rgb(0x8a6138),rgb(0xb98a55),rnd(i)),14,.16f-.07f*u);q=e;}
 for(int k=0;k<11;k++){float a=k*tau/11+seed,l=2.0f+.5f*rnd(seed*7+k),sw=.10f*sinf(t*1.6f+k);V D{cosf(a),0,sinf(a)},S{-sinf(a),0,cosf(a)};
  d.grid(CLOTH,10,26,[&](float u,float v){float x=u*2-1,w=.30f*powf(sinf(pi*min(.98f,v*.92f+.08f)),.7f)*(1-.35f*fabsf(sinf(v*46)));V q2=D*(v*l)+Y*(.75f*v-(1.75f+sw)*v*v)+S*(x*w)-Y*(.22f*fabsf(x)*w*2);return Vertex{q+q2,mix(rgb(0x2f8f3a),rgb(0x8fd14a),v*.6f+.25f*fabsf(x)),q2};});}
 for(int k=0;k<4;k++)d.ell(WOOD,q+V{.2f*cosf(k*1.7f),-.18f,.2f*sinf(k*1.7f)},gray(.14f),rgb(0x6b4424),{},14);}
// a child: same body, smaller, with a bigger head. girl = two pigtails. Returns hands and face
const Look KIDS[4]={{rgb(0xffc53d),rgb(0xff8a2b),rgb(0xff6fa8),rgb(0xfff3e0),rgb(0x5a2f1a),rgb(0xf0b98f),false},{rgb(0x3f7df0),rgb(0x2c5cc0),rgb(0xff8a2b),rgb(0xfff3e0),rgb(0x2a1c18),rgb(0xa9693f),false},{rgb(0x6cc644),rgb(0x47962a),rgb(0x3f7df0),rgb(0xffe3c0),rgb(0xc07a2c),rgb(0xf3c19c),false},{rgb(0x8e5be8),rgb(0x6a3cc0),rgb(0xffc53d),rgb(0xfff3e0),rgb(0x1d1719),rgb(0xd58358),false}};
Out kid(Stage& d,V at,const Look& L,Pose a,float k=.60f,bool girl=false){size_t v0=d.verts.size();V aim=a.look;a.hip=V{0,.99f,0}+(a.hip-V{0,.99f,0});a.look=(aim-at)/k;Out o=actor(d,L,a);
 if(girl)for(int j:{-1,1}){V q=o.head*V{.50f*j,.16f,-.02f};V c=o.face-o.head*V{0,0,.40f};V r=c+q;d.ell(CLOTH,r,gray(.075f),SUMMER[0],{},14);V e=r+o.head*V{.20f*j,-.10f,-.02f},g=r+o.head*V{.30f*j,-.42f,.02f};d.bar(HAIR,r,e,.10f,L.hair,16,.14f);d.bar(HAIR,e,g,.14f,L.hair,16,.03f);d.ell(HAIR,e,gray(.14f),L.hair,{},16);}
 for(size_t i=v0;i<d.verts.size();i++)d.verts[i].p=at+d.verts[i].p*k;for(V&h:o.hand)h=at+h*k;o.face=at+o.face*k;return o;}
void tears(Stage& d,const Out& o,float k=.6f){for(int j:{-1,1})for(int i=0;i<3;i++)d.ell(OCEAN,o.face+o.head*V{.17f*j*k,(-.02f-.11f*i)*k,.06f*k},V{.028f,.045f,.02f}*k,rgb(0x9fdcf5),o.head,10);}
// gone 0..1: how far the sea has run away; wet sand with shells, fish and a boat is left behind
void beachWorld(Stage& d,float t,float gone=0){float e=-9-34*gone;
 d.grid(SAND,220,220,[&](float u,float v){float x=(u-.5f)*70,z=9-60*v,y=.10f*noise(V{x*.5f,z*.5f,0})+.035f*noise(V{x*2.2f,z*2.2f,3});y*=s(-9,-6.5f,z)*.9f+.1f;y-=.05f*(-z-9)*(z<-9)*.35f;float w=s(-7.5f,-9.5f,z);return Vertex{{x,y-.03f,z},mix(rgb(0xf3cf8c),rgb(0xa9804f),w),V{x,y,z}};});
 d.grid(OCEAN,110,110,[&](float u,float v){float x=(u-.5f)*240,z=e-150*v*v,w=.05f+.16f*v;V q{x,-.10f-.0175f*(-e-9)+w*(sinf(x*.5f+t*1.7f)+.6f*sinf(z*.7f-t*2.1f)),z};return Vertex{q,mix(rgb(0x35c2c4),rgb(0x1668a8),sqrtf(v)),q};});
 d.grid(FOAM,160,6,[&](float u,float v){float x=(u-.5f)*90,z=e+.5f+.5f*sinf(x*.7f)+.3f*noise(V{x,t,0})-(v-.5f)*.9f;V q{x,-.02f-.0175f*(-e-9)+.05f*sinf(v*pi),z};return Vertex{q,rgb(0xffffff),q};});}
