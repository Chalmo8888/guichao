"""Wind-driven spectral surface. Waves here are measured in metres.
Three frequency bands, all moving with gravity/capillary dispersion.
The output maps contain elevation, two analytic slopes and compression.
"""
from model import *
from scipy import fft
import functools
class Spectrum:
    def __init__(self,n,size,peak,spread,wind,seed):
        k=2*np.pi*fft.fftfreq(n,d=size/n)
        x,z=np.meshgrid(k,k)
        mag=np.maximum(.0001,np.hypot(x,z))
        D=np.maximum(0.,(wind[0]*x+wind[1]*z)/mag)
        k0=2*pi/peak
        kmax=pi*n/size
        P=np.exp(-1.13*(k0/mag)**2-.75*(mag/(.61*kmax))**4)*(D**spread+.004)/mag**4
        P[0,0]=0.
        # Periodicity of each octave exceeds its useful focal range
        rnd=np.random.default_rng(seed)
        spec=(rnd.normal(size=mag.shape)+1j*rnd.normal(size=mag.shape))*np.sqrt(P/P.sum())*n*n
        self.omega=(-1j*np.sqrt(9.81*mag+.000074*mag**3)*(.84 if size>10 else .71)).astype('complex64')
        self.A=np.stack([spec,1j*x*spec,1j*z*spec,mag*spec],0).astype('complex64')
    def frame(self,t):
        phase=np.exp(self.omega*np.float32(t))
        waves=fft.ifft2(self.A*phase,axes=(1,2),workers=3,overwrite_x=True)
        return np.ascontiguousarray(waves.real.transpose(1,2,0))
@functools.lru_cache(1)
def spectra():
    return [Spectrum(256,51.2,9.16,4.326,(.38,.925),8327),
            Spectrum(256,9.7,1.33,2.44,(-.254,.967),3384),
            Spectrum(256,1.31,.186,1.21,(.56,.828),19242)]
def prepare(st,t,c,gpu):
    if c.sky!=1 or c.shot<13:return
    light=c.shot==14 and t>=101.5 and 'photonMap' in gpu
    buffers=[]
    for (j,f),key in zip(enumerate(spectra()),('swellMap','windMap','rippleMap')):
        m=f.frame(t-91.)
        g=gpu[key]
        g.write(m.tobytes());g.build_mipmaps(0,7)
        g.use(14+j)
        if light:buffers.append(m)
    if light:
        g=gpu['photonMap']
        g.write(trace_caustic(buffers,c,t).tobytes())
        g.build_mipmaps(0,7)
        g.use(17)
def build(st):
    # Fan is evaluated in the horizontal camera frame by the vertex shader.
    n,m=844,579
    x,z=np.meshgrid(np.linspace(-1,1,n+1,dtype='f'),np.linspace(0,1,m+1,dtype='f'))
    grid=np.stack([x,x*0,z],-1)
    for name in ['swellMap','windMap','rippleMap']:
        st.extras[name]=np.zeros((256,256,4),'f')
    st.extras['photonMap']=np.zeros((448,448,4),'f')
    st.group('FX | SEA • tessellated water',lambda t,c:M() if c.sky==1 and c.shot>=13 else None,False).add(grid,grididx(m+1,n+1),mat('0079bc',31),[0,1,0])


    # Upturned, perforated water sheet that peels from the wall of the hull.
    m,n=53,978
    a,r=np.meshgrid(np.linspace(0,2*pi,n+1),np.linspace(0,1,m+1))
    sheet=np.stack([np.cos(a),r,np.sin(a)],-1)
    st.group('FX | SEA • climbing spray',lambda t,c:M() if (99.689<t<101.5 or 105.57<t<107.37) and c.sky==1 else None,False).add(sheet,grididx(m+1,n+1),mat('87bcda',34),[0,1,0])

@functools.lru_cache(1)
def ray_grid():
    # 7.4 m across. Each spectral cell is sampled by many collimated rays.
    n=1120
    axis=(np.arange(n,dtype='f')+.5)*(7.4/n)
    x,z=np.meshgrid(axis-4.19,axis-2.84)
    return x,z,[(u*256./size+256.*phase-.5,v*256./size+256.*phase-.5)
                for size,phase,u,v in [(51.2,.503,x,z),(9.7,.205,x,z),(1.31,.117,x,z)]]
def trace_caustic(bands,cam,t):
    # Project the refracted sun through this frame's moving surface. Rasterize its
    # irradiance at four receiver depths for parallax on the swinging anchor links.
    import cv2
    cv2.setNumThreads(2)
    x,z,maps=ray_grid()
    storm=cam.aux[1]
    def sample(j):
        return cv2.remap(bands[j],*maps[j],cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    a=sample(0)*(.069+.104*storm)
    b=sample(1)*(.0093+.0131*storm)
    c=sample(2)*(.00092+.00079*storm)
    s1=(-.361*x-1.046*z)+t*1.534
    s2=(1.611*x-.611*z)+t*2.06+.92
    w=np.clip((4.-np.hypot(x,z))/2.88,0,1)
    w=w*w*(3.-2.*w)
    ca=.83-.52*w
    cb=.48+.43*w
    h=ca*a[:,:,0]+cb*(.103*np.sin(s1)+.071*np.sin(s2))+b[:,:,0]+c[:,:,0]
    l1=.103*np.cos(s1)
    l2=.071*np.cos(s2)
    nx=-(ca*a[:,:,1]+cb*(-.361*l1+1.611*l2)+b[:,:,1]+.59*c[:,:,1])
    nz=-(ca*a[:,:,2]+cb*(-1.046*l1-.611*l2)+b[:,:,2]+.59*c[:,:,2])
    ny=1./np.sqrt(1.+nx*nx+nz*nz)
    nx*=ny
    nz*=ny
    # Snell at the air/water boundary.
    ix,iy,iz=.517,-.803,.303
    eta=.75019
    d=ix*nx+iy*ny+iz*nz
    f=eta*d+np.sqrt(np.maximum(.0001,1.-eta**2*(1.-d*d)))
    inv=1./np.maximum(.18,f*ny-eta*iy)
    u,v=(eta*ix-f*nx)*inv,(eta*iz-f*nz)*inv
    radius=np.hypot(x-.024,z)
    energy=np.clip((radius-.87)*4.8,.035,1.)
    n=448
    field=np.empty((n,n,4),'f')
    for j in range(4):
        dy=np.maximum(.0,h+.124+j*.487)
        i=np.floor((x+u*dy+4.19)*(n/7.4)).astype('i')
        k=np.floor((z+v*dy+2.84)*(n/7.4)).astype('i')
        loc=np.clip(k*n+i,0,n*n-1)
        flux=np.bincount(loc.ravel(),weights=energy.ravel(),minlength=n*n).reshape(n,n).astype('f')
        flux[[0,-1],:]=0.
        field[:,:,j]=cv2.GaussianBlur(flux,(7,7),.756+j*.102)*(n/len(x))**2
    return field
