namespace kitchen{
 const V cream=rgb(0xffefd1),custard=rgb(0xffca68),copper=rgb(0xd07041),teal=rgb(0x257369),ink=rgb(0x211928),
   green=rgb(0x305549),mint=rgb(0x71ada0),wood=rgb(0x6a332b),orange=rgb(0xe74428),hair=rgb(0x1b1820),
   skin=rgb(0xd57c53),flush=rgb(0xd85441),lip=rgb(0x8c2428),white=rgb(0xfff9e8);
 constexpr float roof=3.846f,R=.386f,T=.103f;
V flameP;float flameI=0;V flameC{1,.55f,.25f};float cool=0;V fogC=rgb(0xc77f57);float fogK=.246f,fogA=1.03f,fogB=6.31f,sunbeam=1;bool winOpen=false;
 V paint(Stage& d,int m,V p,V n,V eye,V col,V uv,int x,int y,float z){
   V refl=reflect(-eye,n);
   float view=sat(dot(n,eye)),sh=d.shade(p,n),o=d.ao(x,y,n,z),fres=sq(1-view);
   float nl=dot(n,d.lamp),gloss=.36f,spec=13;
   V extra{},wrap{},peach{1,.816f,.576f};
   float beam=pulse(-1.63f,-1.39f,2.05f,2.38f,p.x+.813f*p.y-.272f*p.z);
   beam*=sunbeam;float sunlight=mix(1.f,.561f+.439f*beam*(1-.6f*cool),sunbeam);
   if(m==SKIN){
      float pore=noise(uv*139),dye=noise(uv*29);
      col=col*(1+.021f*pore+.018f*dye);
      wrap=V{.193f,.061f,.026f}*sat(.718f-nl)+V{.063f,.072f,.096f}*fres;
      extra=V{43,13,7}*fres*sat(1-view);spec=19;gloss=.43f;
   }
   if(m==HAIR){
     float striae=sin(uv.x*182+uv.y*94+noise(uv*34)*3.3f);
     col=col*(1+.063f*striae+.053f*noise(uv*51));
     extra=V{31,14,12}*(.241f+.831f*fres)*s(.39f,.8f,refl.y);
     spec=13;gloss=.24f;
   }
   if(m==EYE||m==IRIS){
     float strip=s(.126f,.032f,len2(refl-norm(V{-.66f,.51f,1})));
     float orb=s(.023f,.007f,len2(refl-norm(V{.24f,.571f,1})));
     extra=peach*(193*strip+156*orb)+d.sky*(.161f*fres+.163f*sat(refl.y));
     spec=71;gloss=.96f;
     if(m==IRIS){
       float angle=atan2f(uv.y,uv.x),r=sqrtf(sq(uv.x)+sq(uv.y))/.082f;
       V amber=mix(rgb(0x501d14),rgb(0xd68f32),s(.081f,-.051f,uv.y));
       amber=amber*(.961f+.063f*sin(angle*33)+.061f*sin(angle*17))*(1-.593f*s(.72f,.85f,r));
       col=mix(ink,amber,s(.417f,.589f,r));o=mix(o,1.f,.51f);
     }
   }
   if(m==METAL||m==GOLD){
     float h=refl.y-.16f*refl.z;
     float shine=.151f+.601f*s(-.152f,.681f,h)+.73f*bell((h-.371f)*9)+.622f*bell((h+.641f)*16);
     float mark=.441f*bell((refl.x+.304f)*12);
     extra=col*(shine+mark)*(.266f+.616f*o)+peach*(73*fres);
     spec=169;gloss=.87f;col=col*.452f;
   }
   if(m==WOOD){
     float t=uv.x*10+uv.z*8+uv.y*34+noise(uv*7)*1.661f;
     col=col*(.96f+.077f*sin(t)+.088f*noise(uv*V{3.1f,34,46}));
     spec=13;gloss=.15f;
   }
   if(m==CLOTH||m==PLEAT||m==STRIPE||m==FOLD){
     float a=uv.x*132+uv.z*239,b=uv.y*237+uv.z*42;
     float stitch=cosf(a+1.621f*sin(b*.43f))*cosf(b+.34f*sin(a));
     if(m==STRIPE){
       float u=uv.x*10,v=uv.y*10;
       float plaids=s(.181f,.204f,abs(frac(u)-.5f))+s(.181f,.203f,abs(frac(v)-.5f));
       col=mix(col,cream,.218f*plaids);
     }
     if(m==PLEAT){
       float u=uv.x*9,v=uv.y*9;
       float r=sq(frac(u+.5f*floorf(v))-.5f)+sq(frac(v)-.5f);
       col=mix(col,cream,.91f*s(.017f,.01f,r));
     }
     col=col*(1+.076f*stitch+.052f*noise(uv*143));
     extra=col*(.143f*fres);spec=3;
   }
   if(m==GLAZE){extra=d.sky*(.077f+.113f*fres)*sat(refl.y+.3f);gloss=.92f;spec=102;}
   if(m==PORE){
      float fleck=noise(uv*73),cell=noise(uv*143),large=noise(uv*13),dark=s(.399f,.634f,cell+.211f*fleck);
      float crust=s(.019f,.043f,abs(uv.y)+.009f*large);
      col=mix(rgb(0xffc27b),rgb(0xc16022),crust+.142f*large+.112f*fleck);
      col=col*(1+.081f*fleck+.078f*cell-.31f*dark);
      n=norm(n+V{.077f*fleck,.038f*large,.091f*cell});
      extra=V{33,12,5}*(1-view)+peach*(18*max(0.f,fleck));
      wrap=V{.104f,.046f,.032f};
      spec=7;
   }
   float mid=.5f+.5f*n.y;
   V bounce=mix(d.ground,d.sky,mid)*(d.ambient/177.f)+gray(d.fill*sat(.25f+.75f*view));
   float shine=pow16(sat(dot(norm(eye+d.lamp),n)));
   shine=shine*mix(1.f,pow8(shine),gloss);
   float back=sq(sat(dot(n,norm(V{.67f,.931f,-.476f}))));
   V light=(bounce+wrap)*o*o+d.key*(sh*sunlight*sat((nl+.15f)/1.15f)*(.38f+.62f*o))+d.edge*((.09f+.91f*fres)*back*o);
   if(flameI>0){V L=flameP-p;float r=len(L);light+=flameC*(flameI*sat(.25f+dot(n,L/r))/(1+2.2f*r*r)*o);}
   V c=col*sqrt3(light)+extra*o+peach*(spec*shine*sh*o)+d.edge*(49*fres*o);
   if(m==DECOR){
     for(auto foot:d.prints){
        float dx=sq((p.x-foot.x)/.164f)+sq((p.z-foot.z-.031f)/.299f);
        c=c*(1-.818f*expf(-dx)*s(.33f,.108f,foot.y));
     }
   }
   float air=beam*s(-1.71f,4.f,z-d.focus)*(1-.7f*cool);
   if(m==DECOR||m==SET||m==GLAZE||m==WOOD||m==PANE)c=mix(c,V{c.x*.72f,c.y*.86f,c.z*1.22f},cool*.75f);
   return mix(c,fogC,fogK*s(fogA,fogB,z-d.focus))+V{41,26,8}*air;
 }
 void pot(Stage& d,V p,M B,float r,V colour){
    d.solid(METAL,p,p+B.y*(r*.93f),r*.91f,colour,r,24);
    for(float y:{.1f,.844f})d.ring(METAL,p+B.y*(y*r),B*rx(pi*.5f),(.91f+.1f*y)*r,.043f*r,custard,25,6);
    d.ell(METAL,p+B.y*(r*.94f),{r,r*.213f,r},colour,B,21);
    d.ell(WOOD,p+B.y*(r*1.191f),{r*.162f,r*.109f,r*.169f},wood,B,11);
    for(int j:{-1,1})d.ring(METAL,p+B*V{j*r,r*.581f,0},B,.273f*r,.063f*r,custard,15,6);
 }
 void room(Stage& d){
   V tile=rgb(0x347269),wall=rgb(0x638379);
   for(int j=-6;j<7;j++)for(int i=-10;i<11;i++){
      d.box(DECOR,{i*.572f,-.054f,j*.572f},{.284f,.054f,.284f},(i+j)%2?tile:rgb(0xead4a2));
   }
   d.box(PANE,{0,roof+.113f,-1},{7,.113f,6},rgb(0x95553b));
   for(int i=-4;i<=4;i++)d.box(PANE,{1.392f*i,roof+.018f,-.467f},{.075f,.085f,4},wood);
   d.box(SET,{0,1.812f,-4.139f},{8,2.3f,.061f},wall);
   for(int i=-9;i<10;i++){
     for(int j=0;j<5;j++)
       d.box(GLAZE,{i*.54f-.27f*(j%2),1.033f+.226f*j,-4.033f},{.267f,.11f,.023f},i%3?mint:rgb(0x8dc6a4));
   }
   V win{-2.09f,2.178f,-3.831f};
   d.box(BRIGHT,win,{1.172f,1.232f,.044f},{385,314,172});
   if(!winOpen)for(int i=-2;i<=2;i++){
      d.box(WOOD,win+V{.576f*i,0,.149f},{.032f,1.25f,.033f},cream);
      d.box(WOOD,win+V{0,.593f*i,.15f},{1.21f,.034f,.033f},cream);
   }
   for(int j:{-1,1}){
      d.grid(STRIPE,40,17,[&](float u,float v){
       V q{(.932f+.621f*(u-.5f)+.167f*sinf(v*pi))*j,2.63f*(v-.5f),.253f+.047f*cosf(u*38)};
       return Vertex{win+q,orange,q};});
      d.bar(METAL,win+V{j*.73f,-1.285f,.194f},win+V{j*1.303f,-1.285f,.194f},.041f,cream);
   }
   d.box(WOOD,{0,.493f,-3.532f},{6,.492f,.476f},tile);
   d.box(WOOD,{0,1.01f,-3.52f},{6,.052f,.537f},rgb(0xb77046));
   for(int i=-6;i<7;i++){
     V p{i*.818f,.51f,-3.009f};
     d.box(WOOD,p,{.386f,.412f,.045f},teal);
     d.box(WOOD,p+Z*.051f,{.309f,.335f,.023f},green);
     d.ell(METAL,p+V{.263f,.16f,.115f},gray(.049f),custard,{},10);
   }
   for(int j=0;j<2;j++){
     d.box(WOOD,{2.341f,2.211f+.689f*j,-3.853f},{2.691f,.046f,.217f},wood);
     for(int i=0;i<11;i++){
       V p{.007f+.412f*i,2.267f+.689f*j,-3.792f};
       float r=.104f+.058f*rnd(i+j*71),t=r*(1.413f+.799f*rnd(i+j*24));
       V c=(i+j)%3==0?copper:(i+j)%3==1?green:cream;
       d.solid(GLAZE,p,p+Y*t,r,c,r*.9f,13);d.ell(METAL,p+Y*t,{r,r*.187f,r},custard,{},13);
       d.solid(GLAZE,p+Y*(.328f*t),p+Y*(.639f*t),r,cream,r,14);
     }
   }
   for(int j:{-1,1}){
      V p{j*3.23f,.542f,-.961f};
      d.box(WOOD,p,{.739f,.54f,2.62f},tile);
      d.box(WOOD,p+Y*.567f,{.787f,.063f,2.624f},rgb(0xbc7644));
      
   }
 }
 void cake(Stage& d,int i,V p,M B,float scale,float curl,float fold=0){
   if(control){scale=1;curl=0;fold=0;}
   float width=1/sqrtf(scale);
   // The same reference disc supplies the pore field while its rim bends.
   d.grid(PORE,42,22,[&](float u,float v){
      float a=u*tau,t=clamp((v-.318f)/.364f,0.f,1.f);
      float ext=sat(min(1-v,v)/.318f);
      float r=(R-.031f)*ext+.031f*sinf(pi*t);
      r*=1+.013f*cosf(a*7+i*2.21f)+.014f*cosf(a*5-i*1.338f)+.009f*sinf(a*11-i*.835f);
      float h=-T*.506f*cosf(pi*t)*(1+.053f*sinf(a*6)*ext);
      V local{cosf(a)*r,h,sinf(a)*r};
      float wave=curl*(sq(local.x/R)-.371f+.14f*sin(2*a)*ext);
      float roll=fold*sat(.436f+local.x/(1.75f*R));
      V q{width*local.x,scale*h+wave-.511f*roll*roll,width*local.z};
      q.x-=.092f*roll*roll;
      return Vertex{p+B*q,rgb(0xffb55c),local+Z*float(i)};
   },true);
 }
}
