uniform sampler2D dep,letter;
uniform vec3 GRADE,TINT;
uniform float BLOOM,EXPO,FADE,TITLE,WEIGHT;
in vec2 uv;
out vec4 outCol;
vec3 get(vec2 p,float lod){return max(vec3(0.),textureLod(hdr,p,lod).rgb);}
vec3 gaus(vec2 p,float l){
 vec2 d=exp2(l)*.63/RES;
 return .25*(get(p+d,l)+get(p-d,l)+get(p+vec2(d.x,-d.y),l)+get(p+vec2(-d.x,d.y),l));
}
vec3 film(vec3 x){
 vec3 y=x*(2.36*x+.047)/(x*(2.17*x+.52)+.19);
 float a=dot(y,vec3(.24,.68,.08));
 if(SKY==1){
  float cool=1.-S(.012,.236,a);
  y=mix(y,y*vec3(.847,.986,1.113)+vec3(.0003,.0011,.0023),cool);
  y=mix(y,y*vec3(1.015,.988,.961),S(.48,.9,a));
 }
 y=mix(vec3(a),y,1.036);
 return pow(sat(y),vec3(.46));
}
float coc(float d){
 float z=linearz(d);
 #if QUALITY>=3
 float scale=(AP>=.075?.0058:.012);
 return min(23.,AP*RES.y*scale*abs(1.-FOCUS/max(z,.001)));
 #else
 return min(18.,AP*RES.y*.012*abs(1.-FOCUS/max(z,.001)));
 #endif
}
vec3 viewpos(vec2 p,float z){
 return z*vec3((p-.5-LENS)*vec2(RES.x/RES.y,1.)/FOC,-1.);
}
float occlusion(vec2 p,float depth){
 if(depth>82.||SKY==0||SKY==3)return 1.;
 vec2 px=1./RES;
 vec3 pos=viewpos(p,depth);
 vec3 a=viewpos(p-vec2(px.x,0),linearz(texture(dep,p-vec2(px.x,0)).r));
 vec3 b=viewpos(p+vec2(px.x,0),linearz(texture(dep,p+vec2(px.x,0)).r));
 vec3 d=viewpos(p+vec2(0,px.y),linearz(texture(dep,p+vec2(0,px.y)).r));
 vec3 e=viewpos(p-vec2(0,px.y),linearz(texture(dep,p-vec2(0,px.y)).r));
 vec3 n=normalize(cross(abs(a.z+depth)<abs(b.z+depth)?pos-a:b-pos,abs(d.z+depth)<abs(e.z+depth)?d-pos:pos-e));
 if(dot(n,pos)>0.)n=-n;
 float radius=clamp(.169+.006*depth,.09,1.);
 float size=clamp(FOC*radius/depth,.004,.144);
 float ao=.0;
 vec2 dir=rot(TAU*h2(gl_FragCoord.xy+JIT*10.))*vec2(1,0);
 #if QUALITY>=2
 const int ct=22;
 #else
 const int ct=11;
 #endif
 for(int i=0;i<ct;i++){
   float t=(float(i)+.53)/float(ct);
   vec2 q=p+dir*vec2(RES.y/RES.x,1.)*max(1.2/RES.y,size*t*t);
   float z=linearz(texture(dep,q).r);
   vec3 delta=viewpos(q,z)-pos;
   float len=max(.00003,length(delta));
   ao+=max(0.,dot(n,delta)/len-.092)*S(1.32,.0,len/radius);
   dir=twist*rot(.07)*dir;
 }
 return clamp(1.-ao*(2.14/float(ct)),.34,1.);
}
// The title has the same curve as the wave on the bell. Light passes across the relief.
vec3 returningTitle(vec3 back,vec2 uv){
 vec2 xy=(uv-.5)*vec2(RES.x/RES.y,-1.);
 vec2 px=1./RES;
 vec3 light=vec3(1.,.725,.398);
 float t=T-124.;
 float dist=length(xy*vec2(.85,1.37));
 back*=mix(vec3(1.),vec3(.34,.52,.73),TITLE*(1.-S(.15,.43,dist)));
 back+=vec3(.009,.025,.047)*exp(-11.2*dist*dist)*TITLE;
 if(abs(xy.x)>.82||abs(xy.y)>.445)return back;
 float arab=step(.093,xy.y);
 float mask=textureLod(letter,uv,0.).r;
 float large=textureLod(letter,uv,4.9).r;
 float medium=textureLod(letter,uv,3.23).r;
 vec2 slope=vec2(.71,-1.24)*px;
 float edge=textureLod(letter,uv+slope,.95).r-textureLod(letter,uv-slope,.95).r;
 float etch=fb(xy*vec2(104.,91.));
 float gleam=noise(vec2(xy.x*71.,xy.y*647.));
 float fine=h2(floor(gl_FragCoord.xy));
 float wave=.104*sin(xy.x*16.+xy.y*7.)+.15*sin(xy.x*6.-xy.y*29.);
 float front=(t-1.08)*.378;
 float phase=front-xy.x-.168*xy.y+.078*wave+.014*(etch-.5);
 float show=mix(S(-.258,.112,phase),S(.997,2.23,t),arab);
 float shine=exp(-sq((phase-.139)*12.4));
 float caust=sin(36.*xy.y+5.*xy.x+.93*sin(xy.x*22.+xy.y*7.+t*.61)+t*.94);
 float m=.74-1.25*xy.y+.24*wave+.069*caust+.4*(etch-.51)+.066*(gleam-.5)+.12*(fine-.5);
 vec3 foil=mix(vec3(.581,.307,.112),vec3(1.027,.917,.733),sat(m));
 foil+=light*.20*edge+vec3(.261,.228,.163)*shine;
 foil+=vec3(.07,.086,.093)*exp(-sq((caust-.83)*8.));
 foil=mix(foil,vec3(1.,.883,.695),arab);
 foil=mix(foil,vec3(1.,.641,.253),.26*S(4.1,5.73,t));
 float glows=(.136*medium+.144*large)*show*(.67+shine*1.48);
 vec3 c=mix(back,foil,TITLE*mask*show);
 c+=TITLE*light*glows;
 // Light catches the lower stroke just before the last drop, then dwindles.
 vec2 a=xy-vec2(-.062,.0232);
 float peak=exp(-sq((t-1.53)*2.52));
 c+=light*TITLE*peak*(.291*exp(-28.*length(a))+.32*exp(-abs(a.x)*10.-abs(a.y)*694.)+.8*exp(-417.*length(a)));
 vec2 dustpos=xy+vec2(-.008*t,.003*t);
 float dust=stars(dustpos*62.,.952)+stars(dustpos*113.+22.,.959)*.64;
 c+=light*(.31+.69*shine)*dust*TITLE*(1.-S(.11,.382,dist))*exp(-sq((t-1.82)*.61));
 return c;
}
void main(){
 vec2 q=uv-.5;
 float rr=dot(q,q);
 float dist=texture(dep,uv).x;
 float blur=coc(dist);
 vec3 val=get(uv,0);
 if(blur>.65){
   vec2 dir=vec2(0,1);vec3 sum=val;float w=1.;
   for(int i=0;i<19;i++){
     float len=sqrt((float(i)+.5)/19.);
     vec2 p=uv+dir*len*blur/RES;
     float d=texture(dep,p).x;
     float keep=(d>=dist-.00001)?1.:clamp(coc(d)-len*blur,0.,1.);
     sum+=get(p,max(0.,log2(blur)-1.95))*keep;w+=keep;
     dir=mat2(-.73737,-.67549,.67549,-.73737)*dir;
   }
   val=mix(val,sum/w,S(.65,1.8,blur));
 }else{
   vec2 ca=.0026*rr*q;
   #if QUALITY>=3
   ca*=.55;
   #endif
   val.r=get(uv+ca,0).r;val.b=get(uv-ca,0).b;
 }
 vec3 glow=gaus(uv,2.)*.24+gaus(uv,3.5)*.32+gaus(uv,5.)*.32+gaus(uv,6.5)*.3;
 float ao=mix(occlusion(uv,linearz(dist)),1.,S(.66,4.,blur));
 vec3 c=customPost(val*ao,uv,linearz(dist));
 c=(c+glow*BLOOM)*GRADE*EXPO;
 c*=max(.47,1.04-.83*rr-.72*rr*rr);
 c=film(max(c,0.));
 c=mix(vec3(.009,.012,.017),c,.993);
 float n=h2(gl_FragCoord.xy+vec2(fract(T*93.),fract(T*113.))*201.);
 c+=(n-.5)*.023*(.42+2.*sqrt(max(0.,c.g*(1.-c.g))));
 c*=FADE;
 if(TITLE>.0)c=T>=120.?returningTitle(c,uv):mix(c,TINT,textureLod(letter,uv,0.).r*TITLE);
 outCol=vec4(clamp(c,0.,1.)*WEIGHT,1.);
}
