// Curved sky shell. Time coherent sampling of a three dimensional moisture field.
// One HDR panorama for the main camera and every reflected ray.
in vec2 uv;
out vec4 outDome;
float weather(vec3 x){
 vec3 p=x*.35;p.x-=T*.009;p.z+=T*.0048;
 vec3 u=p*vec3(.37,.57,.38);
 float shape=noise(u)*.53+.3*noise(u*2.07)+.17*noise(u*4.28);
 float carve=.57*noise(p*3.72)+.29*noise(p*8.1)+.14*noise(p*19.);
 float h=sat((x.y-1.48)/2.7);
 float level=.647+.068*S(.0,.76,h)-.214*AUX.y+.028*AUX.w;
 float d=(shape-level+.245*(noise(p*1.71)-.5)+.162*(carve-.48));
 return S(-.079,.141,d)*S(-.014,.18,h)*S(1.,.61,h);
}
float cloudShadow(vec3 x){
 float light=.048*weather(x+SUN*.086)+.23*weather(x+SUN*.29);
 light+=.819*weather(x+SUN*.89)+1.48*weather(x+SUN*2.04);
 return exp(-light*4.6);
}
vec3 midair(vec3 rd){
 float forward=sat(dot(rd,SUN));
 float high=max(.0,rd.y);
 float dawn=AUX.w,storm=AUX.y;
 vec3 colorZenith=mix(vec3(.002,.011,.018),vec3(.018,.119,.215),dawn);
 vec3 colorHorizon=mix(vec3(.278,.152,.071),vec3(.86,.438,.166),dawn);
 vec3 grad=mix(colorZenith,colorHorizon,exp(-high*9.1));
 grad+=vec3(.035,.082,.116)*exp(-abs(high-.29)*6.4)*.48;
 float nu=length(rd-SUN);
 vec3 disc=vec3(1.,.498,.146)*(.104*pow(forward,7.)+.179*pow(forward,46.)+.38*pow(forward,266.)+.94*pow(forward,1307.));
 grad=mix(grad+disc,vec3(.054,.107,.158)*(.52+exp(-high*6.)),storm);
 float starting=2.96/(high+sqrt(high*high+.025));
 float ending=min(59.,8.32/(high+sqrt(high*high+.052)));
 vec2 cirrus=rd.xz/(max(.02,high)+.077);
 grad+=vec3(.034,.037,.047)*S(.39,.759,fb(cirrus*5.+3.*fb(cirrus*1.1)+T*.002))*S(.09,.45,high)*(1.-storm);
 float mu=clamp(dot(rd,SUN),-.99,.999);
 float phase=(.038+.62*pow(.48+.48*mu,5.)+.55*pow(.48+.48*mu,32.));
 float trans=1.;
 vec3 sum=vec3(0.);
 #if QUALITY>=2
 const int layers=45;
 #else
 const int layers=26;
 #endif
 float ds=(ending-starting)/float(layers);
 for(int i=0;i<layers;i++){
 float t=starting+(float(i)+.5)*ds;
 vec3 x=vec3(.003,0.,.008)*EYE+t*rd;
 x.y+=.0042*t*t;
 x.x+=4.7;
 float val=weather(x);
 if(val<.001)continue;
 float sl=cloudShadow(x);
 float h=S(1.52,3.54,x.y);
 float ex=exp(-ds*val*mix(2.33,3.6,storm));
 vec3 fill=mix(vec3(.018,.042,.062),vec3(.115,.136,.15),h);
 fill=mix(fill,vec3(.013,.024,.04)*(.82+h*2.5),storm);
 vec3 sunlit=vec3(1.,.67,.403)*(.46+phase*.79)*sl*(1.-storm*.977);
 vec3 shade=fill+sunlit;
 shade=mix(shade,grad*.71,1.-exp(-t*.031));
 sum+=shade*trans*(1.-ex);trans*=ex;
 if(trans<.003)break;
 }
 grad=mix(grad,grad*trans+sum,S(.046,.171,high)*(.57+.428*storm));
 if(SH>=15){
    float deep=fb(rd*8.+vec3(.043*T,.009*T,.0));
    float cir=fb(rd*21.7+vec3(deep*.843,.125*T,deep));
    float amber=S(.34,.723,cir*.43+deep*.67);
    float bell=S(105.,115.,T);
    vec3 sunRay=vec3(.486,.213,.063)*pow(forward,8.1)*(.081+.17*amber);
    float edge=S(.041,.18,high)*S(.61,.163,high);
    grad+=sunRay*bell*(.23+1.21*edge);
    grad+=vec3(.131,.079,.042)*amber*edge*bell*(.41+.63*trans);
    grad=mix(grad,grad*vec3(.86,.967,1.11),S(.183,.416,high)*.61*bell);
 }
 grad+=vec3(1.,.74,.37)*S(.015,.011,nu)*38.*(.064+.93*trans)*(1.-S(.26,.805,storm));
 return grad;
}
void main(){
 float a=(uv.x-.5)*TAU;float el=mix(-.08,PI*.5,uv.y);
 vec3 r=vec3(sin(a)*cos(el),sin(el),-cos(a)*cos(el));
 outDome=vec4(midair(r),1);
}