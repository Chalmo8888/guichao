"""Offline 3-D renderer. Run via studio.ps1 environment. Film modules contain the locked edit."""
from model import *
import os, subprocess,time,json,importlib.util,argparse,traceback
import moderngl as gl
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
ROOT=Path(__file__).resolve().parent
def folder(i):return next(ROOT.glob(f'{i:02d}_*'))
def load(i):
    path=folder(i)/'三维工程'
    sys.path.insert(0,str(path))
    spec=importlib.util.spec_from_file_location(f'film{i}',path/'film.py')
    film=importlib.util.module_from_spec(spec);spec.loader.exec_module(film)
    film.folder=folder(i)
    return film
def caption(size,lines):
    if lines=='TIDE_MARK':
        from tide_mark import draw
        return draw(size).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    w,h=size;mult=2;img=Image.new('L',(w*mult,h*mult));d=ImageDraw.Draw(img)
    for string,y,hgt,spacing,font,*opts in lines:
        x=opts[0] if opts else .5
        font=ImageFont.truetype('C:/Windows/Fonts/'+font,int(hgt*mult*h))
        a=[d.textlength(c,font=font) for c in string]
        left=x*w*mult-(sum(a)+(len(a)-1)*spacing*h*mult)/2
        for ch,lench in zip(string,a):
            d.text((left+lench*.5,y*h*mult),ch,font=font,anchor='mm',fill=255)
            left+=lench+spacing*h*mult
    return img.resize(size,Image.Resampling.LANCZOS).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def titles(cn,en,f='STZHONGS.TTF'):
    return [(cn,.468,.133,.056,f),(en,.607,.023,.012,'times.ttf')]
QUAD="""#version 430
out vec2 uv;
void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(uv*2.-1.,0.,1.);
}
"""
MESH="""in vec3 aPos,aNorm,aColor,aProps;
out vec3 P,N,C,B,L;
void main(){
 P=aPos;N=aNorm;C=aColor;B=aProps;
 deform(P,N,C,B);
 L=P;
 P=(MODEL*vec4(P,1)).xyz;
 N=mat3(transpose(inverse(MODEL)))*N;
#ifdef SHADOW_PASS
 gl_Position=SM*vec4(P,1.);
#else
 gl_Position=VP*vec4(P,1.);
 gl_Position.xy-=2.*JIT/RES*gl_Position.w;
#endif
}
"""
SURF="""in vec3 P,N,C,B,L;
out vec4 frag;
void main(){
 vec3 r=normalize(P-EYE);
 vec3 n=normalize(N);
 if(dot(n,r)>0.)n=-n;
 frag=vec4(clamp(surface(P,n,C,B,r,L),0.,200.),1.);
}
"""
BG="""in vec2 uv;
out vec4 frag;
void main(){
 vec3 r=viewray(gl_FragCoord.xy);float d=FAR*4.;
 frag=vec4(clamp(world(r,d),0.,200.),1.);
 gl_FragDepth=min(.9999999,devicez(d*dot(r,-CAM[2])));
}
"""
def put(prog,key,a):
    if key not in prog:return
    if isinstance(a,np.ndarray) and a.ndim==2:prog[key].write(a.T.astype('f').tobytes())
    elif isinstance(a,(list,tuple,np.ndarray)):prog[key].value=tuple(a)
    else:prog[key].value=a
def matvp(cam,aspect):
    rot=cammatrix(cam.eye,cam.target,cam.roll)
    v=M();v[:3,:3]=rot.T;v[:3,3]=-rot.T@cam.eye
    n,f=cam.near,cam.far
    pr=np.zeros((4,4),'f');pr[0,0]=2*cam.lens/aspect;pr[1,1]=2*cam.lens
    pr[2,2]=(f+n)/(n-f);pr[2,3]=2*n*f/(n-f);pr[3,2]=-1.
    sm=M();sm[:3,:3]=cammatrix(cam.sun,(0,0,0)).T
    sm[:3,3]=-sm[:3,:3]@np.array(cam.sunlook)
    sm=M(s=[1/cam.span,1/cam.span,-.22/cam.span])@sm
    return rot,pr@v,sm
class Renderer:
    def __init__(self,film,w,h,quality):
        start=time.perf_counter()
        self.quality=quality
        self.f=film; self.w=w; self.h=h;self.size=(w,h)
        ctx=self.ctx=gl.create_standalone_context(require=430)
        self.stage=st=Stage(film.folder)
        film.build(st)
        print('GPU',ctx.info['GL_RENDERER'],'Build',round(time.perf_counter()-start,2),'sec',flush=True)
        def source(name,fallback=''):
            p=film.folder/'三维工程'/(name+'.glsl')
            return p.read_text('utf8')+'\n' if p.exists() else fallback+'\n'
        common=(ROOT/'common.glsl').read_text('utf8')+f'\n#define QUALITY {quality}\n'+source('library')
        vert=common+source('deform','void deform(inout vec3 p,inout vec3 n,inout vec3 c,inout vec3 b){}')
        bg=common+source('orbit')+source('world')+BG
        ps=common+source('sea')+source('surface')+SURF
        post=common+'uniform sampler2D hdr;\n'+source('fx','vec3 customPost(vec3 c,vec2 uv,float depth){return c;}')+(ROOT/'post.glsl').read_text('utf8')
        def prog(v,f):
            return ctx.program(vertex_shader=v,fragment_shader=f)
        self.pr=[prog(vert+'#define SHADOW_PASS\n'+MESH,'#version 430\nvoid main(){}'),prog(QUAD,bg),prog(vert+MESH,ps),prog(QUAD,post)]
        self.bg=ctx.vertex_array(self.pr[1],[]);self.post=ctx.vertex_array(self.pr[3],[])
        self.pr.append(prog(QUAD,common+source('dome')))
        self.dome=ctx.vertex_array(self.pr[4],[])
        self.pr.append(prog(common+source("particles"),common+source("sparks")))
        self.sparks=ctx.vertex_array(self.pr[5],[])
        self.vao={};buffers={};total=0
        for name,(mesh,tf,sh) in st.objects.items():
            if id(mesh) not in buffers:
                v,i=mesh.arrays();total+=len(i)
                buffers[id(mesh)]=ctx.buffer(v.tobytes()),ctx.buffer(i.tobytes())
            vb,ib=buffers[id(mesh)]
            def vao(pr):return ctx.vertex_array(pr,[(vb,'3f 3f 3f 3f','aPos','aNorm','aColor','aProps')],ib,skip_errors=True)
            self.vao[name]=(vao(self.pr[0]) if sh else None,vao(self.pr[2]))
        print('Parts',len(st.objects),'Triangles',total,flush=True)
        def tex(n,size,comp=1,typ='f1',data=None,repeat=False):
            t=ctx.texture(size,comp,data=data,dtype=typ);t.repeat_x=repeat;t.repeat_y=repeat
            t.use(n);return t
        self.hdr=tex(0,self.size,4,'f2')
        self.dep=ctx.depth_texture(self.size); self.dep.compare_func='';self.dep.filter=gl.NEAREST,gl.NEAREST;self.dep.use(1)
        self.fb=ctx.framebuffer([self.hdr],self.dep)
        sz=2048 if quality<2 else 4096
        sw,sh=(1152,384) if quality<2 else (2560,864) if quality==2 else (4096,1280)
        self.cloud=tex(10,(sw,sh),4,'f2');self.cloud.repeat_x=True
        self.cf=ctx.framebuffer([self.cloud])
        self.mirror=tex(11,(max(480,w//2),max(204,h//2)),4,'f2')
        self.mf=ctx.framebuffer([self.mirror],ctx.depth_renderbuffer(self.mirror.size))
        self.broad=ctx.depth_texture((sz,sz));self.broad.repeat_x=self.broad.repeat_y=False;self.broad.use(12)
        self.bf=ctx.framebuffer(depth_attachment=self.broad)
        rs=864 if quality>=3 else 640 if quality>=2 else 384
        self.probe_size=rs
        self.probe=tex(13,(rs*3,rs*2),4,'f2')
        self.nullprobe=ctx.texture((1,1),4)
        self.pf=ctx.framebuffer([self.probe],ctx.depth_renderbuffer(self.probe.size))
        self.sh=ctx.depth_texture((sz,sz));self.sh.repeat_x=self.sh.repeat_y=False;self.sh.use(2)
        self.sf=ctx.framebuffer(depth_attachment=self.sh)
        ar=np.random.default_rng(8420).integers(0,256,(512,512),dtype='u1')
        nd=np.stack([ar,np.roll(ar,(-17,-37),axis=(0,1))],axis=-1)
        self.noise=tex(3,(512,512),2,data=nd.tobytes(),repeat=True)
        self.title=tex(4,self.size,data=caption(self.size,film.TITLE).tobytes())
        self.title.build_mipmaps(0,6)
        self.title.use(4)
        self.extra=[];self.fields={}
        samplers={'hdr':0,'dep':1,'shadowTex':2,'noiseTex':3,'letter':4,'skyTex':10,'planar':11,'wideTex':12,'probeTex':13}
        for ix,(key,ar) in enumerate(st.extras.items(),5):
            ix=ix if ix<10 else ix+4
            samplers[key]=ix
            t=tex(ix,(ar.shape[1],ar.shape[0]),ar.shape[2] if ar.ndim>2 else 1,'f1' if ar.dtype==np.uint8 else 'f4',data=ar.tobytes(),repeat=True)
            t.build_mipmaps();self.extra.append(t);self.fields[key]=t
        self.output=ctx.framebuffer([ctx.texture(self.size,4,dtype='f4' if quality>=3 else 'f2')])
        self.down=ctx.simple_framebuffer(self.size,components=4,dtype='f1')
        for p in self.pr:
            for key,val in samplers.items():put(p,key,val)
            put(p,'RES',self.size)
        self.prev=None

    def sample(self,t,jit,weight,disk):
        ctx=self.ctx;cam=self.f.camera(t);st=self.stage
        aspect=self.w/self.h
        lens=np.zeros(2,dtype='f')
        if self.quality>=3 and cam.aperture>=.075:
            # Physical camera rays converge on the focus plane. The iris is slightly oval.
            r=cammatrix(cam.eye,cam.target,cam.roll)
            strength=.0131 if cam.aperture<1.4 else .0153
            aperture=V(disk[0]*.808,disk[1])*cam.aperture*strength
            delta=(r[:,:2]@aperture)*(cam.focus/cam.lens)
            cam.eye+=delta;cam.target+=delta
            lens=aperture/V(aspect,1.)
        rot,vp,sm=matvp(cam,aspect)
        vp[:2]+=vp[3:4]*2.*lens[:,None]
        bsm=sm.copy()
        bsm[:3,:3]*=cam.span/97.
        bsm[:3,3]=-(bsm[:3,:3]@V(0,4,-25))
        title,fade,tint=self.f.envelope(t)
        args=dict(SH=cam.shot,SKY=cam.sky,U=cam.u,T=t,Z=cam.z,AUX=cam.aux,SUN=cam.sun,CAM=rot,EYE=cam.eye,VP=vp,SM=sm,BIG=bsm,REFLECT=0,FOC=cam.lens,JIT=jit,LENS=lens,NEAR=cam.near,FAR=cam.far,AP=cam.aperture,FOCUS=cam.focus,EXPO=cam.expose,BLOOM=cam.bloom,GRADE=cam.grade,FADE=fade,TITLE=title,TINT=tint,WEIGHT=weight)
        if hasattr(self.f,'uniforms'):args.update(self.f.uniforms(t,cam,st))
        for prog in self.pr:
            for k,x in args.items():put(prog,k,x)
        if self.advance and hasattr(self.f,'prepare'):self.f.prepare(st,t,cam,self.fields)
        active={k:st.model(k,t,cam) for k in st.objects}
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func='<='
        self.noise.use(3)
        if cam.sky==1 and self.advance:
            self.cf.use();self.cf.clear()
            self.dome.render(vertices=3)
            self.cloud.build_mipmaps(0,7);self.cloud.use(10)
            self.bf.use();self.bf.clear()
            put(self.pr[0],'SM',bsm)
            for k,m in active.items():
                if m is None or self.vao[k][0] is None:continue
                put(self.pr[0],'MODEL',m);self.vao[k][0].render()
            self.broad.use(12)
            put(self.pr[0],'SM',sm)
        self.sf.use();self.sf.clear()
        for k,m in active.items():
            if m is None or self.vao[k][0] is None:continue
            put(self.pr[0],'MODEL',m);self.vao[k][0].render()
        if cam.shot in (11,12) and self.advance:
            self.nullprobe.use(13)
            self.pf.use();self.pf.clear()
            rs=self.probe_size
            probe_pos=self.f.probe(t,cam)
            put(self.pr[2],'EYE',probe_pos);put(self.pr[2],'REFLECT',2)
            for face,n in enumerate(((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))):
                ctx.viewport=(rs*(face%3),rs*(face//3),rs,rs)
                probe_cam=Cam(0,0,0,1,probe_pos,probe_pos+V(*n),.5,near=.001,far=500.)
                _,probe_vp,_=matvp(probe_cam,1.)
                put(self.pr[2],'VP',probe_vp)
                for k,m in active.items():
                    if m is None or k.startswith(('05','06','FX')):continue
                    put(self.pr[2],'MODEL',m);self.vao[k][1].render()
            put(self.pr[2],'EYE',cam.eye);put(self.pr[2],'VP',vp);put(self.pr[2],'REFLECT',0)
            self.probe.build_mipmaps(0,5);self.probe.use(13)
        if cam.shot==12 and self.advance:
            # Solid plate for screen-space refraction through the thin film.
            self.mf.use();self.mf.clear()
            self.nullprobe.use(11)
            for k,m in active.items():
                if m is None or not k.startswith(('01','02')):continue
                put(self.pr[2],'MODEL',m);self.vao[k][1].render()
            self.mirror.build_mipmaps(0,6)
        if cam.sky==1 and cam.aux[0]>.0 and self.advance:
            self.mf.use();self.mf.clear()
            self.nullprobe.use(11)
            mm=M((0,2*cam.aux[0],0),s=(1,-1,1))
            put(self.pr[2],'REFLECT',1);put(self.pr[2],'VP',vp@mm)
            put(self.pr[2],'EYE',tr(mm,cam.eye))
            for k,m in active.items():
                if m is None or k.startswith(('06','05 | SALT','FX')):continue
                put(self.pr[2],'MODEL',m);self.vao[k][1].render()
            put(self.pr[2],'REFLECT',0);put(self.pr[2],'VP',vp);put(self.pr[2],'EYE',cam.eye)
            self.mirror.build_mipmaps(0,7)
        self.mirror.use(11)
        self.fb.use();ctx.viewport=(0,0,self.w,self.h);self.fb.clear()
        self.sh.use(2);self.noise.use(3);self.bg.render(vertices=3)
        for k,m in active.items():
            if m is None:continue
            put(self.pr[2],'MODEL',m);self.vao[k][1].render()
        count=self.f.particle_count(cam)
        if count:
            self.fb.depth_mask=False
            ctx.enable(gl.BLEND)
            ctx.blend_func=gl.ONE,gl.ONE
            self.sparks.render(vertices=count*6)
            ctx.disable(gl.BLEND)
            self.fb.depth_mask=True
        self.output.use()
        self.hdr.build_mipmaps(0,7);self.hdr.use(0);self.dep.use(1);self.title.use(4)
        ctx.enable_only(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE
        self.post.render(vertices=3)
    def resolve16(self):
        # Preserve the linear combination of shutter and lens samples up to the final 10-bit encode.
        ctx=self.ctx
        if not hasattr(self,'resolved16'):
            vs=QUAD
            fs="""#version 430
            in vec2 uv;
            uniform sampler2D averageImage;
            layout(location=0) out uvec4 rawRGBA;
            void main(){
                vec3 c=texelFetch(averageImage,ivec2(gl_FragCoord.xy),0).rgb;
                rawRGBA=uvec4(uvec3(round(65535.*clamp(c,0.,1.))),65535u);
            }
            """
            self.p16=ctx.program(vertex_shader=vs,fragment_shader=fs)
            put(self.p16,'averageImage',18)
            self.v16=ctx.vertex_array(self.p16,[])
            self.resolved16=ctx.framebuffer([ctx.texture(self.size,4,dtype='u2')])
        self.output.color_attachments[0].use(18)
        self.resolved16.use();self.v16.render(vertices=3)
        return self.resolved16.read(components=4,alignment=1,dtype='u2')
    def frame(self,t,aa=1,shutter=.42,wide=False):
        self.output.use();self.output.clear(0,0,0,0)
        if self.quality>=3:shutter=.476
        off=[(0,0)] if aa==1 else [((i+.5)/aa-.5,(((i*max(1,(aa//2)*2-1)+aa//4)%aa)+.5)/aa-.5) for i in range(aa)]
        if aa==4:off=[(-.375,-.125),(.125,-.375),(.375,.125),(-.125,.375)]
        if aa==2:off=[(-.23,.23),(.23,-.23)]
        if aa>4:
            def vdc(n):
                a=0.; d=.5
                while n>0:a+=d*(n%2);n>>=1;d*=.5
                return a
            off=[((i+.5)/aa-.5,vdc(i)-.5+.5/aa) for i in range(aa)]
        for i,o in enumerate(off):
            self.advance=i==0
            tj=t+((i+.5)/aa-.5)*shutter/24
            if cut(self.f.CUTS,tj)[0]!=cut(self.f.CUTS,t)[0]:tj=t
            # The lens and shutter sequences are decorrelated. All taps stay within the shot.
            n=(i*(aa//2-1))%aa if aa%4==0 else i
            angle=2.3999632297*n+.57
            radius=sqrt((n+.5)/aa) if aa>1 else 0.
            iris=(radius*cos(angle),radius*sin(angle))
            self.sample(max(0,tj),o,1/aa,iris)
        self.ctx.disable(gl.BLEND)
        if wide:return self.resolve16()
        self.ctx.copy_framebuffer(self.down,self.output)
        return self.down.read(components=3,alignment=1)
    def image(self,t,aa):
        return Image.frombytes('RGB',self.size,self.frame(t,aa)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('id',type=int);p.add_argument('--w',type=int,default=960);p.add_argument('--aa',type=int,default=1);p.add_argument('--quality',type=int,default=1)
    p.add_argument('--times',type=float,nargs='+');p.add_argument('--shots',type=int,nargs='+');p.add_argument('--render',action='store_true')
    p.add_argument('--board',type=int,default=0);p.add_argument('--force',action='store_true');p.add_argument('--poster',type=float)
    p.add_argument('--tag',default='');p.add_argument('--crf',type=int,default=14)
    a=p.parse_args();f=load(a.id);h=round(a.w*.425/2)*2;w=a.w
    ren=Renderer(f,w,h,a.quality)
    dest=f.folder/'样片';out=f.folder/'镜头'
    ids=a.shots if a.shots is not None else list(range(len(f.CUTS)-1))
    times=a.times or [float(lerp(*f.CUTS[i:i+2],.5)) for i in ids]
    if a.poster is not None:
        ren.image(a.poster,a.aa).save(dest/'主视觉.png',compress_level=3);return
    if a.render:
        for j in ids:
            start,end=f.CUTS[j:j+2]
            final=out/f'{a.tag}{j:02d}.mp4'
            if final.exists() and not a.force:continue
            if __import__('shutil').disk_usage(out).free<3e9:raise RuntimeError('E drive low space')
            temp=out/(final.stem+'.partial.mp4')
            cmd=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','pipe:0','-an','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','fast','-threads','5','-crf',str(a.crf),'-g','48','-movflags','faststart',str(temp)]
            enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
            count=round((end-start)*24)
            began=time.time()
            for k in range(count):
                t=start+(k+.5)/24
                d=ren.frame(t,a.aa)
                enc.stdin.write(d)
                if k in (0,count//2,count-1):
                    im=Image.frombytes('RGB',(w,h),d).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                    im.thumbnail((960,408));im.save(dest/f'{a.tag}S{j:02d}_{k:03d}.jpg',quality=94)
                if k%48==0:print(f'{time.strftime("%H:%M:%S")} shot {j:02d} {k+1}/{count} {(k+1)/(time.time()-began):.2f}fps',flush=True)
            enc.stdin.close()
            if enc.wait():raise RuntimeError(temp)
            temp.replace(final)
            print('done',final.name,round(time.time()-began,2),flush=True)
    else:
        if a.board:
            tw=min(480,w);th=round(tw*h/w)
            board=Image.new('RGB',(tw*a.board,(th+18)*math.ceil(len(times)/a.board)),(12,14,18));draw=ImageDraw.Draw(board)
        for i,t in enumerate(times):
            began=time.time();img=ren.image(t,a.aa)
            img.save(dest/f'{a.tag}T{t:06.2f}.jpg',quality=96,subsampling=0)
            if a.board:
                x=i%a.board*tw;y=i//a.board*(th+18)
                board.paste(img.resize((tw,th),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+4,y+2+th),f'{cut(f.CUTS,t)[0]:02d}   {t:.2f}s',fill='white')
            print(t,round(time.time()-began,3),flush=True)
        if a.board:board.save(dest/(a.tag+'board.jpg'),quality=94)
if __name__=='__main__':main()
