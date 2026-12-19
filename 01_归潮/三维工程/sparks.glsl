in vec2 UVP;
flat in vec3 intensity;
flat in float kind;
flat in vec3 seedP;
out vec4 particle;
void main(){
 float energy=exp(-dot(UVP,UVP)*3.87);
 if(kind==1.)energy=exp(-UVP.y*UVP.y*6.4)*S(-1.,.821,UVP.x)*S(1.,.76,UVP.x);
 if(kind==2.){
    float u=(UVP.x+1.)*.5;
    vec2 p=vec2(u,UVP.y);
    float a=noise(vec2(u*11.+T*1.293,seedP.x*17.3));
    float b=noise(vec2(u*24.+T*2.73,p.y*4.+seedP.z*13.3));
    float offset=(a-.45)*.34*(1.-u);
    float crossp=UVP.y-offset;
    float width=.079+.213*(1.-u)*(.34+a);
    float halo=exp(-4.91*abs(crossp))*.674;
    float jet=exp(-sq(crossp/width)*1.7);
    float head=exp(-sq(crossp/.173)-sq((u-.943)*49.));
    float core=exp(-sq(crossp/.047)-sq((u-.914)*7.41));
    float fade=S(.0,.348,u)*S(1.,.942,u);
    vec3 c=(jet*(.39+1.19*b)+halo*(.66+b))*sq(u)*2.336*intensity;
    c+=intensity*(head*vec3(14.,17.,22.)+core*vec3(2.63,3.5,4.6));
    c+=intensity*(.191+.69*b)*S(.84,.0,abs(crossp))*.31;
    particle=vec4(c*fade,0.);
    return;
 }
 if(kind==3.){
    float y=UVP.y+.036*UVP.x;
    energy=exp(-6.1*y*y)*S(1.,.71,abs(UVP.x))*(.64+.26*UVP.x);
 }
 if(kind==4.){
    float wobble=sin(T*7.36+13.7*seedP.y);
    vec2 uv=UVP*vec2(.911+.073*wobble,1.03-.056*wobble);
    float rad=length(uv)+.057*uv.y*sin(5.1*uv.x+wobble*1.66);
    float hv=sq(1.-sat(dot(UVP,vec2(-.473,.71))));
    float rim=exp(-sq((rad-.697)*7.))*hv;
    float glint=exp(-dot(UVP-vec2(-.262,.417),UVP-vec2(-.262,.417))*47.);
    energy=.78*rim+glint*2.29+.089*S(.783,.074,rad);
 }
 if(kind==5.){
    float core=dot(UVP*vec2(.66,1.),UVP*vec2(.66,1.));
    energy=exp(-core*6.1)*S(1.,.47,abs(UVP.x));
 }
 particle=vec4(intensity*energy,0.);
}