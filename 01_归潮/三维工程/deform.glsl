// Crown and wave packet on the hatch
vec3 shape(vec3 p,int k){
 float t=max(0.,T-87.79);
 float u=p.y,a=atan(p.z,p.x);
 vec2 dir=p.xz;
 float rim=.44*sin(9.*a+.71)+.27*sin(15.*a+1.28)+.24*sin(21.*a-.107)+.13*sin(33.*a);
 float pulses=sin(9.*a+rim*.89+1.46*sin(3.*a+.44)+.12*cos(13.*a)+1.32*t);
 if(k==25){
    float r=u*(.0012+.062*pow(S(.0,1.82,t),.33))*(1.+.024*rim+.008*sin(26.*a+.34)+.029*cos(4.*a-.99)+.037*(noise(dir*8.7)-.5));
    float w=r-.043*t+.0003*sin(3.*a+2.)+(noise(p.xz*3.77+vec2(.056*t))-.5)*.000326;
    float z=.00079+.000146*rim*u*u;
    z+=.000833*cos(826.*w)*exp(-82.*abs(w))*S(.0,.262,t)*S(2.03,.451,t);
    float h=t-.841;
    float v=r-.048*h;
    z+=.00059*cos(764.*v)*exp(-89.*abs(v))*S(.0,.213,h)*S(1.718,.448,h);
    z+=.00063*exp(-abs(.817-u)*18.)*S(1.465,.25,t);
    z+=.000077*(noise(p.xz*r*133.+vec2(t*1.365,t*.913))-.5)*S(3.26,.56,t);
    float e=length(r*dir-vec2(.01,-.004))-max(.0,t-1.646)*.052;
    z+=.00048*cos(831.*e)*exp(-92.*abs(e))*S(1.63,1.77,t)*S(2.99,1.84,t);
    float b=length(r*dir-vec2(-.023,.018))-max(.0,t-2.359)*.073;
    z+=.00056*cos(914.*b)*exp(-117.*abs(b))*S(2.34,2.47,t)*S(3.38,2.48,t);
    float c=length(r*dir-vec2(.023,-.016))-max(.0,t-2.883)*.065;
    z+=.00047*cos(910.*c)*exp(-96.*abs(c))*S(2.88,2.978,t);
    z=max(z,.00014);
    z+=.000271*S(.0,.61,t)*exp(-abs(.951-u)*42.)*(.37+.63*noise(dir*37.));
    z*=S(.0,.104,t)*(1.-S(.872,1.,u));
    return vec3(dir.x*r,z,dir.y*r);
 }
 if(k==26||k==30){
    float A=S(.0,.264,t)*S(.791,.266,t);
    float phase=9.*a+.61*sin(3.*a+.736)+.37*cos(5.*a)+t;
    float s=.5+.5*cos(phase);
    float cap=.28*cos(3.*a+.72)+.15*sin(4.*a+7.5*t);
    float gob=pow(sat(s),2.93+.89*sin(3.*a));
    float f=.5+.41*(s-.47)+.11*rim+cap*.71+gob*.27*S(.114,.29,t);
    float h=mix(.0062,.0163,sat(f))*(.961+.072*rim+.096*cos(5.*a-3.*t));
    float y=sin(u*PI);
    float base=.0036+.0147*pow(S(.0,.768,t),.371);
    float scoop=A*(.00481+.00058*rim+.00064*sin(4.*a)+.00171*gob);
    float drift=A*(.00186*cos(4.*a+3.71*t)+.00031*sin(16.*a+.234)+.00055*rim);
    float extent=.00017+A*h;
    float r=base+.00143*cos(u*PI)+scoop*sq(y)+drift;
    r+=.00034*sin(19.*a+11.*y+4.*t)*A*sq(y)*sin(u*TAU);
    r+=.0009*A*sin(u*TAU+.14)*sq(y);
    float z=.00017+A*h*y;
    if(k==30){
        float radius=A*(.00037+.00073*gob+.00022*(1.+rim)+.00024*pow(sat(cos(20.*a+1.62)),3.29));
        r=base+scoop+drift+radius*cos(u*TAU);
        z=extent+radius*sin(u*TAU);
    }
    return vec3(dir.x*r,z,dir.y*r);
 }
 float g=S(.491,.895,t)*S(1.319,.896,t);
 float kappa=S(.052,.38,u);
 float r=(.0147*exp(-5.63*pow(u,.76))+.00153+.00139*exp(-sq((u-.880)*9.62)))*sqrt(max(0.,1.-sq(max(0.,u-.852)/.148)))*(.42+.58*g);
 float h=.0201*u*g*(1.+.002*rim);r+=.00046*sin(7.*a+11.*u+t*7.17)*g*sq(1.-u);
 return vec3(dir.x*r+.00264*g*u,h,dir.y*r+.0018*g*sq(u));
}
void deform(inout vec3 p,inout vec3 n,inout vec3 c,inout vec3 b){
 if(b.x==34.){
    vec2 dir=p.xz;
    float u=p.y;
    vec2 clock=hullClock(dir);
    float s=T<104.?clock.x:clock.y;
    float rnd=noise(dir*8.57);
    float curl=noise(dir*32.783);
    float teeth=noise(dir*76.71);
    float tear=S(.386,.627,.53*rnd+.29*curl+.18*teeth);
    float age=s-.165*rnd-.056*curl;
    float age0=clamp(age,.0,.73);
    float front=S(-.072,.139,age)*S(.662,.324,age);
    float velocity=.513+1.594*rnd+.428*curl+.66*teeth;
    float elev=max(.0,age0*(velocity-4.905*age0));
    float lip=front*(.029+.073*tear+elev*.483)*(.52+.51*curl);
    float dist=.022+(.04+.114*curl)*u+.525*u*u*age0+.17*tear*age0*sqrt(u);
    float disp=.036*front*(noise(dir*37.91-vec2(7.17*T,u*5.78))-.5);
    vec2 pos=FLOATER[3].xz+dir*(1.052+dist+disp)+vec2(.141*age0*u,0.)+u*(curl-.5)*.093*vec2(dir.y,-dir.x);
    vec4 sw=waves(pos,-1.31);
    float head=.036*curl*front;
    float y=sw.x+AUX.x-.044*(1.-u)+u*(lip+head+disp)-.064*(1.-front);
    y-=.011*noise(dir*42.1+u*4.)+.061*pow(u,4.)*(1.-teeth);
    p=vec3(pos.x,y,pos.y);
    c=vec3(u,front,tear);
    n=normalize(vec3(-dir.x,.24+u,-dir.y));
    return;
 }
 if(b.x==31.){
    vec2 aim=normalize(-CAM[2].xz);
    vec2 right=vec2(-aim.y,aim.x);
    float z=.766*(exp(6.36*p.z)-1.)-(under()?3.:.54);
    float x=(1.46+abs(z)*1.83)*p.x;
    vec2 w=EYE.xz+aim*z+right*x;
    vec4 sw=waves(w,-2.13+log2(max(1.,abs(z)*.089)));
    p=vec3(w.x,sw.x+AUX.x,w.y);
    n=normalize(vec3(-sw.y,1.,-sw.z));
    c=vec3(sw.w,sw.x,0.);
 }
 if(b.x==8.){p+=(hash3(p*72.)-.5)*.01;if(SH>=13)p.y-=S(91.16,94.4,T)*.081;}
 if(b.x>8.5&&b.x<9.5){vec4 h=saltDSP(p.xz);p.y=h.x;c=h.yzw;}
 if((b.x>24.5&&b.x<27.5)||b.x==30.){
    int k=int(b.x+.5);
    vec2 dir=rot(.00271)*p.xz;
    vec3 a=shape(vec3(dir.x,p.y,dir.y),k);
    vec3 d=shape(vec3(p.x,p.y+.001,p.z),k);
    p=shape(p,k);
    n=normalize(cross(a-p,d-p));
 }
 if(b.x==4.&&SKY==3){
    float melt=S(80.687,81.986,T);
    vec3 dir=normalize(p);
    float jitter=sin(6.7*dir.x+2.*T)*sin(8.9*dir.y+4.5*dir.z+4.*T);
    float scalar=1.+.128*jitter*(1.-melt)+.023*dir.x*dir.z;
    p=mix(p,dir*vec3(.986,1.053,.986)*scalar,melt);
    n=normalize(mix(n,dir,melt));
 }
 if(b.x==24.){
    float d=.018*sin(7.*T+3.*p.y)+.009*cos(19.*T+6.*p.x+2.*p.y);
    p*=(1.+d);n=normalize(n+.013*vec3(cos(p.y*7.+T*5.),sin(p.x*8.+T*3.),.0));
 }
}
