vec3 space(vec3 r){
 vec3 s=r+vec3(.09,-.12,.114);
 float n=fb(s*4.+fb(s*6.));
 float dust=fb(s*12.+n*.6);
 float filament=fb(s*57.+dust*4.);
 vec3 color=vec3(.00082,.00114,.0032)+(.01+.056*dust)*mix(vec3(.125,.18,.55),vec3(.92,.35,.09),S(.32,.69,n))*S(.28,.78,n)*(.17+filament);
 return color+starfield(r)*mix(vec3(.47,.68,1.),vec3(1,.799,.66),filament);
}
uniform sampler2D saltMap,saltNorm,steelMap,steelNorm,stainMap,skyTex,planar;
uniform sampler2DShadow wideTex;
uniform mat4 BIG,FLOATER;
uniform int REFLECT;
float cloudFlash(){
 return 1.03*exp(-sq((T-94.35)*11.))+.41*exp(-sq((T-94.53)*18.))+.72*exp(-sq((T-102.75)*9.));
}
vec3 keysun(){
 return mix(vec3(5.61,2.29,.726),vec3(5.74,3.173,1.32),AUX.w)*(1.-AUX.y*.96)+vec3(.41,.6,1.)*cloudFlash();
}
vec3 skybase(vec3 r){
 vec2 q=vec2(atan(r.x,-r.z)/TAU+.5,(asin(clamp(r.y,-.9999,.9999))+.08)/(PI*.5+.08));
 vec3 c=textureLod(skyTex,q,.26).rgb;
 return c*(1.+cloudFlash()*vec3(1.29,1.8,2.4));
}
float ridges(vec2 v){
 float s=0.,a=.52;
 for(int i=0;i<8;i++){
   float n=abs(noise(v)-.5);
   s+=a*(1.-2.*n);
   v=twist*v*2.07+3.52;a*=.52;
 }
 return s;
}
vec3 localRing(vec3 r,vec3 c){
 if(SH>4&&SH!=9)return c;
 if(r.z>-.22)return c;
 float az=r.x/max(.06,-r.z);
 float el=r.y/max(.06,-r.z);
 float center=.361-.256*az-.041*az*az;
 float width=.064*(1.-.148*az);
 float w=(el-center)/width;
 if(SH==9)w+=.986*U*(.21+noise(vec2(az*16.,.23*T)));
 float cut=S(1.026,.982,abs(w))*(1.-.88*S(.604,.621,w)*S(.731,.704,w))*(1.-.69*S(-.537,-.523,w)*S(-.472,-.49,w));
 cut+=.4*S(.019,.0,abs(w-1.097))+.39*S(.012,.0,abs(w+.814));
 float a=.167+.43*noise(vec2(6.82*w,8.43))+.57*noise(vec2(33.*w,.42*az))+.436*noise(vec2(178.*w,.741*az));
 float facet=noise(vec2(53.*w,az*27.+.013*T));
 float clump=noise(vec2(168.*w+.62*facet,az*377.+.17*T));
 float density=.61+.47*facet+.376*clump;
 vec3 color=vec3(.211,.331,.44)*cut*(.092+.386*pow(a,2.69))*density;
 color+=vec3(.126,.191,.239)*pow(clump,6.)*cut*facet;
 float mask=S(.089,.326,el)*S(1.82,1.24,abs(az));
 if(SH==9){
   float k=fb(vec2(az*13.1-U*.516,18.2+w*1.14+U));
   float debris=noise(vec2(az*217.,w*25.+U*8.1));
   float breaks=S(.26,.72,.55*k+.45*debris-.634*U);
   float scatter=pow(noise(vec2(az*493.,w*76.19)),6.);
   color=(vec3(.168,.021,.009)*cut*a*breaks +vec3(1.116,.23,.026)*(cut*.226*breaks+scatter*exp(-abs(w)*1.19)*k))*(1.-S(.141,.646,U));
   color+=vec3(.73,.128,.009)*S(2.913,.0,abs(w))*(.085+.26*debris)*k*S(.421,.108,U);
 }
 return c+color*mask;
}
vec3 harborSky(vec3 r){
 vec3 c=localRing(r,skybase(r));
 if(SH==9){
   float d=fb(r*4.3+vec3(.0,.111*T,.0));
   float puff=fb(r*12.+vec3(-.12*T,.043*T,.0));
   float stratum=S(.17,.89,abs(r.y)+.34*U)*(.31+.67*d);
   float a=fb(r*2.6+vec3(.18*T,.0,.0));
   c*=.84-.48*stratum;
   c+=vec3(.72,.184,.029)*pow(sat((d*.22+.32*puff+.59*a)),3.04)*stratum;
 }
 if(r.y<.185){
   float m=atan(r.x,-r.z);
   vec3 warm=mix(vec3(.129,.084,.065),vec3(.216,.152,.113),AUX.w);
   warm=mix(warm,vec3(.061,.103,.155),AUX.y);
   for(int i=0;i<4;i++){
     float k=float(i);
     vec2 p=vec2(m*(4.+k*1.91)+k*43.,k*13.58+.12);
     float e=(.039+.115*sq(ridges(p)))*(1.-k*.2);
     e*=.91-.51*exp(-sq((m+.56)*4.))-.31*exp(-sq((m+.69)*6.));
     float face=ridges(p*1.96-vec2(r.y*6.4,r.y*3.16));
     float lit=.84-.163*k+.33*(face-.51);
     float b=fb(p*vec2(11.6,4.2)+vec2(r.y*11.,r.y*34.));
     float rid=ridges(p*vec2(5.,3.17)+vec2(-r.y*12.,r.y*25.));
     vec3 col=warm*(lit*(.61+.56*rid)+.28*(b-.41));
     col+=vec3(.211,.121,.068)*exp(-max(0.,r.y)*34.)*(1.-AUX.y);
     col+=pow(sat(dot(r,SUN)),17.)*vec3( .191,.093,.027)*(1.-AUX.y);
     float alpha=S(e+.00084,e-.0008,r.y);
     c=mix(c,col,alpha*.87);
   }
 }
 return c;
}
vec3 dustColor(vec3 r){
 float a=pow(max(0.,dot(r,SUN)),11.);
 vec3 c=mix(vec3(.218,.159,.118),vec3(.65,.406,.225),AUX.w);
 c+=a*vec3(.471,.186,.071);
 return mix(c,vec3(.104,.162,.218)*(1.+cloudFlash()*2.18),AUX.y);
}
vec3 haze(vec3 c,float dist,vec3 r){
 float k=mix(.0041,.0071,AUX.w)+.012*AUX.y;
 float sunFace=pow(max(0.,dot(r,SUN)),15.);
 float u=exp(-max(.0,(EYE+r*dist).y)*.43);
 float rho=1.-exp(-dist*k*(.68+sunFace*.33+.97*u));
 if(SH>=13){
    vec3 fog=skybase(normalize(vec3(r.x,max(.085,r.y),r.z)));
    vec3 air=mix(vec3(.084,.152,.202)*.81,vec3(.328,.219,.172),AUX.w);
    air=mix(air,.66*fog,.66*(.73+.27*AUX.y));
    float g=(.0064+.0137*AUX.y)*(.56+.79*exp(-max(.0,(EYE+r*dist).y-AUX.x)*.336));
    float alpha=1.-exp(-g*dist);
    air*=1.+.49*cloudFlash();
    return mix(c,air,alpha);
 }
 return mix(c,dustColor(r),rho);
}
float occ(vec3 p,vec3 n){
 vec3 z=(SM*vec4(p,1.)).xyz;
 if(max(abs(z.x),abs(z.y))<.993)return shad(p+n*.003,.000116);
 vec3 q=(BIG*vec4(p+n*.032,1.)).xyz*.5+.5;
 if(q.x>.999||q.y>.999||q.x<0.||q.y<0.)return 1.;
 q.z-=.000118;
 return texture(wideTex,q);
}
vec4 saltDSP(vec2 p){
 vec2 uv=p*.356;
 vec4 mat=textureLod(saltMap,uv,0.);
 vec2 edge=cell(p*1.009+.044*vec2(noise(p*6.72),noise(p*9.56)));
 float h=edge.y-edge.x;
 float ridge=S(.083,.021,h)*(.57+.42*noise(27.*p)+.144*noise(136.*p));
 float floorH=.018*(fb(p*.58)-.491)+.013*(mat.a-.483)+.004*(noise(p*92.)-.5);
 float border=.041*ridge-.017*S(.021,.0,h);
 float dist=length(p);
 float farLand=.124*(fb(p*.216)-.47)+.347*(fb(p*.077)-.51);
 floorH=mix(floorH,farLand,S(5.,24.,dist));
 border*=S(21.,3.9,dist);
 return vec4(floorH+border,ridge,h,mat.a);
}
float flasher(){
 return .012+(1.-S(55.,67.,T))*.0+S(46.,63.,T)*(.031+pow(.5+.5*cos(T*3.14159),18.));
}
uniform sampler2D swellMap,windMap,rippleMap,photonMap;
float beamFlux(vec3 p,float lod){
 vec2 uv=(p.xz+vec2(4.19,2.84))/7.4;
 vec2 inner=min(uv,1.-uv);
 vec4 field=textureLod(photonMap,uv,lod);
 float d=clamp((AUX.x-p.y-.124)/.487,.0,3.);
 vec4 w=max(vec4(0.),1.-abs(vec4(0,1,2,3)-d));
 return mix(1.,min(8.,dot(field,w)),S(.036,.157,min(inner.x,inner.y)));
}
bool under(){return SH==14&&T>=101.5;}
float seaDamping(){
 return S(.013,.73,AUX.x);
}
float surge(vec2 q){
 // Displaced edge of the rising sea, curved around the mooring.
 float x=(q.y+.27*q.x)-(T-100.547)*3.386;
 return exp(-sq(x*1.62))*S(96.,100.,T)*.166;
}
// Arrival time at each azimuth of the displacement hull, in seconds.
vec2 hullClock(vec2 dir){
 return vec2(T-100.547-.309*dot(dir,vec2(.27,1.)),T-106.311-.323*dot(dir,vec2(-.845,.55)));
}
float pulse(vec2 clock,float width){
 vec2 c=clock*width;
 vec2 v=exp(-c*c);
 return v.x+.956*v.y;
}
vec4 waves(vec2 q,float lod){
 float far0=length(EYE.xz-q);
 float wd=seaDamping();
 float storm=AUX.y;
 float e=T-91.;
 // Vector is height field, slopes in x/z and local convergence.
 vec4 a=textureLod(swellMap,q/51.2+.503,lod)*(.069+.104*storm);
 vec4 b=textureLod(windMap,q/9.7+.205,clamp(lod+2.04,.0,7.))*(.0093+.0131*storm);
 vec4 c=textureLod(rippleMap,q/1.31+.117,clamp(lod+4.92,.0,7.))*(.00092+.00079*storm);
 float s1=dot(q,vec2(-.361,-1.046))+T*1.534;
 float s2=dot(q,vec2(1.611,-.611))+T*2.06+.92;
 vec3 major=.103*vec3(sin(s1),vec2(-.361,-1.046)*cos(s1))+.071*vec3(sin(s2),vec2(1.611,-.611)*cos(s2));
 float local=S(4.,1.12,length(q));
 float gap=length(q-FLOATER[3].xz)-1.043;
 float lee=.61+.39*S(.0,.4,gap);
 vec3 drift=mix(a.xyz*.83+major*.48,a.xyz*.31+major*.91,local);
 drift*=mix(1.,.56,S(110.,118.,T));
 float ao=surge(q);
 float packet=(q.y+.27*q.x)-(T-100.547)*3.386;
 drift+=vec3(ao,-5.249*ao*packet*vec2(.27,1.));
 float R=max(.001,length(q-FLOATER[3].xz));
 float splash=S(2.73,.0,abs(gap));
 float wake=14.46*gap-4.431*T+.57*sin(atan(q.x,q.y)*7.);
 drift+=.0183*vec3(sin(wake),14.46*cos(wake)*(q-FLOATER[3].xz)/R)*splash*(.54+.46*AUX.y);
 float shore=.029+.971*wd;
 float crest=(a.w*.68+b.w*.64+c.w*.171)*wd+.42*ao;
 vec3 field=drift*wd+lee*b.xyz*shore+c.xyz*(.49+.51*wd);
 field.x+=.049*max(0.,crest)*wd;
 if(gap<2.146&&T>99.18&&T<108.25){
     vec2 dir=(q-FLOATER[3].xz)/R;
     vec2 hit=hullClock(dir);
     float rr=max(.0,gap);
     float delay=rr*.429;
     float ph=sin(12.*dir.x+20.*dir.y+6.3*T);
     float wave=pulse(hit-delay-.061+.026*ph,4.71);
     float runup=wave*exp(-3.427*rr);
     float retreat=pulse(hit-delay-.323,4.3)*exp(-2.261*rr);
     field.x+=.167*runup*(1.+.171*ph)-.057*retreat;
     field.yz+=dir*(-.671*runup+.179*retreat);
     crest+=.347*runup+.179*retreat;
 }
 field.yz*=.97+.566*sat(crest);
 return vec4(field,crest);
}
// A single clock drives the ballistic beads and the two travelling capillary waves.
// In each tile the leading front dies before it reaches the edge.
vec3 rainEvent(vec2 tile,float layer){
 vec2 key=tile+vec2(15.931,7.55)*layer;
 vec2 rnd=hash2(key);
 float rate=1.19+layer*.314+.406*h2(key+.824);
 float t=(T-91.)*rate+7.15*h2(key+1.);
 vec2 pos=(hash2(key+floor(t)*7.784)-.5)*.321;
 return vec3(.5+pos,fract(t));
}
float rainScale(float layer){return 2.781+1.763*layer;}
vec3 impactRipples(vec2 q,float layer){
 vec2 g=q*rainScale(layer)+.3671*layer;
 vec3 drop=rainEvent(floor(g),layer);
 vec2 relative=fract(g)-drop.xy;
 float time=drop.z;
 float r=length(relative);
 float gap=r-.337*pow(time,.84);
 float gain=S(.0,.064,time)*S(1.,.317,time);
 float pulse=exp(-sq(gap*35.))-exp(-sq((gap+.019)*37.));
 float tail=exp(-sq((gap+.069)*34.))-exp(-sq((gap+.085)*38.));
 float crest=(pulse+.529*tail*S(.141,.31,time))*gain;
 vec2 norm=relative/max(.001,r);
 float glint=abs(crest)*(.3+.7*sat(dot(norm,vec2(-.41,-.91))));
 return vec3(norm*crest,glint);
}
vec3 wet(vec3 q){return mix(vec3(.019,.057,.09),skybase(q)*.76,.61);}

// Optical environment seen from the vault.
vec3 horizonOre(vec3 r){
 vec3 axis=normalize(vec3(.107,-.931,-.412));
 float w=dot(axis,r)-.523;
 vec3 sun=normalize(vec3(-.641,-.239,-.823));
 float d=length(r-sun);
 vec3 c=vec3(.00064,.00152,.00262);
 if(w>0.){
    float noisev=fb(r*21.31+1.46*fb(r*3.));
    float clouds=fb(r*71.+1.36*noisev);
    c+=vec3(.482,.136,.032)*(.092+1.03*S(.54,-.744,r.x))*(.33+noisev*.67+clouds*.312)*exp(-w*8.);
    c*=.71+.41*noisev;
    c+=vec3(.479,.327,.184)*S(.36,.787,.45*noisev+.55*clouds)*(.96+clouds)*S(.46,-.961,r.x);
 }
 float arc=abs(w);
 c+=vec3(1.28,.664,.28)*(.073*exp(-21.*arc)+.32*exp(-78.*arc)+1.84*exp(-611.*arc))*(.45+.61*S(.37,-.26,r.x));
 c+=vec3(.17,.34,.529)*.51*exp(-142.*abs(w+.017));
 c+=vec3(1.,.557,.236)*(.004/(.0024+d*d)+.012*exp(-d*3.)+11.1*S(.019,.008,d));
 return c;
}
vec3 iceEnv(vec3 r){
 float warm=pow(sat(dot(r,normalize(vec3(-.47,-.54,-.696)))),5.);
 float cold=pow(sat(dot(r,normalize(vec3(.406,.46,-.8)))),5.);
 float strip=exp(-abs(r.y+.166+.29*r.x)*21.);
 vec3 env=vec3(.009,.018,.037)+vec3(.755,.392,.142)*warm+.026*vec3(.54,.76,.84);
 env+=vec3(.149,.431,.726)*cold+vec3(.28,.536,.682)*strip;
 return env;
}
vec3 crackedIce(vec3 pos,vec3 q,vec3 v,vec3 n,float shade){
 float frost0=fb(q*8.67);
 float fleck=noise(q*116.);
 float frost=S(.49,.714,frost0+.12*(noise(q*55.)-.5));
 vec3 detail=vec3(noise(q*19.7),noise(q*26.14),noise(q*33.))-.5;
 vec3 N=normalize(n+.127*detail+.087*(fleck-.5)*vec3(.64,-.761,.17));
 vec3 refd=refract(-v,N,.76335);
 vec3 specDir=reflect(-v,N);
 vec3 l=SUN;
 vec3 local=normalize(transpose(mat3(MODEL))*refd);
 float depth=clamp(-1.65*dot(normalize(q),local),.21,1.76);
 vec3 p=q+local*depth;
 float fres=.055+.945*pow5(1.-sat(dot(v,N)));
 float bulk=fb(q*4.61);
 float cloud=fb(p*8.4);
 float bubbles=noise(q*476.);
 float veins=0.,halite=0.;
 vec3 d=q*2.04;
 for(int i=0;i<5;i++){
    vec2 uv=(d.xy+d.z*.4161)+.14*vec2(noise(d*3.42),noise(d*2.4));
    vec2 z=cell(uv);
    float sl=1./(float(i)*.74+1.);
    veins+=S(.022,.0,z.y-z.x)*.862*sl;
    halite+=S(.174,.0,z.y-z.x)*sl;
    d+=local*.32;
    d=d.zxy*1.679+.384;
 }
 vec3 tint=vec3(.156,.516,.727);
 vec3 absorb=exp(-vec3(2.881,1.36,.944)*depth*(.79+.47*bulk));
 vec3 facet=normalize(mat3(MODEL)*normalize(-p+.46*detail));
 vec3 outDir=refract(refd,facet,1.31);
 if(dot(outDir,outDir)<.11)outDir=reflect(refd,facet);
 float ambientBend=fb(12.4*p+vec3(.43,.29,.67));
 vec3 transmitted=(.47*iceEnv(refd)+.83*iceEnv(outDir))*absorb*(.163+1.57*ambientBend);
 vec3 mirror=iceEnv(specDir);
 float nl=sat(dot(N,l));
 float hot=sat(dot(specDir,l));
 float sun=pow(hot,223.)*1.69+pow(hot,787.)*6.41;
 float edgeLight=pow(1.-sat(dot(N,v)),1.7);
 float gloss=.54+.53*fleck;
 vec3 body=transmitted*.46+tint*(.009+veins*.094+halite*.029+frost*.16)*
     (.18+.93*nl)*(.31+.78*shade)*(.271+fleck*.69);
 body+=tint*(.023+.284*veins+.14*halite)*pow(sat(dot(-refd,l)),4.6);
 body+=vec3(.022,.086,.139)*sq(1.-sat(dot(v,n)))*(.661+bubbles);
 body+=vec3(.374,.68,.876)*pow(bubbles,21.)*(.03+frost)*gloss;
 float internal=S(.42,.873,cloud+.236*(frost0-.36)+.082*halite);
 body+=vec3(.67,.859,.94)*internal*(.016+.29*sat(dot(N,l))+.52*veins)*(.13+.71*fleck);
 body=mix(body,mirror,fres);
 body+=vec3(.88,.948,1.)*(sun*shade+.256*nl*nl*(veins+.32*halite))*gloss;
 body+=vec3(.77,.413,.176)*pow(sat(dot(N,normalize(vec3(-.413,-.71,-.371)))),5.)*(.061+.29*edgeLight);
 body+=vec3(.171,.445,.674)*pow(sat(dot(N,normalize(vec3(-.649,.131,-.74)))),5.)*.59;
 if(length(pos)<2.86){
    body+=vec3(.504,.208,.076)*S(49.,53.,T)*S(2.91,1.12,length(pos))*sq(sat(abs(N.y)+.36*abs(N.x)))*(.22+halite*.41);
 }
 if(SH==7){
    float time=.156*noise(q*5.271);
    float stress=exp(-sq((T-57.877-time)*2.53))+.44*exp(-sq((T-58.227+time)*1.941));
    float edgeLight=S(.0,.31,halite+.561*veins);
    body+=vec3(.121,.412,.651)*stress*edgeLight*(.1+veins*.84+.193*abs(q.y));
    body+=vec3(.348,.62,.93)*sq(stress)*pow(frost0,5.17)*(.19+veins);
 }
 return body;
}

uniform sampler2D probeTex;
vec3 probeSample(vec3 r,float roughness){
 vec3 d=abs(r);vec2 uv;int face;
 if(d.x>d.y&&d.x>d.z){
    uv=vec2(r.z*sign(r.x),r.y)/d.x;face=r.x>.0?0:1;
 }else if(d.y>d.z){
    uv=vec2(-r.x*sign(r.y),-r.z)/d.y;face=r.y>.0?2:3;
 }else{
    uv=vec2(-r.x*sign(r.z),r.y)/d.z;face=r.z>.0?4:5;
 }
 vec2 tile=vec2(face%3,face/3);
 vec4 reflected=textureLod(probeTex,(tile+clamp(uv*.5+.5,.002,.998))/vec2(3.,2.),roughness);
 vec3 sky=harborSky(r);
 if(r.y<.0)sky=mix(sky,vec3(.31,.176,.106)*(.52+.56*noise(r.xz*17.)),S(.0,-.28,r.y));
 return mix(sky,reflected.xyz,reflected.a);
}
vec3 waterOptics(vec3 p,vec3 n,vec3 r,int k,vec3 q){
 float nv=sat(dot(n,-r));
 vec3 rd=reflect(r,n);
 vec3 rt=refract(r,n,.7499);
 float fres=.021+.979*pow5(1.-nv);
 vec3 ref=probeSample(rd,.7);
 vec3 spec=vec3(1.,.77,.387);
 spec*=8.86*pow(sat(dot(rd,SUN)),471.)+.21*pow(sat(dot(rd,SUN)),36.);
 // Long source reflection above the dry dock
 vec3 axis=normalize(vec3(-.63,.593,-.798));
 spec+=vec3(1.32,2.17,2.71)*exp(-24.*abs(rd.y-.436))*pow(sat(dot(axis,rd)),4.);
 spec+=vec3(1.63,2.12,2.44)*pow(sat(dot(normalize(vec3(.833,.213,.471)),rd)),257.);
 spec+=vec3(.48,.986,1.273)*pow(sat(rd.y),14.);
 vec3 trans;
 if(k==24||k==28){
    vec3 exitN=normalize(n-2.*rt*dot(n,rt));
    vec3 b=refract(rt,-exitN,1.3332);
    // Refract at the entrance and the opposite interface for three colour bands.
    vec3 redRay=refract(r,n,1./1.331);
    vec3 blueRay=refract(r,n,1./1.341);
    vec3 outR=normalize(n-2.*redRay*dot(n,redRay));
    vec3 outB=normalize(n-2.*blueRay*dot(n,blueRay));
    vec3 t1=probeSample(b,.19);
    trans=vec3(probeSample(refract(redRay,-outR,1.331),.217).r,t1.g,probeSample(refract(blueRay,-outB,1.341),.217).b);
    trans*=vec3(.856,.974,1.01);
    vec3 internal=reflect(rt,exitN);
    vec3 out2=normalize(exitN-2.*internal*dot(internal,exitN));
    vec3 back=refract(internal,-out2,1.3332);
    float inside=.02+.738*pow(1.-nv,4.8);
    if(length(back)>.01)trans=mix(trans,probeSample(back,.76),inside);
    float gilding=exp(-sq((nv-.272)*12.3))*pow(sat(dot(n,normalize(vec3(-.91,.241,.19)))),4.19);
    spec+=vec3(1.276,.697,.176)*gilding;
    spec+=vec3(.112,.131,.157)*exp(-sq((nv-.196)*17.))/max(.19,nv);
    float h=sat(dot(-r,normalize(vec3(.0,.26,1.))));
    trans+=vec3(.033,.069,.091)*pow(1.-nv,.637);
    trans+=vec3(.069,.139,.216)*S(.84,.0,nv)*(.4+h);
    trans+=vec3(.173,.316,.434)*S(.64,.436,nv)*S(.046,.32,nv)*(.33+.57*S(.21,-.81,n.y));
    trans*=1.-.43*exp(-sq((nv-.407)*16.));
    fres=.13+.87*pow(1.-nv,2.67);
 }else{
    // Refract the red enamel rendered at the same instant. The bent
    // secondary ray is traced down to the plane of the hatch.
    vec2 su=screen(p);
    vec3 hit=p+rt*min(.025,max(.0001,q.y)/max(.14,-rt.y));
    vec2 sv=screen(hit);
    vec3 floorTex=textureLod(planar,sv,.17).rgb;
    floorTex*=vec3(1.43,1.16,1.12);
    vec3 sky=probeSample(normalize(rt-.53*n),.55);
    float grazing=pow(1.-nv,2.81);
    vec3 pale=vec3(.61,.813,1.03);
    trans=floorTex*vec3(1.37,.841,.83)+.003*pale;
    float salience=pow(sat(dot(rd,normalize(vec3(-.258,.411,-.921)))),112.);
    if(k==25||k==29){
       float ran=noise(q.xz*821.);
       float irid=.77+.09*ran;
       fres=.014+.523*pow(1.-nv,4.83);
       float t=T-87.79;
       float radial=length(q.xz);
       float compression=cos((radial-.043*t)*826.);
       float energy=S(.05,.243,t)*S(2.07,.46,t);
       trans*=.851+.22*ran+.156*compression*energy;
       float d=radial-.043*t;
       float focal=exp(-88.*abs(d))*pow(sat(.5+.5*cos(826.*d+.96)),4.);
       trans+=vec3(.117,.048,.016)*focal*energy;
       float pool=S(.0,.0004,q.y);
       ref*=.476+.52*pool;
       float sheen=exp(-sq((nv-.046)*15.292));
       trans+=vec3(.111,.117,.133)*sheen;
       spec=spec*.137+vec3(.40,.266,.124)*salience+.009*pale*pow(1.-nv,1.83);
       spec*=irid;
    }else{
       float h=sat(q.y*127.);
       float caust=pow(sat(dot(rt,normalize(vec3(.13,-.53,-.78)))),91.);
       trans=mix(trans,sky*vec3(.526,.631,.711),sat(.233+.186*rt.y));
       float striation=pow(sat(dot(rd,normalize(vec3(-.866,.17,-.61)))),78.);
       float skybox=exp(-sq((rd.y-.136)*32.));
       spec+=vec3(4.7,3.33,1.269)*striation;
       spec+=vec3(.613,.859,1.42)*skybox*S(.481,-.67,rd.x);
       float side=sin(411.*q.x+217.*q.y+124.*q.z);
       trans*=.86+.14*side+.16*sat(2.34*n.y);
       if(k==26||k==30){
         trans+=vec3(.134,.16,.191)*pow(1.-nv,2.3);
         float rim=exp(-sq((nv-.248)*8.2));
         trans*=1.-.42*rim;
         float flag=S(.117,.056,abs(rd.x-.183*rd.y-.412));
         trans*=1.-.61*flag;
         spec+=vec3(.194,.253,.31)*exp(-sq((rd.y+.114)*44.))*grazing;
         fres*=.84;
       }
       trans+=pale*(.008+.13*caust+.008*abs(n.x));
       fres=.047+.92*grazing;
       spec*=.388;
       spec+=vec3(.47,.732,.881)*(.081*salience+pow(1.-nv,6.31)*.484);
       spec+=vec3(.327,.612,.842)*.381*exp(-abs(rd.x+.493)*56.)*S(-.72,.49,rd.y);
       spec+=vec3(.51,.792,.917)*.62*exp(-abs(rd.y+.072)*58.)*h;
       if(k==27){float z=S(.00084,.0034,q.y);trans=mix(floorTex*1.142,trans,z);spec*=.25+.75*z;}
       if(k==30)spec+=vec3(.33,.512,.7)*.33*pow(1.-nv,1.3);
    }
 }
 return mix(trans,ref*1.27,fres)+spec+.006*vec3(.14,.64,.91);
}


vec3 thaw(vec3 r,vec3 n){
   float nv=sat(dot(n,-r));
   vec3 rd=reflect(r,n);
   vec3 rt=refract(r,n,.7499);
   vec3 exitN=normalize(n-2.*rt*dot(n,rt));
   vec3 b=refract(rt,-exitN,1.3332);
   vec3 a=normalize(vec3(-.51,.43,-.76));
   vec3 light=normalize(vec3(.41,.43,.67));
   float fres=.074+.926*pow(1.-nv,2.81);
   vec3 sky=vec3(.184,.314,.446)+vec3(.771,.658,.483)*pow(sat(dot(rd,a)),4.);
   vec3 water=vec3(.118,.217,.312)*(.28+fb(b*5.227+T*.137));
   water+=vec3(.16,.264,.343)*S(-.34,.39,b.y)+vec3(.51,.299,.134)*pow(sat(dot(b,a)),14.);
   vec3 col=mix(water,sky,fres);
   col+=vec3(.303,.571,.769)*S(.63,.33,nv)*S(.041,.29,nv);
   col+=vec3(1.431,1.69,1.834)*exp(-19.*abs(rd.y-.416))*pow(sat(dot(light,rd)),3.);
   col+=vec3(1.41,1.91,2.17)*pow(sat(dot(normalize(vec3(.73,.285,-.44)),rd)),79.);
   col+=vec3(1.31,.746,.163)*pow(sat(dot(a,rd)),156.);
   return col;
}
