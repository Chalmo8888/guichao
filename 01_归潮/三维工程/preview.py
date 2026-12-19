"""Bake deformation fields and the orbital proxy surfaces into an editable Blender layout.
All phase, height and ripple functions are shared with the finished renderer.
"""
from studio import *
def bake(f,stage):
    dest=stage.folder/'三维工程'
    read=lambda key:(dest/(key+'.glsl')).read_text('utf-8')
    vert=(ROOT/'common.glsl').read_text('utf8')+'\n#define QUALITY 2\n'+read('library')+'\n'+read('deform')
    terrain=read('orbit').split('vec3 starCreek')[0]
    planet=read('orbit').split('vec3 dayColor')[1].split('float strength=dot(n,SUN)')[0]
    vert+='\n'+terrain+'\nvec3 dayColor'+planet+'''
        return mix(c,vec3(.86,.9,.93),cloud*(.17+.652*day));
    }
    in vec3 aP;
    uniform int K;
    out vec3 P,C;
    void main(){
        P=aP;
        C=vec3(1);
        if(K==51 || K==52) C=dayColor(normalize(aP),-normalize(aP),0.,float(K-51),1.);
        if(K==9){
            vec4 salt=saltDSP(aP.xz);
            P.y=salt.x;
            C=pow(textureLod(saltMap,aP.xz*.356,1.1).rgb,vec3(2.2));
            C=mix(C*vec3(1.05,.98,.9),vec3(.72,.613,.465),.26+.56*salt.y);
        }
        if(K==31){P.y=waves(aP.xz,-1.2+log2(max(1.,length(aP.xz)*.1))).x;}
        if(K==34||K==4||K==8||K==24||K==25||K==26||K==27||K==30){
            vec3 n=normalize(aP);
            vec3 props=vec3(float(K),.1,1.);
            deform(P,n,C,props);
        }
    }
    '''
    ctx=gl.create_standalone_context(require=430)
    framebuffer=ctx.simple_framebuffer((4,4));framebuffer.use()
    pr=ctx.program(vertex_shader=vert,varyings=['P','C'])
    ar=np.random.default_rng(8420).integers(0,256,(512,512),dtype='u1')
    noise=np.stack([ar,np.roll(ar,(-17,-37),axis=(0,1))],axis=-1)
    fields={}
    for j,key in enumerate(['noiseTex','saltMap','swellMap','windMap','rippleMap']):
        ar=noise if key=='noiseTex' else stage.extras[key]
        tex=ctx.texture((ar.shape[1],ar.shape[0]),ar.shape[2],data=ar.tobytes(),dtype='f1' if ar.dtype==np.uint8 else 'f4')
        tex.build_mipmaps();tex.use(j);fields[key]=tex;put(pr,key,j)
    def get(k,p,times):
        vb=ctx.buffer(np.ascontiguousarray(p,dtype='f').tobytes());out=ctx.buffer(reserve=len(p)*24)
        vao=ctx.vertex_array(pr,[(vb,'3f','aP')])
        put(pr,'K',int(k))
        for t in times:
            c=f.camera(t)
            for key,value in dict(T=t,SH=c.shot,SKY=c.sky,AUX=c.aux,U=c.u,**f.uniforms(t,c,stage)).items():put(pr,key,value)
            if k in (31,34):f.prepare(stage,t,c,fields)
            vao.transform(out,mode=gl.POINTS,vertices=len(p))
            v=np.frombuffer(out.read(),dtype='f').reshape(-1,6)
            assert np.isfinite(v).all() and np.max(np.abs(v[:,:3]))>=.00001,(k,t)
            yield v[:,:3],v[:,3:]
        vao.release();out.release();vb.release()
    def replace(name,mesh):
        old,tf,sh=stage.objects[name]
        stage.put(name,mesh,tf,sh)
    # Displace and colour the salt geometry with exactly the same 3-D noise field.
    name='05 | SALT • displaced flats'
    mesh=stage.objects[name][0];v,ix=mesh.arrays()
    n=round(sqrt(len(v)));step2=np.s_[::2,::2]
    p=v.reshape(n,n,-1)[step2].reshape(-1,12)
    points,color=next(get(9,p[:,:3],[26.5]))
    g=Mesh();g.add(points,grididx((n+1)//2,(n+1)//2)[:,::-1],mat('ecd4a7',9),[0,1,0])
    g.arrays()[0][:,6:9]=np.clip(color,.0,1.);replace(name,g)
    for halite in ['06 | SALT • halite','06 | SALT • mooring crust']:
        v=stage.objects[halite][0].arrays()[0]
        v[:,:3]=next(get(8,v[:,:3],[26.5]))[0]
        stage.put(halite,stage.objects[halite][0],lambda t,c:M((0,-.081*step(91.16,94.4,t),0)) if c.sky==1 and c.aux[0]<.35 else None)
    # The planar ocean is evaluated in world space to allow free orbiting in the viewport.
    name='FX | SEA • tessellated water'
    n=141;w=np.linspace(-1.,1.,n)
    w=8.13*w+9.73*w**3+34*w**7+265*w**19
    x,z=np.meshgrid(w,w)
    p=np.stack([x,x*0,z],-1).reshape(-1,3)
    g=stage.group(name,lambda t,c:M((0,c.aux[0],0)) if c.sky==1 and c.shot>=13 else None)
    g.add(p,grididx(n,n)[:,::-1],mat('197e8f',31),[0,1,0])
    shapes={}
    def sample(name,k,a,b,inc):
        v,_=stage.objects[name][0].arrays()
        frames=sorted(set(list(range(int(a*24),int(b*24),inc))+[int(b*24)-1]))
        times=[(q+.5)/24 for q in frames]
        pts=np.stack([p for p,c in get(k,v[:,:3],times)])
        if k==4: # one undeformed key for the earlier lock sequence
            pts=np.concatenate([v[None,:,:3],pts])
            frames.insert(0,0)
        v[:,:3]=pts[0]
        shapes[name]=([i+1 for i in frames],pts)
        print('Bake',name,len(frames),'keys',len(v),'verts',flush=True)
    sample(name,31,91,120,4)
    spray='FX | SEA • climbing spray'
    n,m=256,11
    angle,u=np.meshgrid(np.linspace(0,2*pi,n+1),np.linspace(0,1,m+1))
    p=np.stack([np.cos(angle),u,np.sin(angle)],-1)
    sk=Mesh()
    sk.add(p,grididx(m+1,n+1),mat('87bcda',34),[0,1,0])
    replace(spray,sk)
    # Evaluate only the two active wave events. Hidden intervals need no keys.
    frames=[i for i in range(int(99.64*24),int(107.42*24)) if i<101.5*24 or i>=105.54*24]
    pts=np.stack([v for v,c in get(34,p.reshape(-1,3),[(q+.5)/24 for q in frames])])
    sk.arrays()[0][:,:3]=pts[0]
    shapes[spray]=([i+1 for i in frames],pts)
    for label,k,a,b in [('lamella',25,87.79,91.),('crown',26,87.79,88.65),('heavy rim',30,87.79,88.65),('rebound',27,88.25,89.21)]:
        nm='FX | DROPLET • '+label
        n,m=(128,46) if k!=30 else (160,12)
        angle,rad=np.meshgrid(np.linspace(0,2*pi,n+1),np.linspace(.00001,1.,m+1))
        p=np.stack([np.cos(angle),rad,np.sin(angle)],-1)
        g=Mesh();g.add(p,grididx(m+1,n+1)[:,::-1],mat('92b7ca',k),[0,1,0]);replace(nm,g)
        old,tf,sh=stage.objects[nm]
        stage.put(nm,g,lambda t,c,a=a,b=b,tf=tf:tf(t,c) if a<t<b else None,False)
        sample(nm,k,a,b,1)
    sample('FX | DROPLET • first rain',24,82.,87.91,3)
    sample('10 | ICE • first water',4,80.61,82.,2)
    for day in [0,1]:
        globe=Mesh();globe.ball((0,0,0),1.,mat('378eba' if day else 'a27956'),308)
        v,_=globe.arrays()
        v[:,6:9]=np.clip(next(get(51+day,v[:,:3],[0.]))[1],0,1)
        def pose(t,c,day=day):
            if c.sky==2 and day==0:return M(c.eye+unit([.107,-.931,-.412])*140.,(0,.018*t,0),140.*sqrt(1-.523**2))
            if (day==0 and c.shot in (0,1,8)) or (day==1 and c.shot==17):return M(r=(0,.018*t,0))
        stage.put('11 | PLANET • '+['arid','ocean'][day],globe,pose)
    bands=Mesh()
    rng=random.Random(9237)
    for a,b in [(1.178,1.182),(1.248,1.669),(1.703,1.711),(1.74,1.75),(1.776,2.014),(2.049,2.236),(2.255,2.263)]:
        r=a
        while r<b:
            w=min(b-r,rng.uniform(.007,.032))
            bands.lathe([(r,.0),(r+w,.0)],mat(rng.choice(['8ba9cb','6f889b','b1d2e2','c8ccce','baa59a'])),224)
            r+=w+rng.random()**4*.007
    def ring(t,c):
        if c.shot in (1,8):
            U=c.u if c.shot==8 else 0.
            return M(s=1.-.655*step(.0,.976,U)**2)
    stage.put('11 | PLANET • reservoir',bands,ring)
    ctx.release()
    return shapes
