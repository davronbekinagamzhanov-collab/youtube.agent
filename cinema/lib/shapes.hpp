#pragma once
// shapes.hpp: clean shapes instead of balls (01.01.2027, "шарики и каша"). One thing = one whole surface, never a pile of smooth spheres.

inline float billow(V q){return 1-abs(noise(q))*1.9f;}                       // round bumps with sharp valleys, like cauliflower
// a real-looking heavy cloud: one surface, flat belly, soft torn edge. r = half width. detail 1 = near, .5 = far
void cloud(Stage& d,V p,float r,int seed=1,V c=rgb(0xffffff),float detail=1,float t=0,float tall=.62f){
 const int K=13;V o[K];float q[K];for(int k=0;k<K;k++){float a=k*2.4f+seed,e=sqrtf((k+.5f)/K);o[k]=V{cosf(a)*.66f*e,.34f*(1-e*e)*(.5f+rnd(seed*13+k))*tall*1.6f,sinf(a)*.36f*e};q[k]=(.44f-.20f*e)*(.8f+.45f*rnd(seed*17+k));}
 d.globe(CLOUD,int(150*detail),int(84*detail),[&](V n,float u,float v){float m=0;for(int k=0;k<K;k++){float b=dot(n,o[k]),h=q[k]*q[k]-dot(o[k],o[k])+b*b;if(h<=0)continue;float e=b+sqrtf(h);if(e>0)m+=powf(e,14.f);}
  float R=m>0?powf(m,1/14.f):.16f;V l=n*R;V w=l*4.2f+V{seed*3.1f,t*.10f,seed*1.7f};float f=.100f*billow(w)+.050f*billow(w*2.3f)+.024f*billow(w*5.1f)+.011f*billow(w*11.f);l=l*(1+f*1.25f);if(l.y<-.05f)l.y=-.05f+(l.y+.05f)*.28f+.016f*noise(w*1.7f);l=l*r;
  return Vertex{p+l,c*(.80f+.20f*sat(.4f+l.y/r*1.8f+f*2)),l*(1.f/r)*3.f};});}
// a boulder with real faces and worn edges. z = half size. Use it instead of ell(STONE,..)
void rock(Stage& d,V p,V z,int seed=1,V c=rgb(0x77737e),M B={},int mat=STONE,int n=0){const int K=13;V w[K];float e[K];for(int k=0;k<K;k++){float y=1-2*(k+.5f)/K,a=k*2.4f+seed*1.3f;w[k]=norm(V{cosf(a)*sqrtf(1-y*y),y,sinf(a)*sqrtf(1-y*y)}+V{bipolar(seed*31+k),bipolar(seed*37+k),bipolar(seed*41+k)}*.38f);e[k]=.72f+.34f*rnd(seed*43+k);}
 float big=max(z.x,max(z.y,z.z));if(!n)n=big>.5f?64:big>.15f?34:16;d.globe(mat,n,max(8,n*5/9),[&](V q,float u,float v){float m=0;for(int k=0;k<K;k++){float x=dot(q,w[k])/e[k];if(x>0)m+=powf(x,22.f);}float r=powf(max(m,1e-9f),-1/22.f);r=min(r,1.35f)*(1+.030f*noise(q*6.f+V{seed*2.f,0,0}));V l=q*r*z;return Vertex{p+B*l,c,l+V{seed*.7f,0,0}};});}
// a torn lump of packed snow: crumbly, not round
void clump(Stage& d,V p,float r,int seed=1,M B={},V c=rgb(0xffffff)){int n=r>.35f?60:r>.12f?34:14;d.globe(SNOW,n,max(8,n*5/9),[&](V q,float u,float v){V w=q*1.5f+V{seed*3.7f,seed*1.9f,0};float e=1+.50f*noise(w)+.26f*noise(w*2.3f)+.10f*noise(w*4.7f)+.03f*noise(w*9.f);V l=q*V{1,.74f,.9f}*(r*e);return Vertex{p+B*l,c,l};});}
// snow heap on the ground: grows out of the field without a seam. hole = someone sits in it (radius of the dent)
void mound(Stage& d,V p,float r,float h,int seed=1,float hole=0,V c=rgb(0xf8fbff)){d.grid(SNOW,120,54,[&](float u,float v){float a=u*tau,q=v*r*(1+.16f*noise(V{cosf(a)*1.6f,sinf(a)*1.6f,seed*2.f}));V l{q*cosf(a),0,q*sinf(a)};float k=1-sq(v);l.y=h*(k*k*(1+.34f*noise(V{l.x/r*2.6f,seed*3.f,l.z/r*2.6f}))+.07f*k*noise(V{l.x/r*9,seed*5.f,l.z/r*9})+.03f*k*noise(V{l.x/r*24,2,l.z/r*24}));if(hole>0)l.y-=h*.55f*bell(q/hole);return Vertex{p+l-Y*(.03f*v),mix(rgb(0xc9dbf7),c,sat(.35f+.8f*k)),l};},true);}
// snow or dust thrown up in one burst: one body of powder that opens and falls. age in seconds, dir = where it flies
void powder(Stage& d,V p,V dir,float r,float age,int seed=1,V c=rgb(0xffffff)){if(age<=0||age>1.5f)return;float g=1-powf(1-min(1.f,age*1.25f),3.f),f=1-s(.55f,1.5f,age);V e=norm(dir),q=p+dir*(.55f*g)-Y*(1.1f*age*age);M B=orient(e);int n=90;
 d.globe(CLOUD,n,n/2,[&](V u,float a,float b){V w=u*2.1f+V{seed*3.f,age*1.4f,0};float k=.62f+.42f*noise(w)+.24f*billow(w*2.1f)+.14f*billow(w*4.7f)+.07f*noise(w*10.f);V l=u*V{.62f,.62f,1.f}*(r*(.25f+.75f*g)*k*(.35f+.65f*f));return Vertex{q+B*l,c,l*(3/r)};});
 for(int k=0;k<46;k++){V v=(e+V{bipolar(seed*91+k),bipolar(seed*93+k),bipolar(seed*97+k)}*.55f)*(len(dir)*(.7f+.9f*rnd(seed*101+k)));V a=p+v*age-Y*(4.9f*age*age);if(a.y<.01f)continue;clump(d,a,r*(.010f+.035f*sq(rnd(seed*103+k)))*f,k+1,rx(age*7+k)*ry(k*1.f),c);}}
// the same two in real volume (soft, airy; about 1.5 times slower to shoot). flat 1 = cloud with a flat belly
void cloudAir(V p,float r,int seed=1,float t=0,V c={.98f,.99f,1}){fx(10,p,{r*1.15f,r*.62f,r*.75f},15/r,t*.05f,seed,c,2.3f/r,0,1);}
void powderAir(V p,V dir,float r,float age,int seed=1,V c={.98f,.99f,1}){if(age<=0||age>1.6f)return;float g=1-powf(1-min(1.f,age*1.1f),3.f);V q=p+dir*(.5f*g)-Y*(.5f*age*age);float l=len(dir)*.28f*g;V a{abs(dir.x),abs(dir.y),abs(dir.z)};a=a*(1/max(.01f,len(dir)));fx(10,q,V{1,1,1}*(r*(.35f+.65f*g))+a*l,(13/r)*(1-s(.5f,1.6f,age)),age*1.5f,seed,c,2.0f/r);}
// wind with snow: short soft needles that follow one direction; near ones are bigger. Keep n small
void blizzard(Stage& d,float t,V wind={1,-.16f,0},float k=1,V box={6,5,7}){V e=norm(wind);float sp=len(wind);int n=int(170*k);for(int i=0;i<n;i++){float u=frac(rnd(i)+t*sp*(.42f+.3f*rnd(i+3))),z=1.4f-rnd(i+5)*box.z;V q{-box.x+2*box.x*u,rnd(i+8)*box.y+e.y*2*box.x*(u-.5f),z};q.y+=.10f*sinf(t*6+i);float l=.045f+.09f*rnd(i+2);d.lens(SNOW,q,q+e*l,.0045f+.004f*rnd(i+6),.0045f+.004f*rnd(i+6),rgb(0xffffff),Z,.8f,3);}}
// air between the hero and the background: far things become pale and soft, the hero stays sharp. 0 = off, 1 = strong
void calmBack(float k=.6f){G.fog=max(G.fog,.020f*k);G.fogC=mix(G.fogC,G.hor,.6f);G.fstop=mix(G.fstop,4.0f,k);G.rim=max(G.rim,1.25f);}
