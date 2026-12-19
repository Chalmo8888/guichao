#version 430
uniform float T,U,Z,FOC,NEAR,FAR,FOCUS,AP;
uniform int SH,SKY;
uniform vec2 RES,JIT,LENS;
uniform vec4 AUX;
uniform vec3 EYE,SUN;
uniform mat3 CAM;
uniform mat4 VP,SM,MODEL;
uniform sampler2D noiseTex;
uniform sampler2DShadow shadowTex;
const float PI=3.14159265359, TAU=6.28318530718;
#define sat(x) clamp(x,0.,1.)
#define S(a,b,x) smoothstep(0.,1.,((x)-(a))/((b)-(a)))
#define mix3(a,b,c) mix(vec3(a),vec3(b),c)
float sq(float a){return a*a;}
float pow5(float a){float b=a*a;return b*b*a;}
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 hash2(vec2 p){vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.xx+p3.yz)*p3.zy);}
vec3 hash3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
const mat2 twist=mat2(.8,-.6,.6,.8);
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return textureLod(noiseTex,(i+f+.5)/512.,0.).r;
}
float noise(vec3 p){
 vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 vec2 k=textureLod(noiseTex,(i.xy+vec2(37,17)*i.z+f.xy+.5)/512.,0.).rg;
 return mix(k.x,k.y,f.z);
}
float fb(vec2 p){
 float s=.5*noise(p);p=twist*p*2.03+7.;s+=.25*noise(p);p=twist*p*2.02+7.;s+=.125*noise(p);p=twist*p*2.04+7.;s+=.0625*noise(p);p=twist*p*2.02+7.;return s+.03125*noise(p);
}
float fb(vec3 p){
 float s=.5*noise(p);p=p.yzx*2.05+7.;s+=.25*noise(p);p=p.yzx*2.01+7.;s+=.125*noise(p);p=p.yzx*2.03+7.;s+=.0625*noise(p);p=p.yzx*2.02+7.;return s+.03125*noise(p);
}
vec2 cell(vec2 p){
 vec2 n=floor(p),f=fract(p);vec2 res=vec2(4);
 for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
 vec2 o=vec2(i,j);vec2 v=o+hash2(n+o)-f;float d=dot(v,v);
 if(d<res.x){res.y=res.x;res.x=d;}else if(d<res.y)res.y=d;}
 return sqrt(res);
}
float shad(vec3 p,float bias){
 vec3 st=(SM*vec4(p,1.)).xyz*.5+.5;
 if(any(lessThan(st,vec3(0.)))||any(greaterThan(st,vec3(1.))))return 1.;
 st.z-=bias;
 vec2 k=vec2(.65,.36)/vec2(textureSize(shadowTex,0));
 return .25*(texture(shadowTex,st+vec3(k,0))+texture(shadowTex,st-vec3(k,0))+texture(shadowTex,st+vec3(k.y,-k.x,0))+texture(shadowTex,st-vec3(k.y,-k.x,0)));
}
vec3 viewray(vec2 st){return normalize(CAM*vec3(((st+JIT)/RES-.5-LENS)*vec2(RES.x/RES.y,1.),-FOC));}
vec2 screen(vec3 p){vec4 q=VP*vec4(p,1.);return q.xy/q.w*.5+.5;}
float linearz(float d){return (NEAR*FAR)/(FAR-d*(FAR-NEAR));}
float devicez(float z){return (FAR-FAR*NEAR/max(NEAR,z))/(FAR-NEAR);}
vec2 sphere(vec3 ro,vec3 rd,float radius){
 float b=dot(ro,rd),d=b*b-dot(ro,ro)+radius*radius;
 if(d<0.)return vec2(-1.);
 return vec2(-b-sqrt(d),-b+sqrt(d));
}
vec3 brdf(vec3 n,vec3 v,vec3 l,vec3 al,float rough,float metal){
 float nv=max(.001,dot(n,v)),nl=max(0.,dot(n,l));
 vec3 h=normalize(l+v);float nh=max(0.,dot(n,h)),hv=max(0.,dot(h,v));
 float a2=pow(max(.048,rough),4.);
 float D=a2/(PI*sq(nh*nh*(a2-1.)+1.)+.0000001);
 float k=sq(rough+1.)*.125;
 float vis=.25/((nv*(1.-k)+k)*(nl*(1.-k)+k));
 vec3 f0=mix(vec3(.044),al,metal);
 vec3 F=mix(f0,vec3(1),pow5(1.-hv));
 return nl*((1.-metal)*al*(1.-F)+min(vec3(14.),PI*D*vis*F));
}
float stars(vec2 q,float k){
 vec2 i=floor(q);vec2 h=hash2(i);vec2 d=fract(q)-.13-.74*h;
 float m=h2(i-77.);float w=.034+.095*sq(h.x);
 return S(k,1.,m)*(exp(-dot(d,d)/(w*w))+.04*exp(-length(d)*8.))*(.17+4.*pow(h.y,8.));
}
float starfield(vec3 rd){
 vec2 q=vec2(atan(rd.z,rd.x),asin(rd.y));
 return stars(q*178.,.928)+stars(q*73.,.935)+stars(q*31.,.965);
}
float seg(vec2 p,vec2 a,vec2 b){
 vec2 pa=p-a,ba=b-a;return length(pa-ba*sat(dot(pa,ba)/max(dot(ba,ba),1e-6)));
}
float capsule(vec3 p,vec3 a,vec3 b,float r){
 vec3 pa=p-a,ba=b-a;return length(pa-ba*sat(dot(pa,ba)/max(dot(ba,ba),1e-6)))-r;
}
float streaks(vec2 st,vec2 vel,vec2 dims,float count,float width){
 vec2 p=st*dims; p.x-=p.y*vel.x;float k=floor(p.x);
 p.y+=h1(k+21.)*58.+T*vel.y*(.86+.25*h1(k));
 vec2 i=floor(p);vec2 h=hash2(i);
 vec2 q=fract(p)-vec2(.12+h.x*.76,.5);
 return S(width,.0,abs(q.x))*S(.41,.0,abs(q.y))*(h.y>1.-count?1.:0.);
}
