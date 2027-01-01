#pragma once
// places.hpp: ready places and props from ep049 (Moon). Call one, get the whole set.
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
 d.grid(CLIFF,nu,nv,[&](float u,float v){float x=mix(x0,x1,u),z=mix(z0,z1,v),y=h(x,z);float e=.25f,sl=abs(h(x+e,z)-y)/e+abs(h(x,z+e)-y)/e;float sn=s(1.55f,.75f,sl+.35f*noise(V{x*2,1,z*2}))*s(snow-1.5f,snow+.8f,y);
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
