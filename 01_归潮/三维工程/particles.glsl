uniform mat4 BUBOLD,BUBNOW;
out vec2 UVP;
flat out vec3 intensity;
flat out float kind;
flat out vec3 seedP;
vec3 iceTrajectory(float a,float r,float start,float t,float drift,vec3 seed){
 float s=sat((t-start)/(.533+.238*seed.z));
 float drop=s*s;
 float angle=a+.866*t+.696*drop;
 float rad=mix(r,.805,drop);
 return vec3(rad*sin(angle),drift*(.034+drop*.42)+.028*sin(angle*3.+seed.x*TAU)*s,rad*cos(angle));
}
void main(){
 int i=gl_VertexID/6,tri=gl_VertexID-i*6;
 vec2 corners[6]=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1));
 UVP=corners[tri];
 float id=float(i);
 vec3 seed=hash3(vec3(id,16.724,7.96));
 vec3 h=hash3(seed*79.3+.129);
 vec3 q=hash3(h*41.18);
 vec3 p=vec3(0.),tail=vec3(0.);
 vec3 light=vec3(0.);
 float radius=.001;
 kind=0.;seedP=seed;
 if(SH>=2&&SH<=4){
    // Salt picked up in intermittent gusts. The particles are occluded by the hull and chains.
    float age=fract(seed.x+.14*T*(.684+.86*q.x));
    float span=SH==4?6.36:(SH==3?18.43:24.63);
    vec2 place=vec2(seed.y-.5,seed.z-.5)*span;
    float speed=.31+.68*q.y;
    vec2 wind=vec2(1.06,.221)*speed*(T-28.);
    place+=wind+vec2(.09,.153)*sin(h.x*TAU+1.72*T);
    place=mod(place-EYE.xz+.5*span,span)+EYE.xz-.5*span;
    float phase=sin(h.x*TAU+2.4*T+1.63*h.y);
    float lift=(SH==4?3.97:.137+3.12*sq(h.x))*sq(q.z);
    float lev=.029+(.67+.22*phase+.193*q.y)*lift+.082*sq(sin(4.897*T+TAU*q.z));
    p=vec3(place.x,lev,place.y);
    float near=length(EYE-p);
    vec3 dir=normalize(p-EYE);
    float spark=pow(sat(.53+.474*cos(T*(2.31+4.73*q.y)+TAU*q.z)),8.7);
    float sun=pow(sat(dot(dir,SUN)),6.);
    float cloud=.19+.81*S(.39,.703,noise(vec3(place.x*.36-T*.7,place.y*.71,lev*1.32)));
    float breeze=step(.0,age)*S(.0,.173,age)*S(1.,.796,age);
    float shadow=occ(p,vec3(.0));
    float glow=(.42+spark*.83)*(.21+1.498*sun)*(.18+.82*shadow);
    float gust=cloud*glow*breeze*(.121+sq(q.y)*1.38);
    light=vec3(.93,.617,.312)*gust*S(.107,.421,near)*S(12.,6.23,near);
    radius=.00045+.00196*pow(h.z,2.);
    tail=p-vec3(.0066*speed,.00098*phase,.00154*speed);
    kind=5.;
 }else if(SH==8){
    float a=TAU*seed.x;
    float r=1.246+seed.y*.991;
    float start=.031+.22*noise(vec2(sin(a),cos(a))*6.)+.27*h.y;
    float dt=.0019+.014*h.z*h.z;
    p=iceTrajectory(a,r,start,U,h.x-.5,q);
    tail=iceTrajectory(a,r,start,U-dt,h.x-.5,q);
    float glow=S(1.54,1.001,length(p))*S(start,start+.317,U);
    light=mix(vec3(.196,.303,.422),vec3(5.8,1.34,.187),glow)*(.11+.89*pow(h.z,3.))*(.019+.98*S(start,start+.11,U));
    radius=.00026+.00082*pow(seed.z,6.);
    kind=1.;
 }else if(SH==5||SH==6||SH==7){
    p=(seed-.5)*vec3(63.,14.,54.)+vec3(0,1.,-12.);
    p+=vec3(.27,.02,-.236)*(T-51.)*(.51+h.x);
    float near=length(EYE-p);
    float m=S(.0,2.,length(p));
    float spark=pow(.5+.5*sin(2.94*T+h.x*TAU),27.);
    light=mix(vec3(.181,.416,.677),vec3(1.,.713,.395),q.x)*(.091+.69*q.z+spark*2.88)*m;
    radius=(.0041+.026*pow(h.x,6.))*S(.021,.847,near);
    tail=p;
    if(SH==7&&i>=15328){
        float age=T-57.432-2.077*sq(seed.x);
        float spread=max(.0,age);
        float d=seed.y*TAU;
        float z=1.21*(h.x-.5);
        vec3 norm=normalize(vec3(cos(d),sin(d),z));
        float scale=.621+spread*(.31+1.11*q.x);
        float follow=T-.541*spread*seed.z;
        vec3 origin=vec3(0.,-7.34*sq(S(59.18,62.88,follow)),-.13-12.4*sq(S(57.,63.,follow)));
        p=origin+norm*scale;
        vec3 vel=norm*(.21+.64*q.x)+vec3(0.,.5,1.3)*seed.z;
        tail=p-.029*vel;
        float halo=S(.061,.391,age)*S(3.63,1.316,age);
        float lightness=pow(q.z,8.);
        light=mix(vec3(.27,.653,1.),vec3(1.,.743,.477),pow(seed.y,3.))*halo*(.151+2.13*lightness);
        radius=.00079+.0041*h.y*h.y;
        if(i>31642){
           light*=.041;
           radius*=9.13;
        }
        kind=5.;
        light*=S(.314,1.9,length(p-EYE));
    }
 }
 else if(SH==9){
    float age=fract(seed.x+Z*(.062+.059*h.y));
    float dist=52.+q.x*164.;
    float y=2.63*(1.-age)-.14;
    float x=(seed.y-.5)*3.37+.624*y-.554;
    float z=.217+1.27*seed.z+.196*y;
    float weight=.19+.91*pow(h.x,4.);
    p=vec3(x,y,-z)*dist;
    tail=p+vec3(.52+.094*q.z,1.,-.241)*dist*(.21+.38*h.z)*weight;
    radius=dist*.0186*weight;
    light=vec3(1.,.283,.058)*S(.04,.36,age)*S(.021,.11,y)*(.121+.879*weight);
    if(i==0||i>=630){
        float ft=S(72.25,76.24,T);
        p=mix(vec3(4.1,47.,-7.6),vec3(-19.1,29.1,-3.6),ft);
        tail=p+vec3(37.,22.4,-7.86);
        radius=1.138;light=vec3(2.34,.591,.119)*S(71.93,73.09,T);
        if(i>=630){
           float tick=T-72.46;
           float dt=fract(h.x+tick*(.326+1.83*seed.z));
           vec3 axis=vec3(37.,22.4,-7.86);
           vec3 orth=normalize(cross(axis,vec3(.13,1.,.51)));
           vec3 lat=normalize(cross(orth,axis));
           float theta=TAU*h.y;
           vec3 normal=cos(theta)*orth+sin(theta)*lat;
           float lengthStart=.019+dt*dt*(.16+q.z*.91);
           p+=axis*lengthStart+normal*(.093+sq(q.x)*(1.06*dt+.161))*dt*3.41;
           tail=p+axis*(.006+sq(dt)*(.046+sq(h.x)*.069))+.05*dt*normal;
           float size=pow(seed.x,3.);
           light*=S(72.711,73.947,T)*S(.0,.131,dt)*S(.91,.071,dt)*(.294+2.32*size)*(.41+.59*sin(3.486*T+h.z*6.28));
           radius=.0111+.0747*size;
           kind=1.;
        }
    }
    if(i<630)kind=2.;
 }else if(SH==10){
    float age=fract(seed.x+Z*(.74+.391*h.y));
    float scale=1.021-.926*U;
    float az=TAU*q.y;
    float dx=-.481+9.6*age*age;
    float rad=.84+age*(.56+1.74*h.z);
    vec3 train=vec3(dx,cos(az)*rad,sin(az)*rad);
    p=scale*train;
    tail=p-vec3(.059+age*1.15,cos(az)*.041,sin(az)*.046)*scale;
    radius=scale*(.002+.023*pow(seed.z,6.));
    light=vec3(3.4,1.06,.143)*(.16+2.4*pow(q.x,4.))*(.29+.71*S(.061,.43,U))*S(.914,.671,U)*S(.913,.28,age)*S(.0,.23,age);
    kind=1.;
 }else if(under()){
    float age=fract(h.y+(T-101.5)*(.159+.72*q.z));
    vec3 a=vec3(-.662,.398,1.141);
    vec3 source=(FLOATER*vec4(a,1.)).xyz;
    float g=age;
    p=vec3((seed.x-.5)*7.1,-.18+2.319*age,(seed.z-.5)*6.+.67);
    if(i<1942){
       float ang=6.283*h.z;
       float span=.166+(.21+.584*age)*sq(seed.y)+.12*sin(g*4.1);
       p=source+vec3(cos(ang)*span,-1.051+1.844*age,sin(ang)*span);
    }
    float sec=T-101.5;
    p+=vec3(.151*age+.062*sin(8.7*sec+seed.z*4.),.054*sin(h.x*12.+T*5.4),.084*cos(5.1*sec+seed.y*7.)-.063*age);
    float s=pow(seed.x,5.7);
    float agg=S(.0,.23,age)*S(.99,.69,age);
    float dist=length(EYE-p);
    float part=S(.116,.396,dist)*S(4.9,.61,dist);
    float mote=pow(seed.y,3.);
    float v=mote*.062*(.49+.61*noise(p*21.+T));
    radius=mix(.00042,.00169,seed.x);
    light=vec3(.268,.73,1.)*(v+.026)*part*agg;
    if(i<2140||seed.z>.968){
        radius=.00088+.00781*s;
        light=vec3(.26,.671,.992)*(.171+.61*h.y)*part*agg;
        kind=4.;
    }
    if(i>1260&&i<1580){
        // Trim glints trailing from the immersed foot of the buoy.
        float ang=TAU*seed.x;
        p=FLOATER[3].xyz+vec3(cos(ang)*(1.01+.31*seed.z),-.248+.76*age,sin(ang)*(1.01+.31*seed.z));
        radius=.0019+.0054*q.x;
        light=vec3(.421,.713,1.)*(.184+.72*h.y)*agg;
        kind=4.;
    }
    if(i>=2300&&i<2920){
       // Pockets of air escape from four actual chain links as they pull tight.
       int vent=i%4;
       float z=fract(h.y+(T-101.5)*(.552+.483*seed.z));
       float amp=.037+.161*z;
       vec2 drift=vec2(sin(T*8.1+q.z*TAU+11.*z),sin(T*6.61+q.y*TAU-7.2*z));
       vec3 origin=mix(BUBNOW[vent].xyz,BUBOLD[vent].xyz,S(.0,.883,z));
       float cluster=.17+.83*pow(.5+.5*sin((T-z*1.17)*9.81+float(vent)*1.32),3.);
       p=origin+vec3(.143*z+amp*(seed.x-.5)+drift.x*.012,z*(.818+.34*q.x),amp*(seed.z-.5)+drift.y*.016);
       radius=.00106+.0096*pow(h.z,3.37);
       float energy=S(.0,.11,z)*S(.974,.382,z)*S(.17,.66,distance(EYE,p))*cluster;
       light=vec3(.377,.74,.983)*energy*(.136+.81*q.x)*(.48+.51*beamFlux(p,1.));
       kind=4.;
    }
    if(p.y>AUX.x-.013)light=vec3(0.);
    tail=p-vec3(.0,.00036,.0);
 }else if(SH>=13&&SH<=16){
    float rain=AUX.z;
    float aft=AUX.w;
    vec3 cold=vec3(.396,.643,.879)*(1.+cloudFlash()*.52);
    vec3 lit=mix(cold,vec3(.779,.686,.544),aft);
    float e=T-91.;
    if(SH>=14&&SH<=15&&i>=17800&&i<23780){
        if(T<=99.17||T>=108.25){gl_Position=vec4(2.);intensity=vec3(0.);return;}
        // Fast water travelling around the hull. Neighbouring drops are launched
        // by one lobe of the spray sheet, then separate under gravity and wind.
        float sprayID=floor(float(i-17800)/22.);
        vec3 sample0=hash3(vec3(sprayID,11.36,94.86));
        float ang=TAU*sample0.x+.114*(seed.y-.5);
        vec2 dir=vec2(cos(ang),sin(ang));
        vec2 hit=hullClock(dir);
        float tm=T<104.?hit.x:hit.y;
        float release=tm-.373*sq(sample0.y)-.089*(h.y-.5);
        float v=(.69+2.797*pow(sample0.z,1.871))*(.59+.63*q.z);
        float life=v*.2039+.083;
        float t=clamp(release,.0,life);
        float age=t/life;
        float vel=.161+.763*seed.x+.318*v;
        vec2 drift=vec2(.41*t*t,-.093*t*t);
        vec2 origin=FLOATER[3].xz+dir*(1.031+.059*q.x+t*vel)+drift;
        vec4 sw=waves(origin,-1.21);
        float yy=(1.-age)*.095+v*t-4.905*t*t;
        float foam=sw.x+.161;
        float support=.57*sw.x+.49*max(sw.x-.073,.0);
        p=vec3(origin.x,AUX.x+support+yy,origin.y);
        float size=pow(seed.z,2.371);
        radius=(.0022+.016*size)*(.483+.57*sample0.y);
        vec2 vector=dir*vel+.73*vec2(t,-.23*t);
        tail=p-vec3(vector.x,v-9.81*t,vector.y)*(.006+.011*h.z);
        float alpha=S(.0,.044,release)*S(1.,.56,age);
        float shininess=.21+.77*pow(seed.y,2.31);
        light=lit*(.236+.529*q.x)*alpha*shininess;
        kind=5.;
        if(seed.z<.184){
            radius=.027+.066*seed.x;
            light*=.043*(.42+1.13*seed.y);
            kind=0.;
        }
    }else if((SH==16&&i<1569)||(SH!=16&&i<4891)){
        // Different lifetimes for fine spray, wind-torn foam and impact sparks.
        float age=fract(seed.x+e*(.986+1.58*h.y));
        vec2 dir=vec2(cos(TAU*seed.y),sin(TAU*seed.y));
        vec2 origin=FLOATER[3].xz+dir*(1.034+.687*q.y*q.y+age*(.184+.377*h.x));
        vec4 sw=waves(origin,-1.21);
        float a=sw.w*.643+.411*sw.x;
        float foamy=S(-.073,.301,a+.287*h.z);
        float drift=S(.086,.85,AUX.x)*(.171+.73*AUX.y);
        float launch=(.027+.521*pow(seed.z,2.72))*drift*foamy;
        float yy=4.*launch*age*(1.-age);
        p=vec3(origin.x+.153*age,sw.x+AUX.x+yy-.009,origin.y);
        radius=.0013+.012*pow(q.x,1.81);
        tail=p-vec3(.002,launch*.193*(.5-age),.002);
        float alpha=S(.0,.13,age)*S(.963,.427,age)*S(.0,.046,launch);
        light=lit*(.077+.463*pow(h.z,3.))*alpha;
        kind=5.;
        if(SH==13||i>2635){
            int j=SH==13?i:(i-2636);
            float layer=float((j/3)%2);
            float gridSize=rainScale(layer);
            int width=SH==13?28:19;
            vec2 cellID=floor(EYE.xz*gridSize+.3671*layer)+vec2((j/6)%width,(j/6)/width)-float(width/2);
            vec3 hit=rainEvent(cellID,layer);
            vec2 g=(cellID+hit.xy-.3671*layer)/gridSize;
            float y=AUX.x+waves(g,-.68).x;
            float a=(hit.z-.014*seed.z)*3.07;
            float hn=(.011+.084*pow(q.z,2.74))*rain;
            float wind=.011*a*a;
            p=vec3(g.x+wind,y+4.*hn*a*(1.-a),g.y)+vec3(dir.x,0,dir.y)*(.003+.041*a);
            tail=p+vec3(-.00094,.342*hn*(a-.5),0.);
            float back=sat(dot(normalize(p-EYE),vec3(.608,.247,-.754)));
            light=lit*rain*(.093+.52*h.y)*S(.0,.081,a)*S(1.,.572,a)*(.81+.771*back);
            radius=.00097+.00307*h.x;kind=0.;
        }
    }else{
        // Drops are in world space. Particles pass behind hull, chain and bell.
        float width=i<10878?7.31:23.17;
        float height=i<10878?5.74:12.563;
        float speed=6.36+6.279*seed.y;
        vec3 velocity=vec3(2.116+1.15*h.x,-speed,-.33+.74*q.x);
        vec3 span=vec3(width,height,width);
        vec3 box=vec3(EYE.x,AUX.x+height*.39,EYE.z);
        vec3 loc=seed*span+e*velocity;
        loc.x+=.271*sin(e*2.19+q.z*5.71);
        p=mod(loc-box+span*.5,span)+box-span*.5;
        radius=.00074+.00181*sq(q.z);
        float dst=distance(p,EYE);
        tail=p-(.0046+.0086*h.z)*velocity;
        float gl=pow(h.x,2.81);
        float density=rain*.736+.174;
        float strength=(.121+.362*gl)*rain*S(.244,.785,dst)*S(.0,.096,p.y-AUX.x);
        float mask=S(.0,.14,density-seed.z*.68);
        float wind=S(2.37,.22,dst);
        radius*=1.+wind*1.51;
        light=lit*mask*strength*(1.-.83*wind);
        kind=3.;
    }
 }else{gl_Position=vec4(2,2,2,1);intensity=vec3(0.);return;}
 vec4 pos=VP*vec4(p,1.);
 if(pos.w<NEAR||dot(light,light)<.000024){
    gl_Position=vec4(2,2,2,1);intensity=vec3(0.);return;
 }
 vec4 last=VP*vec4(tail,1.);
 if(SH>=13&&(pos.w<.142||last.w<.142||abs(pos.x)>1.591*pos.w||abs(pos.y)>1.83*pos.w)){
    gl_Position=vec4(2,2,2,1);intensity=vec3(0.);return;
 }
 float w=radius*FOC*RES.y/pos.w;
 float wid=max(1.15,w);
 vec2 dir=(pos.xy/pos.w-last.xy/last.w)*RES*.5;
 vec2 right=length(dir)<.05?vec2(1.,0.):normalize(dir);
 vec2 v=vec2(-right.y,right.x);
 vec2 quad=right*wid*UVP.x+v*wid*UVP.y+(UVP.x-1.)*.5*dir;
 pos.xy+=2.*(quad-JIT)/RES*pos.w;
 intensity=light*min(1.,w/wid);
 gl_Position=pos;
}