"""Evaluate the actual film sky shaders on the equirectangular camera gate for Blender."""
from studio import *
import cv2
cv2.setNumThreads(2)
def skies(f):
    work=f.folder/'三维工程'/'天光'
    work.mkdir(parents=True,exist_ok=True)
    ctx=gl.create_standalone_context(require=430)
    read=lambda src:(work.parent/(src+'.glsl')).read_text(encoding='utf8')+'\n'
    common=(ROOT/'common.glsl').read_text(encoding='utf8')+'\n#define QUALITY 3\n'+read('library')
    dome=ctx.program(vertex_shader=QUAD,fragment_shader=common+read('dome'))
    sky=ctx.program(vertex_shader=QUAD,fragment_shader=common+read('orbit')+read('world')+"""
    in vec2 uv;
    out vec4 result;
    void main(){
        float a=(.5-uv.x)*TAU;
        float h=(uv.y-.5)*PI;
        vec3 r=vec3(cos(a)*cos(h),sin(h),-sin(a)*cos(h));
        float farpoint=500.;
        vec3 c;
        if(SKY==0){
            c=starCreek(r);
            c+=vec3(.00021,.00042,.0011);
        }else{
            c=world(r,farpoint);
            if(SKY==1&&!under()){
               vec3 base=mix(vec3(.034,.025,.017),vec3(.003,.018,.029),S(89.,99.,T));
               c=mix(c,base,S(-.012,-.19,r.y));
            }
        }
        result=vec4(clamp(c,vec3(.00005),vec3(42.)),1.);
    }""")
    skyquad=ctx.vertex_array(sky,[])
    cloudquad=ctx.vertex_array(dome,[])
    w,h=3072,1536
    ar=np.random.default_rng(8420).integers(0,256,(512,512),dtype='u1')
    nd=np.stack([ar,np.roll(ar,(-17,-37),axis=(0,1))],axis=-1)
    noise=ctx.texture((512,512),2,nd.tobytes());noise.use(0)
    cloud=ctx.texture((w,1024),4,dtype='f2');cloud.repeat_y=False;cloud.use(1)
    cf=ctx.framebuffer(color_attachments=[cloud])
    world=ctx.texture((w,h),4,dtype='f2')
    wf=ctx.framebuffer(color_attachments=[world])
    for tag,t in [('salt',27.719),('stars',10.1),('entry',71.34),('plume',78.39),('mist',84.),('squall',97.1),('below',103.1),('break',106.98),('morning',118.94)]:
        path=work/(tag+'.hdr')
        if path.exists() and '--force' not in sys.argv:continue
        c=f.camera(t)
        for pr in (dome,sky):
            for key,value in dict(SH=c.shot,SKY=c.sky,T=t,U=c.u,Z=c.z,SUN=c.sun,EYE=c.eye,AUX=c.aux,RES=(w,h),noiseTex=0,skyTex=1).items():put(pr,key,value)
        if c.sky==1:
            cf.use();cf.clear()
            cloudquad.render(vertices=3)
            cloud.build_mipmaps(0,7);cloud.use(1)
        wf.use();wf.clear();skyquad.render(vertices=3)
        a=np.frombuffer(wf.read(components=3,dtype='f4'),'f').reshape(h,w,3)
        assert np.isfinite(a).all() and a.max()>.001,tag
        ok,raw=cv2.imencode('.hdr',np.ascontiguousarray(a[::-1,:,::-1]));assert ok
        raw.tofile(str(path))
        print(tag,round(float(a.mean()),5),round(float(a.max()),3),len(raw),flush=True)
        time.sleep(1.13)
    # A pair of diffuse planetary globes, separate from the lighting domes. The
    # material computes its own day/night boundary as the camera and sun move.
    planet=read('orbit').split('float strength=dot(n,SUN)')[0]+"""
        float elev=fb(k*19.1+fil*2.37+vec3(.172,-.023,.104));
        vec3 white=mix(vec3(.92,.65,.51),vec3(.96,1.01,1.1),day);
        float shine=fb(524.*p+.941*erode);
        c*=.661+.651*shine;
        c+=mix(vec3(.041,.015,.001),vec3(.0,.044,.12),day);
        return mix(c,white*(.741+.461*elev),cloud*(.206+.762*day));
    }
    in vec2 uv;
    out vec4 result;
    uniform float FORM;
    void main(){
        float a=(.5-uv.x)*TAU;
        float h=(uv.y-.5)*PI;
        vec3 n=vec3(cos(a)*cos(h),sin(h),-sin(a)*cos(h));
        result=vec4(dayColor(n,-n,0.,FORM,1.),1.);
    }
    """
    pr=ctx.program(vertex_shader=QUAD,fragment_shader=common+planet)
    globe=ctx.vertex_array(pr,[])
    for day,name in enumerate(('arid','ocean')):
        path=work/('globe_'+name+'.hdr')
        if path.exists() and '--force' not in sys.argv:continue
        for key,value in dict(T=.0,FORM=float(day),noiseTex=0).items():put(pr,key,value)
        wf.use();wf.clear();globe.render(vertices=3)
        a=np.frombuffer(wf.read(components=3,dtype='f4'),'f').reshape(h,w,3)
        assert np.isfinite(a).all() and a.max()>.2,name
        ok,raw=cv2.imencode('.hdr',np.ascontiguousarray(a[::-1,:,::-1]));assert ok
        raw.tofile(str(path))
        print('Surface atlas',name,round(float(a.mean()),5),round(float(a.max()),3),len(raw),flush=True)
        time.sleep(1.31)
    ctx.release()
if __name__=='__main__':skies(load(1))
