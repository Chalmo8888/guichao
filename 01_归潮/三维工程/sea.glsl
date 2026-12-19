// Light transmission in the final few centimetres of a breaking crest.
vec3 scatterWater(vec3 p,vec3 rd,float t){
 float d=max(.0,AUX.x-p.y);
 float sun=pow(sat(dot(rd,normalize(vec3(-.421,.767,-.551)))),12.);
 vec2 q=p.xz+vec2(.32,.71)*t;
 float y=length(p.xz-FLOATER[3].xz);
 float shade=S(.47,1.37,y+.4*d);
 float ray=.41+.34*fb(q*.9)+.21*sun;
 return vec3(.0011,.013,.021)+vec3(.009,.074,.119)*ray*shade*exp(-d*1.217);
}
vec3 bendSeabed(vec3 p,vec3 rd,vec3 n,float t){
 vec3 dir=refract(rd,-n,1.3333);
 float snell=S(.014,.091,dot(dir,dir));
 vec3 ray=normalize(dir+vec3(.0001));
 vec3 cover=vec3(.004,.027,.046)*(.5+.49*sat(n.y));
 vec3 key=normalize(vec3(-.418,.761,-.39));
 float sun=sat(dot(ray,key));
 float side=pow(sun,19.);
 vec3 sky=vec3(.137,.37,.519)*(.631+.35*ray.y)+vec3(.813,1.22,1.411)*side;
 vec2 uv=p.xz*.27;
 float froth=fb(p.xz*7.3+vec2(T*.5,T*.33));
 float sheen=pow(sat(dot(reflect(rd,-n),key)),6.);
 vec3 c=mix(cover,sky,snell);
 c+=vec3(.067,.166,.18)*S(.639,.84,froth)*.63;
 c*=.66+.097*sheen+.34*noise(p.xz*7.+.109*T);
 c*=.48+.52*S(.826,1.31,length(p.xz));
 return c*exp(-vec3(.79,.41,.376)*t)+scatterWater(p,rd,t)*(1.-exp(-.51*t));
}
vec3 surfaceWater(vec3 p,vec3 r,float d){
 vec2 q=p.xz;
 float storm=AUX.y,level=AUX.x,tm=T-91.;
 float rain=AUX.z;
 float lod=log2(max(.21,d*.012));
 vec4 sw=waves(q,lod);
 vec2 splash=vec2(0.);
 float ring=.0;
 if(rain>.0&&d<33.){
   for(int j=0;j<3;j++){
      vec3 ripple=impactRipples(q,float(j));
      float amp=rain*S(30.,3.,d)/(1.+.34*float(j));
      splash+=amp*ripple.xy;
      ring+=ripple.z*amp;
   }
 }
 vec3 n=normalize(vec3(-sw.y-.248*splash.x,1.,-sw.z-.248*splash.y));
 if(under())return bendSeabed(p,r,n,d);
 float wet=seaDamping();
 float fade=exp(-.019*d);
 float shadow=occ(p+vec3(0,.033,0),n);
 vec3 up=vec3(.0,1.,.0);
 vec3 tiny=textureLod(rippleMap,(q*.873+q.yx*vec2(-.37,.37))/.43+.177,clamp(log2(max(.17,d*.51)),.0,7.)).xyz;
 n=normalize(n-vec3(tiny.y,0,tiny.z)*(.00032+.00027*storm));
 float nv=sat(dot(n,-r));
 vec3 rr=reflect(r,n);
 vec3 down=reflect(r,up);
 float nl=sat(dot(n,SUN));
 float fres=.026+.974*pow5(1.-nv);
 // Limit sampling over the back of a crest.
 vec3 bounce=normalize(vec3(rr.x,abs(rr.y)*.71+.025,rr.z));
 vec3 sky=skybase(bounce);
 vec3 horizon=skybase(normalize(vec3(rr.x,.091,rr.z)));
 float sunFacing=pow(sat(dot(rr,SUN)),9.);
 float heat=sat(dot(rr,SUN));
 vec3 env=mix(horizon*.46,sky,.57+.41*S(.03,.257,rr.y));
 float gap=length(q-FLOATER[3].xz)-1.046;
 float reach=clamp(length(q)-.66,.06,d*1.42);
 vec2 planarUV=screen(p);
 vec3 flatRay=normalize(vec3(rr.x,-abs(rr.y),rr.z));
 vec3 target=p+flatRay*min(reach,d*.25);
 vec2 offset=screen(target)-planarUV;
 vec2 uv=planarUV+offset*vec2(.88,1.12);
 vec4 reflection=textureLod(planar,uv,clamp(.41+log2(1.+.098*d)+abs(offset.x)*11.,.0,5.));
 float limits=S(.0,.014,min(min(uv.x,uv.y),min(1.-uv.y,1.-uv.x)));
 // The reflection buffer is already premultiplied.
 float alpha=limits*sat(reflection.a);
 vec3 ref=env*(1.-alpha)+reflection.xyz*limits;
 vec3 foamLight=mix(vec3(.226,.266,.29),vec3(.137,.218,.317),storm);
 float underneath=S(.04,.69,gap);
 float contact=S(-.043,.47,gap);
 float turb=fb(q*1.21-vec2(.67,.51)*tm);
 float face=pow(sat(dot(r,SUN)),7.);
 vec3 teal=mix(vec3(.0068,.075,.099),vec3(.0028,.031,.048),storm);
 teal*=.47+.69*turb+.24*shadow;
 float transmission=S(-.077,.237,sw.x)+.76*sat(sw.w);
 teal+=vec3(.007,.057,.062)*transmission*(.32+.63*face+.493*nl+.114*storm);
 teal*=.217+.783*contact;
 float shal=S(.31,.002,level);
 if(shal>.0){
    vec3 refracted=refract(r,n,.75);
    vec2 landing=q+refracted.xz*max(.002,p.y)/max(.15,-refracted.y);
    vec3 bed=pow(texture(saltMap,landing*.356).rgb,vec3(2.2));
    vec4 h=saltDSP(landing);
    float depth=max(.0,p.y-h.x);
    bed=mix(bed,vec3(.491,.391,.313),.69*h.y);
    vec3 sand=bed*vec3(.106,.178,.29)*(.377+.42*shadow+.36*noise(landing*311.))*(.31+.69*contact);
    teal=mix(teal,sand*exp(-depth*18.)+teal*(1.-exp(-depth*13.)),shal);
 }
 vec3 col=mix(teal,ref,clamp(fres+.047+.036*storm,.0,.965));
 float glints=(pow(heat,1621.)*3.94+pow(heat,486.)*.286+pow(heat,116.)*.031);
 col+=keysun()*glints*(.052+shadow*.948)*(1.-alpha*.91)*(1.-.947*storm);
 col+=(SH==13?.148:.061)*ring*vec3(.52,.793,1.)*(1.+cloudFlash());
 if(SH==13&&T>=94.25){
    // Glints from the four point sources follow the azimuth of the real dock.
    vec2 path=normalize(p.xz-EYE.xz);
    float flicker=.31+.69*noise(vec2(dot(q,vec2(2.,.6)),dot(q,vec2(-5.17,26.1))-T*3.71));
    float moon=0.;
    for(int i=0;i<4;i++){
       vec3 lamp=vec3(-58.+float(i)*7.74,4.797,-64.23);
       vec3 toLight=normalize(lamp-p);
       vec2 skew=normalize(path+.147*n.xz+.02*(noise(q*7.71-T)-.5));
       float az=1.-sat(dot(skew,normalize(lamp.xz-EYE.xz)));
       float h=.073+sw.z*.677+dot(splash,vec2(.06,.437));
       float rim=dot(rr,toLight);
       float align=exp(-az*2534.);
       moon+=align*(.021+.46*pow(sat(rim+h*.32),92.))*S(.0,.44,dot(toLight.xz,path));
    }
    vec3 v2=vec3(-55.362,11.804,-66.)-p;
    float bearing=1.-dot(path,normalize(vec2(-55.362,-66.)-EYE.xz));
    float phase=.614+(T-95.65)*1.184;
    float gain=pow(sat(dot(normalize(-v2.xz),vec2(sin(phase),cos(phase)))),84.);
    float lamp=exp(-bearing*893.)*(.078+.19*gain)*S(.07,.271,dot(path,normalize(v2.xz)));
    col+=vec3(1.,.417,.096)*(lamp+.677*moon)*flicker;
    float electric=exp(-117.*(1.-dot(path,normalize(vec2(-42.,-154.)-EYE.xz))));
    col+=vec3(.26,.532,.96)*cloudFlash()*electric*(.056+.707*flicker)*(.32+.68*sat(rr.y*5.614));
 }
 if(SH==13&&T<94.25){
    float face=pow(sat(dot(rr,normalize(vec3(.611,.411,-.67)))),14.);
    float sheen=pow(sat(dot(rr,normalize(vec3(-.59,.183,-.82)))),12.);
    col+=vec3(.134,.223,.361)*face*(.096+.71*ring)*(.24+.57*shadow);
    col+=vec3(.42,.144,.034)*sheen*(.116+.92*ring);
 }
 vec2 adv=q-vec2(.15,.37)*tm;
 vec2 cur=adv+vec2(.61*noise(adv*1.342),.53*noise(adv*2.33));
 float drift=fb(cur*3.81)+.21*fb(cur*12.426);
 float bubbles=noise(cur*84.);
 float pockets=cell(cur*37.).x;
 float edges=S(.133,.005,abs(pockets-.247));
 float lace=drift+.15*noise(cur*28.4)+.132*bubbles;
 float wash=exp(-max(0.,gap)*4.31)*(.56+.46*storm);
 float gradient=sw.w*.97+sw.x*1.08;
 float head=S(.193,.663,gradient+.47*(turb-.51));
 float foam=wet*S(.825,.987,lace-.24+wash*.62+head*.384);
 foam+=wet*S(.6,.79,lace)*sat(.26*head+.33*wash);
 foam+=wet*.57*S(.051,.0,abs(gap+(.21*drift-.136)))*(.41+bubbles*.67);
 // Foam hangs back after the crest, forming thin streaks and irregular islands.
 vec2 driftAxis=mat2(.914,-.406,.406,.914)*(q-vec2(.27,.72)*tm);
 vec2 spun=driftAxis*vec2(4.37,1.673)+vec2(.573,.49)*noise(cur*5.44);
 float streaks=fb(spun)+.138*fb(spun*3.11);
 float fleck=S(.547,.714,streaks+.061*edges);
 float cap=S(.187,.422,sw.w*.829+.52*sw.x+.086*drift);
 float trail=cap*fleck*wet*storm*S(52.,11.,d);
 foam+=trail*(.046+.61*fleck+.187*edges);
 float tide=.0;
 if(gap<1.877){
    vec2 dir=normalize(q-FLOATER[3].xz);
    vec2 hit=hullClock(dir);
    float swash=max(.0,gap);
    float spike=exp(-swash*2.31)*pulse(hit-.066-.42*swash,3.67);
    float after=exp(-swash*1.87)*pulse(hit-.342-.57*swash,2.71);
    float tight=exp(-swash*5.713)*(.3+.7*storm);
    float aeration=wet*S(.511,.869,lace-.154+.296*edges);
    float ripple=1.-S(.028,.177,abs(swash-.267-.13*streaks));
    foam+=aeration*(tight*.284+.19*ripple*storm+1.247*spike+.721*after);
    tide=tight*wet+.83*spike+.64*after;
 }
 float mixFroth=sat(foam)*(.52+.39*bubbles+.37*edges);
 vec3 white=foamLight*(.72+.31*noise(cur*17.36)+.477*edges)+keysun()*(shadow*.193*nl);
 white+=vec3(.04,.07,.071)*tide*(.78+.92*edges);
 col+=vec3(.002,.034,.039)*tide*(.32+.78*streaks);
 col=mix(col,white,clamp(mixFroth*fade,.0,1.));
 col+=vec3(.193,.326,.52)*cloudFlash()*(.096+.71*fres);
 col*=1.-.45*S(.138,.0,abs(gap));
 col=haze(col,d,r);
 vec3 line=mix(dustColor(r)*.647,skybase(normalize(vec3(r.x,.016,r.z)))*.64,.611);
 return mix(col,line,S(97.,239.,d));
}
