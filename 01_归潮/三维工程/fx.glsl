// Match both sides of the cut through the same moving volume of cloud.
// The ice has a closed, fully rounded silhouette by the last frame of re-entry.
vec3 sharedMist(vec3 c,vec2 st,float depth){
    float z=T-82.;
    float blend=S(-1.019,-.052,z)*S(.896,.027,z);
    if(blend<=.0)return c;
    vec2 at=st+vec2(.031,-.021);
    float d=length(at);
    vec3 origin=vec3(at*1.16,1.91+.29*z);
    origin.x-=.3*z-.48*min(.0,z)*min(.0,z);
    origin.y+=.284*z+.26*z*z;
    float v=fb(origin*1.77);
    vec3 w=origin+vec3(v*.47,v*.281,v*.41);
    float f=fb(w*3.79);
    float cirrus=fb(w*13.1+vec3(.4*f));
    float filaments=noise(w*32.573+1.92*f);
    float detail=v*.508+f*.339+cirrus*.157+.091*(filaments-.51);
    float sun=exp(-1.89*length(at+vec2(.699,-.318)));
    vec3 field=mix(vec3(.064,.117,.176),vec3(.668,.894,.956),S(.259,.797,detail));
    field+=vec3(.436,.315,.161)*sun*(.39+detail);
    field+=vec3(.226,.278,.31)*exp(-9.3*d);
    float offset=(detail-.51)*.62;
    float veil=S(-1.127,-.03,z+offset)*S(.921,.007,z+offset);
    float nearField=SH==10?S(5.21,2.34,depth):S(.102,.086,depth);
    float mask=max(veil,blend*.984);
    vec3 scale=SH==10?vec3(1.232,1.244,1.254):vec3(.823,.773,.726);
    float beam=exp(-sq((.12+at.x*.381-at.y)*4.13));
    vec3 haze=field+vec3(.181,.224,.256)*beam*(.16+cirrus);
    c*=mix(vec3(1.),scale,nearField*mask);
    c=mix(c,haze*scale,mask*(1.-.917*nearField));
    return c;
}
vec3 customPost(vec3 c,vec2 uv,float depth){
 vec2 p=(uv-.5)*vec2(RES.x/RES.y,1.);
 if(SKY==0&&SH==0){
    vec3 axis=normalize(EYE);
    float tang=asin(1./length(EYE));
    float alt=acos(clamp(dot(-axis,SUN),-1.,1.))-tang;
    vec2 pt=(uv-screen(EYE+SUN))*vec2(RES.x/RES.y,1.);
    float sunray=S(-.019,.003,alt)*S(.131,.018,alt);
    float l=length(pt);
    float hr=exp(-abs(pt.y)*683.-abs(pt.x)*1.54)+.181*exp(-abs(pt.y)*115.-abs(pt.x)*4.16);
    vec3 halo=vec3(1.,.44,.151)*(.002/(.002+dot(pt,pt))+.54*hr);
    float ring=exp(-133.*abs(length(p-.74*pt)-.138))*.017;
    c+=sunray*(halo+ring*vec3(.86,.363,.213));
 }
 if(SKY==1){
 if(SH==11)c=sharedMist(c,p,depth);
 vec3 r=viewray(uv*RES);
 if(under()){
    float z=min(4.61,depth/max(.1,dot(-CAM[2],r)));
    vec3 light=normalize(vec3(-.53,.822,-.31));
    float forward=pow(sat(dot(r,light)),21.);
    float streak=0.;
    float jitter=h2(gl_FragCoord.xy+JIT*11.3);
    for(int i=0;i<26;i++){
       float along=(float(i)+jitter)/26.;
       vec3 sampleP=EYE+r*z*along;
       float h=max(.0,AUX.x-sampleP.y);
       vec2 hit=sampleP.xz+light.xz*(h/light.y);
       float shadow=S(.61,1.225,length(hit-FLOATER[3].xz));
       vec4 uv=textureLod(windMap,hit/9.7+.205,1.69);
       float caustic=max(.0,uv.a*.123+uv.r*.26);
       float gather=max(.0,beamFlux(sampleP,.76)-1.011);
       streak+=(shadow*caustic*.694+.493*gather)*exp(-h*1.12);
    }
    c+=vec3(.072,.331,.486)*streak*z*(.021+.073*forward);
    c+=vec3(.071,.274,.413)*forward*(.31+.47*cloudFlash())*S(.36,1.136,z);
    c*=1.+cloudFlash()*.68;
 }
 if(SH==13&&T>=94.25){
    vec3 org=vec3(-55.362,11.804,-66.);
    float a=.614+(T-95.65)*1.184;
    vec3 light=normalize(vec3(sin(a),-.052,cos(a)));
    vec3 eyeDir=normalize(EYE-org);
    float aperture=pow(sat(dot(eyeDir,light)),94.);
    float d=depth/max(.16,dot(r,-CAM[2]));
    float limit=min(92.,d);
    float fog=0.;
    float seed=h2(gl_FragCoord.xy+JIT*11.);
    for(int j=0;j<58;j++){
        float s=(float(j)+seed)*limit/58.;
        vec3 delta=(EYE+r*s)-org;
        float dist=length(delta);
        float k=dot(light,delta);
        float radius=length(delta-light*k);
        float ith=exp(-sq(radius/(.496+.076*abs(k)))*1.716);
        vec3 field=delta*.169-vec3(.54*T,.0,.01*T);
        float vapour=.4+.26*noise(field)+.24*noise(field*3.91)+.103*noise(field*8.43);
        fog+=ith*exp(-.076*dist)*vapour*S(.36,1.54,abs(k));
    }
    vec2 uvp=(uv-screen(org))*vec2(RES.x/RES.y,1.);
    float dist=length(uvp);
    float glow=(.136+aperture*1.23);
    float source=.00082/(.00048+dist*dist)+.41*exp(-abs(uvp.y)*516.-abs(uvp.x)*4.79);
    c+=vec3(1.,.557,.163)*(fog*limit*.00089+glow*source);
    for(int i=0;i<4;i++){
      vec3 lamp=vec3(-58.+float(i)*7.74,4.797,-64.23);
      vec2 p=(uv-screen(lamp))*vec2(RES.x/RES.y,1.);
      c+=vec3(1.,.379,.051)*.000031/(.000105+dot(p,p));
    }
    vec2 thunder=(uv-screen(vec3(-43.,21.,-147.)))*vec2(RES.x/RES.y,1.);
    c+=vec3(.17,.44,.739)*cloudFlash()*exp(-length(thunder)*3.1);
 }
 if(SH>=13&&SH<=15&&!under()){
    float limit=min(108.,depth/max(.191,dot(r,-CAM[2])));
    float steam=0.;
    float rand=h2(gl_FragCoord.xy+JIT*2.61);
    for(int i=0;i<19;i++){
        float d=(float(i)+rand)*limit/19.;
        vec3 q=EYE+r*d;
        float height=q.y-AUX.x;
        vec3 flow=q*vec3(.283,1.131,.346)-vec3(T*.784,0.,T*.167);
        float density=.61*noise(flow)+.27*noise(flow*2.68)+.12*noise(flow*5.63);
        steam+=S(.42,.69,density)*exp(-1.79*max(.0,height))*S(.04,.25,height);
    }
    float alpha=1.-exp(-steam*limit*.00241);
    vec3 steamColor=mix(vec3(.276,.17,.117),vec3(.079,.148,.219),AUX.y)*(1.+cloudFlash()*.79);
    c=mix(c,steamColor,alpha*AUX.y);
 }
 if(SH>=15){
    float limit=min(128.,depth/max(.07,dot(-CAM[2],r)));
    vec2 sunp=screen(EYE+SUN*86.);
    vec2 off=(uv-sunp)*vec2(RES.x/RES.y,1.);
    float alpha=S(105.,111.16,T);
    float v=pow(sat(dot(r,SUN)),28.);
    float mask=0.;
    for(int i=0;i<8;i++){
        float a=TAU*float(i)/8.;
        mask+=S(.89,1.,textureLod(hdr,sunp+.008*vec2(cos(a),sin(a)),1.).r);
    }
    mask*=.125*S(.0,.051,min(min(sunp.x,1.-sunp.x),min(sunp.y,1.-sunp.y)));
    float a=atan(off.y,off.x);
    float star=(exp(-567.*abs(off.y)-abs(off.x)*4.27)+.167*exp(-163.*abs(off.y)-abs(off.x)*2.73));
    float b=length(off);
    float ring=.014*exp(-abs(b-.16)*90.);
    float h=exp(-sq(b*3.31))*(.51+.226*noise(vec2(a*11.,T*.028))+.116*noise(vec2(a*29.,T*.04)));
    float flare=exp(-length(p+.344*(p-off))*17.)+.163*exp(-length(p+.646*(p-off))*31.);
    c+=vec3(.973,.483,.139)*mask*alpha*(h*.113+star*.24+ring);
    c+=vec3(.151,.267,.287)*mask*alpha*flare*.131;
    float dust=0.,light=0.;
    float seed=h2(gl_FragCoord.xy+JIT*7.);
    float last=0.;
    for(int i=0;i<24;i++){
      float d=sq((float(i)+seed)/24.)*limit;
      vec3 point=EYE+r*d;
      float height=max(.0,point.y-AUX.x);
      if(height<6.){
         vec3 g=point*vec3(.141,.509,.231)-vec3(T*.219,.014*T,.05*T);
         float f=.63*noise(g)+.25*noise(g*3.61)+.12*noise(g*8.17);
         float volume=S(.41,.74,f)*exp(-height*.956)*S(.134,.546,height);
         float sh=occ(point,vec3(.0));
         float sampleV=volume*(d-last)*.0131;
         dust+=sampleV;
         light+=sampleV*sh;
      }
      last=d;
    }
    vec3 tint=mix(vec3(.523,.32,.174),vec3(.168,.211,.253),AUX.y);
    c=c*exp(-dust)+tint*(1.-exp(-.92*light-.09*dust))*(.641+.69*v+.58*alpha);
 }
 if(SH<5||SH==9){
 float z=min(166.,depth/max(.1,dot(-CAM[2],r)));
 if(z>1.){
   float a=pow(sat(dot(SUN,r)),14.);
   vec3 dust=mix(vec3(.336,.219,.119),vec3(.87,.443,.136),a);
   float fog=0.,scatter=0.;
   float seed=h2(gl_FragCoord.xy+17.213*JIT);
   #if QUALITY>=3
   const int COUNT=43;
   #elif QUALITY>=2
   const int COUNT=28;
   #else
   const int COUNT=16;
   #endif
   float last=0.;
   for(int j=0;j<COUNT;j++){
      float x=(float(j)+.5+.57*(seed-.5))/float(COUNT);
      float th=z*x*x;
      vec3 here=EYE+r*th;
      if(here.y<9.){
        float height=max(0.,here.y);
        float y=th-last;
        vec3 p=here*vec3(.131,.631,.31)-vec3(T*.24,0.,.03*T);
        float n=noise(p*.76)*.62+noise(p*2.13)*.24+noise(p*6.51)*.14;
        float w=.023*y*exp(-height*.85)*(.032+1.84*S(.42,.71,n));
        if(height<1.91){
            vec3 flow=here*vec3(.237,3.29,.71)-vec3(.83,.156,.014)*T;
            float plume=noise(flow)*.57+.29*noise(flow*2.11)+.14*noise(flow*5.24);
            float wisp=.058*exp(-height*2.19)*S(.471,.717,plume);
            w+=y*wisp*S(.36,2.2,th);
        }
        float sun=occ(here,vec3(0.));
        fog+=w;
        scatter+=sun*w;
      }
      last=th;
   }
   c=c*exp(-fog)+dust*(1.-exp(-scatter*.84-fog*.16));
   if(SH<=4){
     vec2 src=screen(EYE+SUN);
     vec2 at=(uv-src)*vec2(RES.x/RES.y,1.);
     float radial=length(at);
     float inframe=S(.0,.073,min(min(src.x,1.-src.x),min(src.y,1.-src.y)));
     float glare=exp(-sq(3.1*radial))*(.027+.03*noise(vec2(37.*atan(at.y,at.x),.041*T)));
     float streak=exp(-abs(at.y)*516.-abs(at.x)*4.29)+.156*exp(-abs(at.y)*124.-abs(at.x)*2.38);
     c+=inframe*vec3(1.,.539,.213)*(glare+.119*streak);
   }
 }
 }
  if(SH==9&&T>72.5){
    vec3 p0=mix(vec3(4.1,47.,-7.6),vec3(-19.1,29.1,-3.6),S(72.25,76.24,T));
    vec2 entry=screen(p0)-LENS;
    vec2 end=screen(p0+vec3(37.,22.4,-7.86))-LENS;
    vec2 stretch=vec2(RES.x/RES.y,1.);
    vec2 ray=normalize(stretch*(end-entry));
    vec2 at=(uv-entry)*stretch;
    float f=dot(at,ray);
    float side=dot(at,vec2(-ray.y,ray.x));
    float rise=S(72.57,74.33,T);
    float ahead=length(at-.022*ray);
    float hot=exp(-sq(ahead/.037));
    float haze=.11*exp(-sq(ahead/.194))+.075*exp(-sq(ahead/.077));
    if(depth>21.){
       float fade=S(-.003,.118,f)*S(.796,.046,f);
       vec2 u=vec2(f*5.72-.827*T,side*23.6);
       float stratum=fb(u+vec2(1.563,2.8)+fb(u*1.167)*.967);
       float grit=fb(u*vec2(6.,3.91)-vec2(T*1.76,0.));
       float turbulence=stratum*.67+grit*.33;
       float shear=(turbulence-.473)*f*.461;
       float cone=exp(-sq((side+shear)/(.041+.076*f)));
       float rim=exp(-sq((abs(side+shear)-.006-.068*f)*142.));
       vec3 flame=vec3(1.,.263,.051)*(cone*(.221+1.68*turbulence)*fade+.547*hot);
       flame+=vec3(1.,.549,.167)*fade*rim*S(.314,.673,turbulence);
       c+=flame*rise;
    }
    c+=vec3(1.,.431,.116)*rise*(haze+.141*hot);
 }
 if(SH!=4&&SH!=11&&SH!=12&&!under()&&!(SH==13&&T>=94.25)&&!(SH==9&&T>72.49)){
 vec2 l=screen((FLOATER*vec4(0,2.994,0,1)).xyz);
 vec2 b=(uv-l)*vec2(RES.x/RES.y,1.);
 c+=vec3(1.4,.465,.064)*flasher()*(.0021/(.002+dot(b,b))+.54*exp(-abs(b.y)*433.-abs(b.x)*6.));
 }
 }
 if(SKY==3){
   vec3 rd=viewray(gl_FragCoord.xy);
   float sc=1.021-.926*U;
   float center=dot(rd,-EYE);
   float th=depth/max(.01,dot(rd,-CAM[2]));
   float begin=max(.0,center-3.15*sc);
   float finish=min(th,center+3.2*sc);
   #if QUALITY>=2
    const int N=56;
   #else
    const int N=31;
   #endif
   float jitter=h2(gl_FragCoord.xy+JIT*32.);
   float ds=max(.0,(finish-begin)/float(N));
   vec3 plume=vec3(0.);
   float pass=1.;
   float blaze=(.54+.46*S(.0,.35,U))*S(.854,.516,U);
   float condensation=S(.531,.881,U);
   float flow=Z*5.81;
   for(int i=0;i<N;i++){
      vec3 q=(EYE+rd*(begin+(float(i)+jitter)*ds))/sc;
      float radius=length(q.yz);
      float x=q.x;
      float trail=max(.0,x);
      float d=length(vec3(min(x,0.),q.yz));
      if(d>2.66+.631*trail)continue;
      vec3 field=vec3((x-flow)*.77,q.yz*1.76);
      float warp=noise(field*1.62);
      float turbulence=fb(field+vec3(.62*warp,1.129*warp,.537*warp));
      float detail=noise(field*6.+turbulence*1.36);
      float shape=1.074+.13*trail+(turbulence-.485)*(.893+.463*trail)+.149*(detail-.50);
      float edge=S(2.61+.6*trail,1.14+.216*trail,d);
      float offset=d-shape;
      float inner=exp(-abs(offset)*(.0+4.31/(1.+.41*trail)));
      float shock=exp(-sq(31.52*(d-1.337-.221*trail-.197*(turbulence-.486))))*S(.971,-.391,x);
      float mantle=exp(-abs(d-1.09)*19.21)*S(.14,-.89,x)+.283*shock;
      float grad=exp(-trail*.463)*inner;
      float heat=(grad*(.88*turbulence+.26*detail)+mantle*.69)*blaze*edge;
      heat*=.58+.77*S(.216,.71,turbulence*.61+detail*.39);
      float film=S(.17,.0,offset)*exp(-.52*trail);
      float density=(.33*film+.29*inner+.26*mantle)*(.31+.84*detail);
      float vapour=S(-.51,.48,x)*exp(-.24*max(.0,trail-.77))*S(.41,.641,turbulence)*condensation;
      density=(density*blaze+vapour*.54)*edge;
      vec3 blackBody=mix(vec3(1.13,.043,.007),vec3(4.21,.728,.061),S(.048,.398,heat));
      blackBody=mix(blackBody,vec3(8.,4.09,.976),S(.35,.73,heat));
      vec3 flux=blackBody*(heat*1.33)+vec3(.51,.677,.81)*vapour*edge;
      float rim=exp(-sq(8.21*(d-1.41-.226*trail-.47*(turbulence-.46))));
      flux+=vec3(1.11,.309,.073)*rim*blaze*S(.37,.627,turbulence)*.266;
      flux+=vec3(.936,.424,.169)*blaze*shock*.43;
      plume+=pass*flux*ds/sc;
      pass*=exp(-density*ds/sc);
   }
   c=c*pass+plume;
   c+=vec3(.194,.042,.006)*exp(-length(p-vec2(-.114,.0))*2.73)*blaze;
   c+=vec3(.087,.142,.34)*pow(sat(.411+p.y),3.)*S(.48,.84,U);
   c=sharedMist(c,p,depth);
 }
 return c;
}
