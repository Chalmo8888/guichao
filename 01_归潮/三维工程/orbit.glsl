// Orbital scale of one planetary radius, HDR radiances.
float strata(vec3 p){
 float a=.5,s=0.;
 for(int j=0;j<7;j++){
    float n=noise(p);s+=a*n;
    p=(p.yzx+vec3(4.3,12.4,18.9))*2.051;
    a*=.506;
 }
 return s;
}
float terrain(vec3 p){
 float l=strata(p*3.51+11.);
 vec3 q=p*9.3+l*1.46;
 float f=fb(q);
 float h=0.,a=.5,w=1.;
 q+=vec3(f,l,0.)*2.21;
 for(int j=0;j<7;j++){
    float b=1.-abs(2.*noise(q)-1.);
    h+=b*b*a*w;
    w=sat(b*2.);
    q=q.zxy*2.061+vec3(3.51,5.7,1.73);a*=.49;
 }
 return l*.39+f*.32+h*.29;
}
float myRing(float radius,float spread){
 float r=radius;
 float cut=S(1.247,1.262,r)*S(2.236,2.223,r);
 float edge=(1.-.949*S(1.669,1.675,r)*S(1.776,1.769,r))*(1.-.748*S(2.018,2.02,r)*S(2.049,2.047,r));
 float value=.124+.65*noise(vec2(r*13.2,1.))+.413*noise(vec2(r*79.,5.));
 value+=(noise(vec2(341.*r,12.3))-.491)*.89*(.19+.81*S(.004,.001,spread));
 value+=(noise(vec2(1963.*r,11.))-.471)*.57*S(.0013,.0001,spread);
 float filaments=.791*exp(-389.*abs(r-2.258))+.216*exp(-361.*abs(r-1.171));
 filaments+=.42*exp(-534.*abs(r-1.711))+.97*exp(-581.*abs(r-1.757));
 float veil=S(1.044,1.353,r)*S(1.831,1.457,r)*.17;
 return max(.0,pow(max(0.,value),1.68)*edge*cut+filaments+veil);
}
vec3 starCreek(vec3 r){
 vec3 s=r+vec3(.761,.316,-.33);
 float clouds=fb(s*4.56);
 float bri=exp(-abs(r.y-.37*r.x+.058+.172*(clouds-.5))*5.31);
 float dust=fb(r*11.+clouds*2.381);
 float striation=fb(s*43.+dust*3.6);
 vec3 c=vec3(.00033,.00056,.00184);
 c+=mix(vec3(.096,.186,.326),vec3(.59,.25,.103),S(.36,.62,dust))*(.014+.122*bri)*pow(sat(striation+.76*(clouds-.49)),3.42);
 vec2 q=vec2(atan(r.z,r.x),asin(r.y));
 float sf=stars(q*176.,.887)*.29+stars(q*103.,.955)*.214+stars(q*57.,.962)*.16;
 sf+=stars(q*267.,.931)*bri*.42;
 c+=sf*mix(vec3(.67,.83,1),vec3(1.,.69,.48),S(.399,.577,striation));
 return c;
}
vec3 dayColor(vec3 n,vec3 r,float night,float day,float eclipse){
 vec3 p=n;p.xz=rot(.15+.018*T)*p.xz;
 float height=terrain(p);
 float salt=S(.04,.0001,abs(height-.47));
 vec3 z=p; z.xz=rot(.018+.00097*T)*z.xz;
 float a=fb(z*58.79+height*4.32);
 float surfaceDetails=fb(z*406.+a*2.);
 float erode=fb(z*129.+height*86.6);
 vec3 c=mix(vec3(.112,.042,.016),vec3(.46,.168,.053),S(.286,.509,height));
 c=mix(c,vec3(.36,.228,.143),S(.49,.65,height));
 c=mix(c,vec3(.762,.506,.32),salt*.46);
 float sea=S(.567,.547,height-.012*a);
 float shoreline=S(.036,.0,abs(height-.541));
 vec3 land=mix(vec3(.056,.114,.082),vec3(.302,.231,.136),S(.534,.616,height));
 c=mix(c,mix(land,mix(vec3(.0023,.0196,.053),vec3(.014,.139,.192),shoreline*.65),sea),day);
 c*=.435+.39*a+.37*surfaceDetails+.21*erode;
 float lat=abs(p.y);
 c=mix(c,vec3(.66,.742,.839),day*S(.765,.963,lat+.091*erode));
 // Relative cloud altitude shears with latitude. Curl the bands near the pressure system.
 vec3 k=z*5.39;
 k.xz=rot(.105*k.y+.009*T)*k.xz;
 float v=fb(k*1.13);
 k.xz=rot(.239*(v-.5))*k.xz;
 vec2 center=k.xy-vec2(-1.8,.19);
 float vortex=1.89*exp(-dot(center,center)*.716);
 k.xy=rot(vortex)*center+vec2(-1.8,.19);
 k+=vec3(-.13,.27,.21)*v;
 float kk=fb(k*1.19+v*.54);
 float fil=fb(k*4.81+2.83*kk);
 float humid=.46*kk+.37*fil+.17*fb(k*19.1+fil*2.37);
 float cloud=S(.457,.679,humid+.002*day);
 float thin=S(.433,.576,humid-.035)*.13;
 cloud=sat(cloud+thin);
 float strength=dot(n,SUN);
 // Shade the relief along the sun tangent. Relief spans a few thousandths of the planet radius.
 vec3 eastSun=SUN;eastSun.xz=rot(.15+.018*T)*eastSun.xz;
 vec3 toward=eastSun-p*dot(eastSun,p);
 float adj=terrain(normalize(p+.00182*toward));
 float prev=terrain(normalize(p-.00182*toward));
 float hills=clamp((prev-adj)*1.381,-.156,.18);
 float ridgeShadow=1.-S(.021,.108,adj-height-.067*max(.0,strength))*.583;
 float cloudRelief=.417*fb(k*19.1+fil*2.37+vec3(.172,-.023,.104))+.34*fil+.243*kk;
 float elev=S(.39,.74,cloudRelief);
 float highFoam=S(.38,.691,humid+.113*(elev-.48));
 float shafts=S(.31,.824,.516*fb((k+.031*SUN)*1.19+v*.54)+.337*fb((k+.031*SUN)*4.81+2.83*kk)+.147*fb(k*19.1));

 cloud=sat(.82*cloud+.181*highFoam);
 c*=mix(vec3(.931,.911,.856),vec3(1.106,1.094,1.013),smoothstep(.437,.563,erode));
 float diffuse=sat(strength+(1.-day*sea)*hills*S(.0,.094,strength));
 float sunlit=S(-.162,.3,strength);
 float wp=pow(max(0.,dot(reflect(r,n),SUN)),87.);
 float fres=pow(1.-sat(-dot(n,r)),2.11);
 float sunpath=sat(dot(r,SUN));
 vec3 warmth=mix(vec3(1.81,1.331,1.071),vec3(1.49,1.55,1.62),day);
 float hShadow=.92+.22*noise(p*476.);
 vec3 col=c*warmth*hShadow*pow(diffuse,.695);
 if(day<.5){
    float mineral=fb(524.*p+.941*erode);
    col*=.724+.53*mineral;
    col+=vec3(.103,.071,.039)*salt*sat(diffuse)*pow(sat(.15+mineral),3.4);
 }
 col+=day*sea*vec3(1.,.822,.55)*wp*.88;
 col+=mix(vec3(.084,.028,.009),vec3(.004,.061,.163),day)*diffuse;
 vec3 white=mix(vec3(.923,.673,.442),vec3(1.01,1.05,1.131),day);
 float cc=(.62+fil*.51+.23*surfaceDetails);
 col*=mix(ridgeShadow,1.,day*sea);
 col*=1.-(.176+.28*day)*shafts;
 float litCloud=pow(sat(strength+.041),.65);
 col=mix(col,white*cc*litCloud*(.622+.719*elev),cloud*(.28+.683*day));
 if(day>.5){
    float litEdge=exp(-sq((strength-.041)*8.1));
    col+=vec3(.218,.084,.026)*litEdge*(.094+.47*cloud);
    float sunlight=pow(sat(dot(reflect(r,n),SUN)),238.);
    col+=vec3(1.12,.63,.29)*sunlight*sea*(.066+.54*surfaceDetails)*(1.-.76*cloud);
    col+=vec3(.016,.036,.061)*pow(1.-sat(dot(-n,r)),3.)*S(-.21,.62,strength);
 }
 col*=eclipse;
 vec3 limb=mix(vec3(.783,.254,.076),vec3(.083,.332,.737),day)*fres*sunlit;
 float arc=pow(max(0.,dot(n,normalize(SUN*.743+normalize(EYE)*.67))),5.);
 col+=limb*.469+c*.0021;
 if(SH==1||SH==8){
   float spill=exp(-3.4*abs(n.y))*(1.-S(.01,.26,diffuse))*S(-1.,.27,strength);
   col+=c*vec3(.017,.033,.058)*spill*(SH==8?1.-S(.36,.65,U):1.);
 }
 if(SH==0){
    float morning=exp(-sq((strength-.0)*18.));
    float grazing=exp(-sq((strength-.0)*51.));
    float coast=fb(p*441.+vec3(11.))*fb(p*29.7+.83);
    vec3 glow=vec3(.898,.285,.041)*(.119*morning+.312*grazing)*(.033+.95*pow(sunpath,15.));
    glow*=.18+.79*S(.31,.78,humid)+.22*erode;
    col=col*.186+glow;
    col+=vec3(.0144,.023,.041)*(.156+cloud*.53+salt*.217+.286*erode);
    col+=vec3(.775,.308,.054)*pow(coast,9.)*S(-.015,-.246,strength);
 }
 if(SH==8){
    float lon=atan(n.x,n.z)-U*.31;
    float dis=noise(vec2(lon*41.,.5));
    float str=noise(vec2(lon*692.,5.));
    float bl=abs(n.y-.039*(dis-.5));
    float entry=S(.246,.781,U)*exp(-bl*(20.+41.*str));
    col+=vec3(1.,.132,.021)*entry*(.161+1.81*pow(str,9.)+.356*dis);
 }
 return col;
}
vec3 globe(vec3 r){
 vec3 eye=EYE;vec3 c=starCreek(r);
 float day=SH==17?1.:0.;
 vec2 hit=sphere(eye,r,1.);
 float viewdist=length(eye);
 float radius=length(cross(eye,r));
 float delta=radius-1.;
 vec3 nClosest=normalize(eye-r*dot(eye,r));
 float mu=dot(nClosest,SUN);
 float rim=pow(sat(dot(r,SUN)),9.);
 float sunDist=length(SUN-r);
 float rimPower=S(-.216,.57,mu);
 if(SH==0){
    c+=vec3(.0031,.0048,.0093)*fb(r*13.21)*.29;
 }
 if(SH==0){
     float alt=acos(clamp(dot(-normalize(EYE),SUN),-1.,1.))-asin(1./length(EYE));
     c*=.61;
     vec3 star=vec3(1.,.687,.262)*(.000919/(.000163+sunDist*sunDist)+.0691*rim+9.1*exp(-sunDist*84.));
     star+=vec3(1.,.727,.381)*68.*S(.017,.014,sunDist);
     c+=star*S(-.054,.014,alt);
 }
 if(hit.x>0.){
   vec3 n=normalize(eye+hit.x*r);
   float rs=-n.y/SUN.y;
   float shadow=1.;
   if(rs>0.&&SH!=17){
     float rad=length(n+SUN*rs);
     shadow=exp(-.984*myRing(rad,.002));
     if(SH==8)shadow=mix(shadow,1.,U);
   }
   c=dayColor(n,r,0.,day,shadow);
 }
 vec3 limb=mix(vec3(.941,.354,.112),vec3(.081,.456,1.49),day);
 if(SH==0){
   float alt=acos(clamp(dot(-normalize(EYE),SUN),-1.,1.))-asin(1./length(EYE));
   float warm=S(-.207,.13,mu);
   float ar=S(-.19,-.02,alt);
   vec3 s=vec3(1.58,.42,.086)*(.103+2.24*pow(rim,4.1))*ar;
   s=mix(s,vec3(.063,.287,.571),S(.001,.021,delta)*.78);
   c+=s*(.102+warm)*(.97*exp(-498.*abs(delta))+.314*exp(-102.*abs(delta))+.076*exp(-19.*abs(delta)));
 }else{
   c+=limb*(.03+1.21*rimPower)*(.16*exp(-62.*abs(delta))+.85*exp(-298.*abs(delta))+.054*exp(-16.*abs(delta)));
   c+=vec3(.27,.444,.663)*(.2+rimPower)*exp(-538.*abs(delta-.005))*.39;
 }
 if(SH==17||SH==0)return c;
 float dist=-eye.y/r.y;
 vec3 point=eye+dist*r;
 float rad=length(point);
 float spread=min(.05,fwidth(rad));
 if(dist>.0&&(hit.x<.0||dist<hit.x)&&rad<2.92){
   float az=atan(point.x,point.z);
   float base=rad;
   float gap=1.,release=0.,stream=.0;
   if(SH==8){
      float drift=az-U*1.21-(1.95-rad)*(.64-.285*rad);
      vec2 z=vec2(cos(drift),sin(drift));
      float sector=noise(z*4.72)*.67+noise(z*12.3)*.33;
      float wake=S(.0,.54,U);
      release=S(.0,.976,U+.032*(sector-.47)*wake);
      base=rad+1.476*sq(release)*(.96+.061*sector);
      float line=fb(z*57.07+vec2(.31*rad,1.04*U));
      float grains=noise(z*868.+vec2(1.98*rad,2.6*U));
      float v=fb(z*11.+vec2(.53*rad,3.66));
      gap=1.-wake*S(.047,.74,release)*S(.721,.378,.56*line+.184*grains+.256*v);
      stream=S(.441,.741,line*.63+grains*.37)*S(.039,.39,U)*S(1.67,1.05,rad)*S(1.02,1.09,rad)*S(2.51,1.26,base);
   }
   float band=myRing(base,spread);
   float sd=length(cross(point,SUN));
   float shadow=dot(point,SUN)<0.?mix(.038,1.,S(.961,1.04,sd)):1.;
   float grain=noise(vec2(base*416.,az*691.+.471*T));
   float trailing=fb(vec2(base*217.437,az*3.61-T*.024));
   band*=.731+.611*trailing;
   band+=.461*exp(-abs(base-1.336)*874.)+.23*exp(-abs(base-1.839)*786.);
   float irid=noise(vec2(base*14.,.134));
   vec3 ice=mix(vec3(.162,.326,.506),vec3(.775,.855,.917),S(.16,.69,irid));
   ice=mix(ice,vec3(.976,.642,.358),S(1.774,2.46,base)*.68+.11);
   float back=sat(dot(r,SUN));
   ice*=.51+.42*grain+.47*irid+1.04*pow(back,4.);
   ice+=vec3(.367,.664,.899)*pow(grain,4.)*1.16;
   if(SH==8){
      float melter=S(1.636,1.01,rad)*S(.14,.592,U);
      float heat=melter*(.068+.64*sq(grain)+1.1*stream);
      ice=mix(ice,mix(vec3(.615,.166,.081),vec3(6.52,1.541,.251),heat),S(.05,.54,release));
      band=band*gap*(1.-S(.23,.97,release)*.96)+stream*.59;
      shadow=mix(shadow,1.,melter);
   }
   float od=.509+.296*pow(1.-abs(r.y),4.);
   float opacity=1.-exp(-max(.0,band)*od*2.018);
   c=mix(c,ice*shadow,opacity);
 }
 return c;
}
