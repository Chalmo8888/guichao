vec3 port(vec3 r,inout float d){
 if(under())return vec3(.0021,.022,.031);
 vec3 c=harborSky(r);
 if(SH>=13){
    vec3 nearSky=skybase(normalize(vec3(r.x,max(r.y,.016),r.z)));
    float groundFog=S(.14,.0,r.y);
    c=mix(c,nearSky*.63,groundFog*(.38+.53*AUX.y));
    c=mix(c,dustColor(r)*.647,S(.025,-.011,r.y));
 }
 return c;
}
vec3 world(vec3 r,inout float d){
 if(SKY==0){
  float t=sphere(EYE,r,1.).x;
  d=t>.0?t:FAR*4.;
  return globe(r);
 }
 if(SKY==1)return port(r,d);
 if(SKY==2){
    vec3 c=horizonOre(r);
    vec3 axis=normalize(vec3(.107,-.931,-.412));
    float h=dot(axis,r)-.523;
    if(h>0.){
      vec3 cur=normalize(-axis+r*(dot(axis,r)-sqrt(max(.0,sq(dot(axis,r))-sq(.523)))));
      vec3 dry=dayColor(cur,r,.0,.0,1.);
      float e=S(.0,.066,h);
      float fade=pow(1.-sat(dot(-cur,r)),2.);
      c=mix(c,dry*(.71-.554*S(.0,.79,r.x))+vec3(.096,.036,.013)*fade,.95*e);
    }
    float st=exp(-abs(r.y+.034)*6.);
    c+=starCreek(r)*S(.0,-.007,h);
    float frost=fb(r*19.36);
    c+=vec3(.036,.113,.211)*st*pow(frost,2.76)*S(.0,-.081,h);
    return c;
 }
 vec2 q=r.xy/max(.21,-r.z);
 float advect=Z*1.441;
 vec3 iceCloud=mix(vec3(.003,.008,.018),vec3(.031,.062,.099),.5-.46*r.y);
 float hazeCloud=fb(vec3(q.x*1.03-advect,q.y*4.3,T*.38));
 float steam=fb(vec3(q*vec2(1.31,4.3)-vec2(Z*.8,0.),18.31+Z*.34)+hazeCloud*.96);
 vec3 smoke=mix(vec3(.038,.009,.004),vec3(.431,.201,.113),S(.31,.86,hazeCloud))*.52;
 smoke*=.26+.73*S(.26,.693,steam);
 vec3 air=mix(iceCloud,smoke,.649+.351*S(.015,.373,U));
 vec3 clouds=mix(vec3(.026,.078,.129),vec3(.72,.807,.879),S(.226,.762,steam));
 return mix(air,clouds,S(.523,.957,U));
}
