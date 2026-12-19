uniform vec3 BOBBASE;
vec3 groundMaterial(vec3 p,vec3 r,vec3 data){
 vec2 uv=p.xz*.356;
 vec2 world=p.xz;
 float rad=max(abs(world.x),abs(world.y));
 float afar=S(2.5,17.,length(p.xz));
 uv+=afar*.57*vec2(noise(world*.42),noise(world*.326+1.3));
 vec4 tex=texture(saltMap,uv);
 vec4 packedN=texture(saltNorm,uv);
 float glitter=noise(p.xz*612.);
 float detail=noise(p.xz*267.);
 float ridge=data.x;
 vec2 cr=cell(world*.726+.18*fb(world*1.35));
 ridge=mix(ridge,.86*S(.11,.0,cr.y-cr.x),afar);
 float f=fb(p.xz*6.);
 vec3 flatN=normalize(cross(dFdx(p),dFdy(p)));
 if(flatN.y<0.)flatN=-flatN;
 vec3 rn=(packedN.xyz*2.-1.).xzy;rn.z*=-1.;
 vec3 n=normalize(mix(flatN,vec3(0,1,0),.384)+vec3(rn.x,0.,rn.z)*(.113+.27*ridge)+vec3(glitter-.5,0,detail-.5)*.108);
 float d=length(EYE-p);
 n=normalize(n+afar*.26*vec3(fb(world*1.27)-.49,0,fb(world*.937+2.3)-.49));
 float shadow=occ(p,n);
 float ao=.326+.674*packedN.a;
 float oc=1.-.89*exp(-max(0.,length(p.xz)-.919)*9.);
 float mid=fb(p.xz*.45);
 float cover=sat(.11+.89*ridge+.41*f+.18*mid);
 vec3 al=mix(pow(tex.rgb,vec3(2.2))*vec3(1.09,1.48,1.67),vec3(.809,.718,.533),cover);
 al*=ao*oc*(.46+.543*f+.29*detail);
 al*=1.-.41*S(.024,.0,mix(data.y,cr.y-cr.x,afar));
 float w=.57+.23*noise(p.xz*11.);
 float low=max(0.,dot(n,SUN));float up=sat(dot(reflect(r,n),SUN));
 vec3 lit=al*low*.79;
 float plate=fb(world*2.184);
 // Salt facets catch hard, punctate highlights. Soft occlusion grows under each ridge.
 float cutback=S(.12,.006,data.y)*S(.01,.059,data.y);
 float outer=S(.134,.021,data.y)*S(15.,3.,d);
 float facets=pow(sat(dot(reflect(r,normalize(n+.242*vec3(glitter-.5,0.,detail-.5))),SUN)),2441.);
 lit+=facets*(.673+1.45*pow(detail,3.))*S(14.,.1,d);
 lit+=pow(sat(dot(-r,SUN)),8.)*ridge*(.036+glitter*.019);
 lit*=.716+.561*plate+.153*outer;
 lit*=1.-.22*cutback;
 lit+=.116*pow(up,82.)*w;
 lit+=pow(up,532.)*(.56+.58*glitter);
 lit+=pow(up,127.)*.59*pow(glitter,4.);
 vec3 shade=mix(vec3(.086,.121,.149),vec3(.033,.061,.099),AUX.y);
 vec3 c=al*shade*(.4+.65*n.y)*(.73+.27*oc);
 c+=lit*shadow*keysun()*.69;
 c+=al*vec3(.082,.039,.014)*S(.15,1.,n.y)*oc*(1.-AUX.y);
 c*=1.-.27*outer*(1.-shadow);
 vec3 soil=haze(c,d,r);
 if(SH<=4||SH==9){
    float farLand=S(4.2,19.,length(p.xz));
    float stains=fb(p.xz*.132+vec2(1.29,.11)+.121*fb(p.xz*.337));
    float ledge=S(.041,.0,abs(stains-.483))+.37*S(.021,.0,abs(stains-.533));
    soil*=1.+farLand*(.41*(stains-.49)+.081*ledge);
    if(d>101.)soil=mix(soil,harborSky(r),S(101.,191.,d));
 }
 return soil;
}
vec3 surface(vec3 p,vec3 n,vec3 al,vec3 b,vec3 r,vec3 q){
 if(REFLECT>0&&p.y<AUX.x-.02)discard;
 if(b.x>33.5&&b.x<34.5){
    float u=al.x,front=al.y,tear=al.z;
    vec3 point=p*vec3(17.5,10.8,17.5)-vec3(5.61*T,7.16*T,3.72*T);
    float holes=fb(point);
    float detail=noise(p*183.);
    float dots=noise(317.*p+vec3(.24,0.,-.071));
    float mask=.631*holes+.28*detail+.092*tear+.029*front+.33*(dots-.5);
    float clipping=.329+.41*u+.087*(1.-front);
    if(front<.037||mask<clipping)discard;
    vec3 sharp=vec3(noise(point*3.6),holes,noise(point*1.756))-.5;
    vec3 normal=normalize(n+.806*sharp+.451*vec3(holes-.52,detail-.5,noise(point*2.91)-.53));
    vec3 rr=reflect(r,normal);
    float rim=pow(sat(1.-abs(dot(normal,r))),3.37);
    float back=pow(sat(dot(rr,SUN)),17.);
    float filaments=pow(sat(dot(rr,normalize(vec3(-.66,.551,-.78)))),12.);
    vec3 c=mix(vec3(.009,.061,.092),vec3(.183,.317,.439),.21+.44*rim+.39*detail+.28*tear);
    c*=.24+.49*holes+.22*detail;
    c+=keysun()*back*.17+vec3(.083,.191,.263)*filaments;
    float edge=S(.083,.01,mask-clipping)+.47*S(.81,1.,u);
    c+=vec3(.086,.16,.209)*edge*(.26+.79*detail);
    return clamp(haze(c,length(p-EYE),r),.002,.71);
 }
 if(b.x>32.5&&b.x<33.5){
    vec3 reflected=reflect(r,n);
    vec3 transmission=refract(r,n,.746);
    float nv=sat(dot(n,-r));
    float f=.064+.92*pow(1.-nv,2.617);
    vec3 env=skybase(reflected);
    vec3 refr=vec3(.078,.032,.014)*(.57+.64*sat(n.y));
    refr+=vec3(.018,.059,.079)*pow(sat(1.-nv),2.61);
    vec3 c=mix(refr,env,f);
    float glint=pow(sat(dot(reflected,SUN)),253.);
    float back=pow(sat(dot(transmission,normalize(SUN+vec3(.0,-.661,.0)))),61.);
    c+=vec3(1.318,.791,.316)*(glint*3.93+back*.382);
    c+=vec3(.21,.366,.491)*S(.8,.39,nv)*S(.05,.19,nv);
    return c;
 }
 if(b.x>31.5&&b.x<32.5){
    float a=exp(-sq((T-94.35)*14.))+.371*exp(-sq((T-94.53)*19.));
    float power=.02+.98*b.y*b.y;
    if(a*power<.009||p.y<8.4)discard;
    float mask=S(8.4,17.,p.y)*S(73.,33.,p.y);
    return harborSky(r)+vec3(.44,.72,1.)*a*power*(.32+19.4*mask);
 }
 if(b.x>30.5&&b.x<31.5)return surfaceWater(p,r,length(p-EYE));
 vec3 v=-r;
 float oc=SKY==1?occ(p,n):shad(p+n*.009,.000244);
 float d=length(p-EYE);
 float nv=sat(dot(n,v));
 vec3 h=reflect(r,n);
 int k=int(b.x+.5);
 if((k>=24&&k<=28)||k==30){if(((k==26||k==30)&&T>88.584)||(k==27&&(T<88.31||T>89.47)))discard;
   vec3 drops=waterOptics(p,n,r,k,q);
   if(SH==11&&T<82.93&&k==24){
     vec3 light=thaw(normalize(transpose(CAM)*r),normalize(transpose(CAM)*n));
     return mix(light,drops,S(82.0,82.91,T));
   }
   return drops;
 }
 if(k==9)return groundMaterial(p,r,al);
 if(k==4){
   vec3 ice=crackedIce(p,q,v,n,oc);
   if(SKY==3){
      float melt=(.34+.66*S(.012,.324,U))*S(.856,.571,U);
      float cracks=fb(q*6.513+vec3(T*.036));
      float blaze=sat(.61-.49*n.x+.23*noise(q*55.6)+.131*(cracks-.6));
      vec3 temp=mix(vec3(.098,.006,.001),vec3(1.74,.121,.014),S(.32,.77,blaze));
      temp+=vec3(3.61,1.17,.214)*S(.45,.89,blaze+(cracks-.54)*1.1);
      ice=mix(ice*.72,temp*(.124+noise(q*62.)*.384+cracks)*S(.216,.611,cracks),melt);
      ice+=vec3(.064,.192,.36)*pow(1.-nv,1.71)*S(.561,.903,U);
      if(T>80.53){
         float melt=S(80.67,81.89,T+.1*(noise(q*8.7)-.51));
         vec3 liquid=thaw(normalize(transpose(CAM)*r),normalize(transpose(CAM)*n));
         ice=mix(ice,liquid,melt);
      }
   }
   return ice;
 }
 if(k>=20&&k<=23){
   vec3 w=abs(transpose(mat3(MODEL))*n);
   vec2 uv=(w.z>w.x&&w.z>w.y?q.xy:(w.y>w.x?q.xz:q.zy));
   vec3 local=transpose(mat3(MODEL))*n;
   float a=atan(p.x,p.y);
   float phase=fract((a+.049)/TAU);
   float on=S(48.01,48.39,T-phase*4.68);
   float br=step(.35,al.b);
   if(k==22){
       float e=sat(on*(1.+.107*sin(87.24*T+phase*71.)));
       if(SH==7)e*=.94+.06*cos(T*6.);
       return al*(.078+(br>.5?2.24:5.84)*e)*(1.-.42*S(16.,73.,d));
   }
   float amt=texture(stainMap,uv*.391).a;
   float paint=fb(q*21.6);
   float detail=noise(q*194.);
   float scar=texture(steelMap,uv*.53).r;
   float weather=S(.59,.842,paint*.54+amt*.407+detail*.18);
   al=mix(al,vec3(.091,.061,.042),weather*(k==21?.78:.49));
   al*=.316+.686*scar+.36*detail+.31*amt;
   vec3 bump=texture(steelNorm,uv*.53).rgb*2.-1.;
   vec3 N=normalize(n+.071*bump.yxz+.069*(vec3(paint,detail,amt)-.5));
   float rgh=b.y+.073*(paint-.33);
   vec3 ln=normalize(vec3(.42,.691,-.811));
   vec3 fill=brdf(N,v,ln,al,rgh,b.z)*vec3(.299,.536,.731);
   vec3 col=brdf(N,v,SUN,al,rgh,b.z)*oc*vec3(1.64,2.24,2.51)+fill;
   col+=al*vec3(.082,.151,.231)*(.45+.55*n.y);
   float fres=pow(1.-sat(dot(N,v)),3.21);
   col+=iceEnv(reflect(r,N))*(.018+.39*al+.51*fres);
   col+=al*vec3(.529,.198,.063)*pow(sat(-N.y+.074),2.1);
   col+=vec3(.74,.214,.031)*pow(sat(.37-N.z*.21+N.y*.11),4.)*on;
   if(k==23&&local.z>.54&&cos(3.*atan(MODEL[1].x,MODEL[1].y))>.8){
     vec2 symbol=(q.xy-vec2(0.,2.884))*.255;
     float outer=abs(length(symbol)-.049)-.002;
     float disc=abs(length(vec2(symbol.x,symbol.y-.012))-.017)-.002;
     float w1=abs(symbol.y+.013-.0038*sin(151.*symbol.x))-.00166;
     float w2=abs(symbol.y+.024-.0038*sin(151.*symbol.x))-.00166;
     float mask=min(outer,min(max(disc,-symbol.y),max(abs(symbol.x)-.033,min(w1,w2))));
     float g=S(-.043,.12,T-54.947-symbol.x*9.);
     float ink=S(.00067,-.00058,mask);
     col=mix(col,vec3(.005,.009,.016)+vec3(4.36,1.18,.104)*g,ink);
     col+=vec3(1.24,.385,.036)*g*exp(-142.*abs(mask));
     col*=.73+.35*detail;
     float tube=abs(length(symbol)-.0551);
     float slots=S(.00076,.00001,tube)*S(.37,.44,fract(atan(symbol.x,symbol.y)*48./TAU));
     float tick=sat(.04+S(.0,.082,T-54.977-(atan(symbol.x,symbol.y)+PI)*.157));
     col=mix(col,vec3(.61,.306,.091)*tick+vec3(.006,.013,.021),slots*.87);
     float groove=S(.00098,.000051,abs(length(symbol)-.0526));
     col=mix(col,vec3(.012,.016,.022),groove*.67);
     float shine=exp(-sq((symbol.x+.63*symbol.y+.11-(T-54.94)*.317)*127.));
     col+=vec3(.41,.26,.123)*shine*(.316+slots+.49*detail);
     col+=vec3(.161,.071,.016)*exp(-length(symbol)*14.)*g;
   }else if(k==23&&local.z>.54){
       float etch=S(.136,.132,abs(q.x))*S(.102,.099,abs(q.y-2.863));
       float lines=S(.81,.88,fract((q.x-.28*q.y)*23.1));
       col=mix(col,vec3(.013,.021,.024),etch*(.18+.61*lines));
       col+=vec3(.063,.316,.481)*on*exp(-353.*abs(q.y-3.05))*S(.16,.156,abs(q.x));
   }
   return col;
 }
 if(k==3){
 if(SH>=13&&p.z< -50.){
    float lamp=p.y>8.?1.65:1.246;
    return al*lamp+vec3(.24,.105,.038)*pow(sat(1.-nv),1.67);
 }
 if(SKY==2)return al*mix(.012,5.1,step(.51,fract(T*.61))*.41+.59)*S(49.,54.,T);
 return al*(.04+flasher()*7.26)+vec3(.336,.146,.062)*pow(sat(1.-nv),1.66);
 }
 if(k==8){
 float ao=S(-.016,.036,p.y);
 vec3 c=al*(.28+.72*ao)*(vec3(.093,.104,.12)*(.87+.62*n.y)+keysun()*max(0.,dot(n,SUN))*oc*.416)*(.64+.51*noise(q*166.));
 return haze(c,d,r);
 }
 bool brass=k==2;
 vec3 localN=normalize(transpose(mat3(MODEL))*n);
 vec3 weights=abs(localN);
 vec2 uv;
 vec3 tx;
 float scl=(k==1?.39:(brass?2.11:1.13));
 if(weights.x>weights.z&&weights.x>weights.y){uv=q.zy;tx=vec3(0,0,1);}
 else if(weights.y>weights.z){uv=q.xz;tx=vec3(1,0,0);}
 else{uv=q.xy;tx=vec3(1,0,0);}
 if((k==5||k==6||brass)&&weights.y<.71&&length(q.xz)>.12){
   uv=vec2(atan(q.x,q.z)*(brass?.189:(k==5&&q.y<1.05?1.037:.46)),q.y);
   tx=normalize(vec3(q.z,0,-q.x));
 }
 tx=normalize(mat3(MODEL)*tx);
 vec3 ty=normalize(cross(n,tx));
 if(ty.y<-.1)ty=-ty;
 uv*=scl;
 if(brass)uv=uv+vec2(.526,.426);
 if(k==1||k==11)uv=rot(.072)*uv;
 vec4 a=texture(steelMap,uv+vec2(.43,.13));
 vec4 marks=texture(stainMap,uv*1.22);
 vec3 rn=texture(steelNorm,uv+vec2(.43,.13)).xyz*2.-1.;
 float micro=texture(steelMap,uv*3.8).r;
 float crust=texture(stainMap,uv*.86+vec2(.4,.91)).a;
 float stains=fb(q*23.41);
 a.r=a.r*.32+.33*marks.r+.26*micro;
 rn.xy=rn.xy*.86+(vec2(stains,crust)-vec2(.5,.47))*.38;
 float drip=fb(uv*vec2(59.,4.21));
 float sand=noise(q*291.);
 float large=fb(q*4.4);
 float seams=1.;
 float bleach=S(.61,.69,drip);
 float chip=S(.63,.78,marks.a*.41+(1.-a.r)*.47+.41*(large-.47)+.17*(drip-.47)+.29*(crust-.32)+.38*(stains-.49));
 float ageing=S(.471,.744,(1.-a.r)*.37+marks.a*.38+.24*(drip-.42)+.47*(stains-.448)+.34*(crust-.31));
 float corrosion=max(chip,ageing*.92);
 if(k==7)corrosion=.53+.47*chip;
 vec3 baseColor=al;
 if(k==5||k==6){
    float tracks=0.;
    if(length(q.xz)>1.02){
     float az=atan(q.x,q.z)*36./TAU;
     float stripe=abs(fract(az+.516+.071*(large-.5))-.5);
     tracks=S(.19,.0,stripe)*S(.771,.491,q.y)*(.51+drip*.53);
     seams=.71+.29*S(.032,.093,abs(q.y-.843));
    }
    corrosion=sat(.051+1.07*corrosion+tracks*.52);
    if(k==5)baseColor*=vec3(.806,.912,.926);
 }
 if(k==1){
     baseColor*=.69;
     corrosion=sat((corrosion*.8+.49*bleach));
     if(d>18.){
         vec2 panel=fract(uv*vec2(1.2,3.1));
         seams*=.82+.18*S(.0,.019,min(panel.x,panel.y));
         baseColor*=.71+.51*noise(floor(uv*vec2(1.2,3.1))*.71);
     }
 }
 vec3 rustTone=vec3(.109,.034,.014)*(.53+marks.r*1.6)*(.72+micro*.37);
 if(brass){
    rustTone=mix(vec3(.078,.042,.018),vec3(.014,.121,.105),S(.28,.62,marks.g+drip*.57));
    corrosion=sat(.164+corrosion*.68+.41*(stains-.47));
    baseColor*=.72*vec3(.734,.746,.826);
 }
 baseColor=mix(baseColor,rustTone,corrosion)*seams*(.21+1.02*a.r+.26*micro+.119*sand);
 if(k==7){
   float sc=fb(q*19.);
   baseColor=mix(baseColor,vec3(.217,.087,.038),S(.31,.72,sc)*.69);
   baseColor+=.033*pow(noise(q*72.),2.);
   float metaltex=texture(stainMap,uv*6.431+vec2(.28,.161)).a;
   baseColor=mix(baseColor,vec3(.211,.061,.009),S(.39,.741,metaltex)*.741)*(.13+1.87*metaltex);
   rn.xy+=vec2(metaltex-.5,noise(q*134.)-.5)*.794;
   if(SH<5 && p.y<.363){
      float patina=fb(p*124.3+vec3(1.97));
      float holes=S(.573,.698,patina+.146*(noise(p*763.)-.37));
      baseColor=mix(baseColor*vec3(1.56,1.263,.97),vec3(.023,.016,.011),holes*.89);
      rn.xy+=.556*vec2(holes-.31,noise(p*323.)-.487);
      vec3 rock=p*vec3(48.,27.,48.);
      float cover=fb(rock)+.23*noise(rock*6.23)-.46*(p.y-.051)+.242*n.y;
      float salt=S(.772,.912,cover)*S(.237,.019,p.y);
      vec3 crystals=vec3(.61,.526,.409)*(.21+.806*noise(p*446.));
      baseColor=mix(baseColor,crystals,salt);
      corrosion=sat(corrosion+salt);
   }
 }
 if(k==5||k==6||k==2||k==7){
   float pitting=fb(q*154.41);
   float dust=noise(q*472.);
   baseColor*=.467+.94*pitting+.32*dust;
   float fe=S(.53,.81,marks.a*.56+large*.24+dust*.27);
   if(k!=2)baseColor=mix(baseColor,vec3(.276,.253,.171),fe*.41);
   rn.xy+=vec2(pitting-.47,dust-.51)*.276;
 }
 if(brass){
   vec2 arc=vec2(atan(q.x,q.z)*.173,q.y);
   vec3 field=q*27.+.5*noise(q*29.);
   float mottled=fb(field)*.52+.28*fb(q*83.)+.2*noise(q*122.);
   float oxidation=S(.474,.626,mottled+.11*(large-.44)+.27*(crust-.53));
   float pores=noise(q*1104.);
   corrosion=clamp(.11+oxidation*.87,.0,.96);
   baseColor=mix(vec3(.586,.276,.083),vec3(.046,.091,.072),corrosion);
   baseColor*=.48+.6*mottled+.236*marks.r+.21*pores;
   float scuff=texture(stainMap,arc*vec2(.83,6.3)).r;
   float chisel=noise(vec2(arc.x*6.,arc.y*873.));
   baseColor*=.63+.29*chisel+.47*scuff;
   vec2 icon=arc-vec2(.0,-.313);
   float qh=length(icon);
   float outer=abs(qh-.049)-.002;
   float disc=abs(length(vec2(icon.x,icon.y-.012))-.017)-.002;
   float wave1=abs(icon.y+.013-.0038*sin(151.*icon.x))-.00145;
   float wave2=abs(icon.y+.024-.0038*sin(151.*icon.x))-.00144;
   float cut=min(outer,min(max(disc,-icon.y),max(abs(icon.x)-.033,min(wave1,wave2))));
   float stamp=S(.0008,-.0006,cut);
   // Twin hand-chased swells follow the flared lip.
   float az=atan(q.x,q.z);
   float rim=q.y+.509;
   float elevation=rim-.00437*sin(24.*az+.1)-.00115*sin(48.*az);
   float oldcut=min(abs(elevation-.0042),abs(elevation+.0042))-.00091;
   float goldedge=S(.00082,.00014,abs(oldcut-.0011));
   float gilded=1.-.88*corrosion;
   baseColor*=1.-S(.00062,-.00041,oldcut)*(.63+.23*gilded);
   baseColor+=vec3(.181,.092,.036)*goldedge*gilded;
   baseColor=mix(baseColor,baseColor*.055,stamp);
   baseColor+=vec3(.391,.175,.046)*S(.00123,.00006,abs(cut-.0013))*(1.-.72*corrosion);
   if(SH==16){
       float strike=(exp(-sq((T-112.344)*4.17))+.51*exp(-sq((T-113.84)*5.1)));
       float glint=exp(-sq(67.*(icon.x+icon.y*.47-(T-112.395)*.374)));
       baseColor+=vec3(.16,.063,.012)*(strike+glint)*S(.0017,-.00119,cut);
       baseColor+=vec3(.629,.304,.057)*glint*S(.00141,.00006,abs(cut-.0013));
   }
   rn.xy=.28*(vec2(noise(q*334.),noise(q*197.))-.5)+.11*(vec2(pores,chisel)-.5)+.35*(vec2(mottled,stains)-.45);
   rn.xy+=.49*clamp(vec2(dFdx(cut),dFdy(cut))*1300.,-1.,1.)*S(.0015,.0,abs(cut));
   float dents=fb(q*613.);
   micro=.32*mottled+.273*pores+.27*scuff+.14*dents;
   float edged=exp(-abs(rim)*14.);
   float rubbed=pow(max(.0,1.-abs(sin(az*1.7+.1))),3.);
   baseColor*=.74+.29*pores+.217*dents;
   baseColor+=vec3(.17,.101,.047)*edged*rubbed*(.46+.36*pores+.17*mottled);
 }
 float rough=clamp(mix(b.y*.84,b.y*.51+.53,corrosion)+.27*(micro-.36)+.08*(sand-.5),.17,.933);
 if(brass)rough=clamp(.29+.34*corrosion+.14*(micro-.46),.24,.81);
 float metal=mix(b.z,.27,corrosion);
 if(k!=1&&k!=7){
     float bottom=S(.204,.035,q.y);
     if(brass)bottom=0.;
     baseColor*=1.-.56*bottom;
 }
 vec3 n2=normalize(n+(tx*rn.x+ty*rn.y)*(.49+corrosion*.69)+.124*(tx*(sand-.5)+ty*(micro-.44))*S(12.,.7,d));
 float wetness=AUX.z*.73+.62*S(.19,1.43,AUX.x);
 if(SH>=13&&d<10.){
    float age=step(13.,float(SH))*S(90.83,93.13,T);
    float moving=age*(1.-.92*S(102.,112.,T));
    vec2 w=uv*vec2(97.,42.);
    vec2 o=vec2(w.x,w.y+T*5.7+noise(vec2(w.x,.26))*4.6);
    float trail=S(.634,.826,noise(vec2(w.x*1.416,w.y*.019+T*.063))+.19*noise(o*vec2(2.,.165)));
    vec2 z=fract(o)-.5;
    float jewel=exp(-dot(z,z)*81.)*S(.91,.978,h2(floor(o)));
    vec2 rainNoise=vec2(noise(w*3.17),noise(w*2.46+.72))-.5;
    n2=normalize(n2+moving*(rainNoise.x*tx+rainNoise.y*ty)*(.147*trail+.61*jewel));
    baseColor*=1.-moving*.26*trail;
    rough*=1.-moving*.314*trail;
 }
 if(SH==12&&T>87.74)wetness=S(.12,.0,length(q.xz-vec2(.071,.277)))*S(87.741,87.94,T);
 rough*=1.-.46*sat(wetness);
 vec3 ref=reflect(r,n2);
 vec3 env;
 if(SKY==1){
   env=mix(vec3(.186,.129,.079),vec3(.108,.198,.29),.5+.5*ref.y);
   env+=vec3(.43,.244,.102)*exp(-abs(ref.y-.026)*5.);
   env=mix(env,vec3(.104,.162,.23)*(.55+.45*ref.y),AUX.y);
 }else env=mix(vec3(.174,.113,.063),vec3(.031,.126,.28),ref.y*.5+.5);
 vec3 col=brdf(n2,v,SUN,baseColor,rough,metal)*oc*(SKY==1?keysun():vec3(2.58,2.46,2.34));
 vec3 fill=SKY==1?mix(vec3(.128,.19,.262),vec3(.092,.136,.176),AUX.y):vec3(.143,.196,.284);
 col+=baseColor*(.48+.49*n2.y)*fill;
 col+=env*(.5+.5*oc)*mix(vec3(.019+.051*wetness),baseColor*.64,metal)*(.54+1.93*pow5(1.-nv));
 if(SKY==1){
    // Bounce off the salt pan and soft rim through the dust
    float bounce=(1.-AUX.y)*(.59-.47*n2.y);
    col+=baseColor*vec3(.135,.093,.067)*bounce;
    col+=vec3(1.,.406,.091)*.33*pow(sat(dot(ref,SUN)),13.)*oc*(1.-AUX.y);
    col*=.71+.29*S(-.041,.166,p.y);
    if(k==7){
       col+=vec3(.042,.035,.028)*(.14+.84*sat(n2.y))*(.036+1.7*micro)*(.37+1.34*stains);
       if(SH<5 && p.y<.363){
           float face=pow(sat(dot(ref,normalize(vec3(-.716,.53,-.66)))),4.73);
           col+=vec3(.414,.161,.042)*face*(.126+noise(p*571.)+stains)*(.139+oc);
           col+=vec3(.061,.071,.076)*pow(sat(dot(ref,normalize(vec3(.951,.37,.44)))),5.1)*(.21+.82*micro);
       }
    }
    if(d<12.){
       float land=sat(1.-.55*exp(-9.*p.y));
       col*=land;
       col+=vec3(.198,.071,.009)*flasher()*exp(-5.*length(p-(FLOATER*vec4(0,2.99,0,1)).xyz));
    }
    if(SH==13&&T<94.25&&d<7.){
       // Catch sky in the film of water and catch amber from the harbour mouth.
       float worn=.41+.59*stains;
       float gl=pow(sat(dot(ref,normalize(vec3(.62,.51,-.541)))),7.44);
       float wide=pow(sat(dot(ref,normalize(vec3(-.711,.517,-.583)))),12.21);
       float pin=pow(sat(dot(ref,normalize(vec3(-.474,.46,-.836)))),56.);
       float sunlit=.64+.33*oc;
       float ks=(k==7?1.:.323);
       float dew=.19+.7*S(91.,93.97,T);
       float fres=pow(1.-sat(dot(v,n2)),2.86);
       vec3 film=vec3(.142,.243,.351)*(gl*(.41+dew*.84)+fres*.536);
       film+=vec3(.568,.249,.077)*(wide*.391+pin*.616);
       film+=vec3(.048,.074,.109)*sat(n2.y)*(.32+.68*noise(p*183.));
       col+=film*worn*sunlit*ks*dew;
       col*=.49+.51*S(-.024,.036,p.y-AUX.x);
    }
    if(SH==9){
       col+=vec3(.41,.086,.013)*pow(sat(dot(n,normalize(vec3(.58,.81,-.016)))),2.)*(.24+.176*sin(T*8.1)+U)*(.21+.64*al);
       vec3 entry=normalize(mix(vec3(4.1,47.,-7.6),vec3(-19.1,29.1,-3.6),S(72.25,76.24,T))-p);
       float flash=(1.167+.19*sin(21.*T)+.094*sin(T*5.73))*S(72.547,75.77,T);
       float edge=pow(1.-nv,2.41);
       vec3 bounce=brdf(n2,v,entry,baseColor,rough,metal)*.93+edge*(.056+.151*sat(dot(n2,entry)));
       col+=bounce*vec3(1.162,.266,.037)*flash;
    }
    if(d>22.&&p.z< -18.){
         col*=vec3(.64,.681,.751);
         float decay=fb((q.xy+q.z*.27)*5.22);
         float salts=S(.56,.79,decay+.116*noise(q*17.));
         col+=vec3(.019,.013,.009)*salts;
    }
    if(brass||k==7||k==5){
       float scratched=pow(sat(dot(ref,normalize(vec3(-.698,.57,.295)))),7.);
       col+=vec3( .286,.266,.248)*(scratched*.376+.022)*(.29+metal)*(1.-.67*corrosion);
    }
    if(SH==16||SH==15){
       float age=step(107.6,T);
       if(brass){
          // Less skylight reaches the throat. A moving contact shadow joins
          // the striker to the inside wall exactly at the audible transient.
          float y=length(q.xz);
          float inward=S(.0,-.086,dot(q.xz,localN.xz));
          float entry=S(.152,.279,y);
          float stroke=S(.276,.0,abs(q.y+.492))*.19;
          float chisel=texture(stainMap,vec2(y*8.74,q.y*.63)).r;
          vec3 patina=vec3(.173,.069,.028)*(.51+.41*micro);
          vec3 throat=col*(.053+.83*pow(entry,1.84));
          float rim=S(.237,.294,y);
          throat+=vec3(.179,.063,.015)*rim*(.31+.54*micro);
          throat+=vec3(.13,.073,.032)*.47*exp(-171.*abs(y-.232))*(.63+.43*micro);
          throat*=.31+.69*S(.079,.166,length(p-BOBBASE));
          col=mix(col,throat,inward);
          vec2 emblem=vec2(atan(q.x,q.z)*.173,q.y+.313);
          float glint=exp(-sq((T-114.595)*5.31));
          float brush=exp(-sq((emblem.x+.51*emblem.y-(T-114.595)*.284)*44.));
          float edge=pow(1.-sat(dot(n,v)),3.1);
          col+=vec3(.477,.211,.039)*(1.-inward)*(edge*(.266+.48*oc)+glint*brush*.131)*(.09+micro);
          float stroke2=S(.0027,.00068,abs(length(emblem)-.049));
          stroke2+=S(.0023,.0006,abs(length(emblem-vec2(0,.012))-.017))*S(-.001,.004,emblem.y);
          stroke2+=S(.0021,.00047,min(abs(emblem.y+.013-.0038*sin(151.*emblem.x)),abs(emblem.y+.024-.0038*sin(151.*emblem.x))))*S(.034,.031,abs(emblem.x));
          col+=vec3(2.83,1.236,.182)*stroke2*glint*(.136+brush*.93)*(1.-inward);
       }
       if(k==7&&length(p-BOBBASE)<.189){
          float e=pow(1.-sat(dot(n,v)),2.47);
          float rim=pow(sat(dot(n2,normalize(vec3(-.79,-.159,-.49)))),2.81);
          float cool=pow(sat(dot(n2,normalize(vec3(.69,-.591,.29)))),4.166);
          col+=vec3(1.,.434,.119)*(e*.091+.32*rim)*(.471+.53*micro);
          col+=vec3(.051,.093,.143)*cool;
          col+=vec3(.167,.079,.021)*pow(sat(dot(ref,normalize(vec3(-.49,-.711,.531)))),9.5);
       }
    }
    if(k==5&&SH==12&&abs(q.y-1.134)<.004){
       float dt=T-87.79;
       vec2 target=q.xz-vec2(.071,.277);
       float lift=.0064+.0476*(1.-pow(sat((T-87.)/.79),1.33));
       vec2 offset=target-vec2(.358,.581)*lift;
       float rad=length(offset);
       float act=S(.041,.009,lift)*S(.189,.021,dt);
       float shadow=exp(-sq(rad/(.00563+lift*.37)));
       float light=exp(-sq(length(offset-vec2(.0018,.0031))/(.00187+lift*.06)));
       col*=1.-.72*shadow*act;
       col+=vec3(.183,.083,.021)*light*act;
       float ring=length(target)-.043*dt;
       col*=1.-.24*exp(-sq((length(target)-.018)*107.))*S(.0,.31,dt)*S(1.27,.41,dt);
       col+=vec3(.047,.018,.004)*exp(-abs(ring)*271.)*S(.0,.17,dt)*S(1.91,.33,dt);
    }
    if(under()){
       float depth=max(.0,AUX.x-p.y);
       vec3 beam=normalize(vec3(-.517,.803,-.303));
       float v=beamFlux(p,.013);
       float sharp=beamFlux(p,.913);
       float irradiance=pow(max(0.,.91*v+.19*sharp-.714),1.37);
       float rim=pow(1.-sat(dot(-r,n2)),2.46);
       float incidence=sat(dot(beam,n)*.64+.36);
       float rust=(.31+.71*micro+.22*stains);
       vec3 shaft=vec3(.082,.478,.586)*(.463+.87*cloudFlash())*exp(-depth*.938);
       col*=vec3(.242,.413,.665)*.47;
       col+=shaft*(irradiance*.85+.081*sharp)*incidence*rust;
       col+=vec3(.029,.127,.178)*rim*(.46+.57*sat(n2.y));
       col+=vec3(.013,.086,.133)*pow(sat(dot(n2,beam)),4.)*(.34+.43*noise(p*138.));
       float murk=1.-exp(-d*.569);
       return col*(1.-murk*.79)+scatterWater(p,r,d)*murk*.64;
    }
    col=haze(col,d,r);
 }else{
    col+=vec3(.072,.39,.68)*al*max(0.,-n.x+.35*n.y);
    col+=vec3(.78,.41,.19)*al*max(0.,-n.y);
 }
 return col;
}
