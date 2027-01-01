// Небо, Земля, облака и космос одним шейдером: высота h в км от 0 до 36000
import * as T from './node_modules/three/build/three.module.js';
export const SUN=new T.Vector3(.55,.62,.56).normalize();
export function makeSky(w,h){
 const u={h:{value:1},inv:{value:new T.Matrix4()},cp:{value:new T.Vector3()},sun:{value:SUN},belts:{value:0},time:{value:0},px:{value:.001},tilt:{value:0},night:{value:0}};
 const mat=new T.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:`varying vec2 v;void main(){v=position.xy;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:`
 precision highp float;varying vec2 v;uniform float h,belts,time,px,tilt,night;uniform mat4 inv;uniform vec3 cp,sun;const float R=6371.;
 float H(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*1.7+p.y);}
 float N(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H(i),H(i+vec2(1,0)),f.x),mix(H(i+vec2(0,1)),H(i+vec2(1,1)),f.x),f.y);}
 float F(vec2 p,int n){float a=.5,s=0.;for(int i=0;i<7;i++){if(i>=n)break;s+=a*N(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
 vec3 ground(vec2 q,float fp,out float sea){
  float c=F(q/1900.+vec2(3.27,1.61),6)+.16*exp(-dot(q,q)/160000.)-.42*smoothstep(0.,22.,q.x-8.+10.*(F(q/16.+3.,4)-.5))*exp(-dot(q,q)/120000.);
  float d=F(q/60.+5.,5)-.5;c+=d*.05;float land=smoothstep(.497,.503,c);sea=1.-land;
  vec3 oc=mix(vec3(.012,.07,.17),vec3(.03,.24,.34),smoothstep(.44,.5,c));
  float dry=F(q/1300.+9.,4),m=F(q/260.+2.,5);
  vec3 g=mix(vec3(.11,.27,.08),vec3(.50,.40,.20),smoothstep(.46,.68,dry));g=mix(g,vec3(.20,.17,.12),smoothstep(.56,.72,m)*.8);
  float k=(1.-smoothstep(.25,1.2,fp))*(1.-smoothstep(5.,20.,h));if(k>0.){vec2 r=mat2(.94,.34,-.34,.94)*q*1.15;vec2 id=floor(r);float a=H(id),b=H(id+3.7);vec3 fl=mix(vec3(.15,.33,.08),vec3(.46,.50,.17),a);fl=mix(fl,vec3(.28,.20,.11),step(.86,b));vec2 e=abs(fract(r)-.5);fl*=1.-.35*smoothstep(.45,.49,max(e.x,e.y));g=mix(g,fl,k*.75*(1.-smoothstep(.56,.72,m)));}
  float city=exp(-dot(q,q)/16.)+.6*exp(-dot(q-vec2(-38.,22.),q-vec2(-38.,22.))/40.);vec2 cb=abs(fract(q*3.)-.5);float st=mix(.5,smoothstep(.34,.44,max(cb.x,cb.y)),1.-smoothstep(.05,.3,fp));g=mix(g,mix(vec3(.40,.39,.38),vec3(.33,.33,.34),st),min(1.,city*1.3));
  float wd=F(q/13.+8.,5);g*=.72+.62*wd;g=mix(g,vec3(.07,.17,.06),smoothstep(.52,.62,F(q/21.+4.,5))*.6);float rv=abs(F(q/34.+12.,5)-.5);land*=smoothstep(.003,.006+.0004*fp,rv);sea=1.-land;oc+=vec3(.05,.12,.10)*smoothstep(.40,.5,c);
  return mix(oc,g,land);}
 void main(){vec4 p=inv*vec4(v,1.,1.);vec3 d=normalize(p.xyz/p.w-cp);if(tilt>0.){float ct=cos(tilt),sn=sin(tilt);d=vec3(d.x,d.y*ct+d.z*sn,-d.y*sn+d.z*ct);}
  float b=-d.y*(R+h),k=2.*R*h+h*h,disc=b*b-k;vec3 col;float dip=acos(R/(R+h)),el=asin(clamp(d.y,-1.,1.))+dip;
  float black=smoothstep(9.,42.,h);vec3 zen=mix(vec3(.16,.42,.86),vec3(.002,.004,.012),black);
  float lim=sqrt(k);float sc=mix(.34,clamp(42./max(lim,1.),.0016,.3),smoothstep(4.,60.,h));
  vec3 hor=mix(vec3(.80,.90,.98),vec3(.36,.62,.98),smoothstep(12.,60.,h));
  if(b>0.&&disc>0.){float t=k/(b+sqrt(disc));vec2 q=d.xz*t;vec3 n=normalize(vec3(q.x,0.,q.y)/R+vec3(0.,sqrt(max(0.,1.-dot(q,q)/(R*R))),0.));
   float fp=t*px/max(.08,-d.y);float sea;col=ground(q,fp,sea);float li=.22+1.55*max(0.,dot(n,sun));
   vec3 r=reflect(d,n);col+=sea*vec3(1.,.9,.7)*pow(max(0.,dot(r,sun)),60.)*.8;
   if(h>2.6){float ca=smoothstep(.50,.72,F(q/520.+vec2(time*.002,4.),6)+.22*(F(q/38.,5)-.5))*.95;float keep=mix(.55,1.,smoothstep(3.,80.,h));
     if(h<120.){float l2=smoothstep(.56,.74,F(q/9.+2.,5)*.72+.28*F(q/70.+1.,3));ca=max(ca*keep,l2*(1.-smoothstep(40.,120.,h)));}
     vec2 so=sun.xz*(h<60.?2.2:30.);col*=1.-.35*smoothstep(.5,.75,F((q+so)/520.+vec2(time*.002,4.),4));col=mix(col,vec3(1.02,1.03,1.06),ca);}
   col*=li;float path=(1.-exp(-h/7.))*7./max(.02,-d.y);float fog=1.-exp(-path/mix(120.,105.,smoothstep(0.,30.,h)));col=mix(col,mix(hor,vec3(.40,.62,.90),smoothstep(1.5,9.,h))*.95,clamp(fog,0.,.96)*mix(1.,.42,smoothstep(45.,140.,h)));
   float rim=pow(1.-max(0.,dot(n,-d)),3.);col+=vec3(.16,.40,.9)*rim*smoothstep(200.,4000.,h)*li*.7;
   if(night>0.){vec2 g1=q/9.,gi=floor(g1);float pop=(.12+smoothstep(.40,.64,F(q/420.+3.,5)))*(1.-.5*sea);float pt=pow(H(gi),5.)*smoothstep(.5,.1,length(fract(g1)-.5));vec2 g2=q/3.2;float pf=pow(H(floor(g2)),14.)*smoothstep(.5,.1,length(fract(g2)-.5));vec3 li2=vec3(1.6,1.0,.45)*(pt*4.+pf*5.+.10)*pop*pop*(1.-.8*clamp(path*.05,0.,.7));col=mix(col,col*vec3(.030,.040,.075)+li2,night);}
   float edge=smoothstep(0.,px*3.2,-el);col=mix(mix(zen+hor*mix(.95,1.25,black),vec3(.10,.55,.34),night),col,edge);
  }else{float e=max(el,0.);float a=exp(-e/sc);col=zen+mix(hor,vec3(.10,.55,.34)*(.7+.6*F(vec2(d.x*30.,time*.3),3)),night)*a*mix(.95,1.25,black);
   if(h<2.4){float t=(2.6-h)/max(d.y,.03);vec2 q=d.xz*t;float c=smoothstep(.50,.78,F(q/2.1+vec2(time*.004,1.),5));col=mix(col,vec3(1.,1.,1.02),c*exp(-t/26.)*.95);}
   if(black>0.){vec3 g=d*190.;vec3 id=floor(g);float s=H(id.xy+id.z*17.3);vec3 f=fract(g)-.5;float st=step(.985,s)*smoothstep(.30,.0,length(f))*(.35+1.5*fract(s*913.));col+=st*black*(1.-a)*vec3(.9,.95,1.1);
     float mw=F(d.xy*4.+d.z*3.,5);col+=vec3(.05,.05,.09)*smoothstep(.45,.8,mw)*exp(-pow(dot(d,normalize(vec3(.4,.5,-.75))),2.)*9.)*black;}
   float s=max(0.,dot(d,sun))*(1.-night);col+=vec3(1.,.93,.78)*(pow(s,2600.)*14.+pow(s,mix(60.,420.,black))*.5);}
  if(belts>0.){float w=sin(d.y*9.+sin(d.x*5.+time*.5)*.8+time*.35);float g=pow(max(0.,w),6.)*.5+pow(max(0.,sin(d.y*14.-d.x*3.+time*.5)),10.)*.4;col+=belts*g*mix(vec3(.55,.18,.85),vec3(.15,.75,.65),.5+.5*sin(d.x*4.))*.42;}
  col=pow(max(col,0.),vec3(1.75));gl_FragColor=vec4(col,1.);}`});
 const sc=new T.Scene();const q=new T.Mesh(new T.PlaneGeometry(2,2),mat);q.frustumCulled=false;sc.add(q);
 const rt=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false});
 const m2=new T.MeshBasicMaterial({map:rt.texture,depthTest:false,depthWrite:false,toneMapped:false});const s2=new T.Scene();const q2=new T.Mesh(new T.PlaneGeometry(2,2),m2);q2.frustumCulled=false;s2.add(q2);const oc=new T.OrthographicCamera(-1,1,1,-1,0,1);
 return {u,draw(r,cam){cam.updateMatrixWorld();u.cp.value.setFromMatrixPosition(cam.matrixWorld);u.inv.value.copy(cam.matrixWorld).multiply(cam.projectionMatrixInverse);u.px.value=2*Math.tan(cam.fov*Math.PI/360)/h;const tm=r.toneMapping;r.toneMapping=T.NoToneMapping;r.setRenderTarget(rt);r.render(sc,oc);r.setRenderTarget(null);r.toneMapping=tm;r.render(s2,oc);}};
}
