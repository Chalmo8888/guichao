"""Recorded orchestral palette and spot effects. See 原声/采样 for sources."""
from sound import *
import functools
import soundfile as sf
from fractions import Fraction
def samplepitch(path):
    voice,name=path.stem.split('_',1)
    lo=name[0];sharp=len(name)>2
    step='C D EF G A B'.index(lo)+int(sharp)
    return step+12*(int(name[-1])+(1 if voice in ('harp','piano') else 2))
def playback(x,ratio):
    if abs(ratio-1)<.00002:return x
    rr=Fraction(float(ratio)).limit_denominator(500)
    return signal.resample_poly(x,rr.numerator,rr.denominator,axis=0).astype('f')
def maxrms(x):
    unit=round(R*.107)
    n=len(x)//unit
    a=x[:n*unit].reshape(n,-1)
    return np.sqrt(np.max(np.mean(a*a,axis=1)))+.0000003
class Orchestra:
    def __init__(self,room):
        self.a=room
        self.path=room.path/'采样'
        self.files={p.stem:p for p in self.path.iterdir() if p.suffix.lower() in ('.wav','.ogg','.mp3')}
        self.table={k:{} for k in ('bass','cello','viola','violin','horn','piano','harp','spic')}
        for name,p in self.files.items():
            if '_' in name and name.split('_')[0] in self.table:
                self.table[name.split('_')[0]][samplepitch(p)]=name
        self.rand=np.random.default_rng(2426).uniform
    @functools.lru_cache(58)
    def source(self,name):
        f=self.files[name]
        x,rate=sf.read(f,dtype='float32',always_2d=True)
        if x.shape[1]==1:x=np.repeat(x,2,axis=1)
        return playback(x,R/rate)
    @functools.lru_cache(52)
    def sample(self,inst,note):
        keys=self.table[inst]
        k=min(keys,key=lambda a:abs(a-note))
        x=self.source(keys[k])
        x=playback(x,2**((k-note)/12))
        x=filt(x,32,{'horn':4610,'cello':4921,'viola':5340,'piano':5980,'bass':2513,'harp':6431,'violin':6372,'spic':3722}[inst])
        start=np.nonzero(np.max(abs(x),1)>np.max(abs(x))*.05)[0][0]
        x=x[max(0,start-int(.007*R)):]
        return x/maxrms(x)
    def put(self,t,v,vol,pan=0,width=.8,src='s'):
        mono=v.mean(1)
        side=width*.5*(v[:,0]-v[:,1])
        out=np.column_stack([mono+side,mono-side])*np.array([np.sqrt(1.-pan),np.sqrt(1.+pan)],dtype='f')
        self.a.place(t,out.astype('f'),vol,0,src)
    def play(self,t,inst,note,d,vol,attack=None,release=None,pan=None,sw=.3):
        y=self.sample(inst,note)
        articulated=inst in ('piano','harp','spic')
        if not articulated and len(y)<R*d and len(y)>R*1.55:
            # Crossfade sustained bow strokes only where the phrase needs it.
            end=int(.71*len(y));start=int(.191*len(y))
            span=min(int(R*.28),end-start-1)
            w=np.linspace(0.,1.,span,dtype='f')[:,None]
            part=y[start+span:end-span]
            blend=y[end-span:end]*np.cos(.5*PI*w)+y[start:start+span]*np.sin(.5*PI*w)
            y=np.concatenate([y[:end-span],blend,part,blend,y[start+span:]])
        y=y[:round(R*d)]
        a=np.arange(len(y),dtype='f')/R
        if attack is None:attack=.002 if articulated else .467
        if release is None:release=.38 if articulated else min(.97,d*.34)
        envr=ramp(a,.0,attack)*ramp(a,a[-1],a[-1]-release)
        if not articulated:
            envr*=1.+sw*(np.sin(a*PI/d)**2-.35)
            envr*=.92+.08*np.sin(self.rand(1.57,2.81)*a+self.rand(0,6.28))
        if pan is None:pan={'piano':-.041,'harp':-.29,'violin':-.42,'cello':.25,'viola':.081,'bass':.144,'horn':-.211,'spic':.126}[inst]+self.rand(-.063,.063)
        self.put(t,y*envr[:,None],vol,pan,.74 if articulated else .79)
    def fx(self,t,name,d,g,pan=0,speed=1.,offset=0.,atk=.005,rel=.25,lp=None,hp=44,src='f',width=.93,reverse=False,levels=None):
        x=self.source(name)
        x=x[int(offset*R):int(R*(offset+d*speed+.005))]
        y=playback(x,1./speed)[:round(R*d)]
        if reverse:y=y[::-1]
        if len(y)<4096:return
        y=filt(y,hp,lp)
        scale=max(maxrms(y),.349*np.max(abs(y)))
        a=np.arange(len(y),dtype='f')/R
        e=ramp(a,.0,atk)*ramp(a,a[-1],a[-1]-rel)
        if levels is not None:e*=curve(a,levels)
        self.put(t,y*(e/scale)[:,None],g,pan,width,src)
    def motif(self,t,pitches,beat,level,inst='piano',delay=0.,dur=5.4,pan=-.169,accent=None):
        for j,n in enumerate(pitches):
            if n is None:continue
            hit=t+j*beat+self.rand(-.011,.014)
            if accent is None:g=1.
            else:g=accent[j%len(accent)]
            self.play(hit+delay,inst,n,dur,level*self.rand(.86,1.11)*g,pan=pan+self.rand(-.08,.08))
    def section(self,t,chord,d,volume,attack,horn=False,low=True):
        bass,cello,viola,violin=chord
        if low:
            self.play(t,'bass',bass,d,volume*.92,attack,1.14)
            self.a.note(t,bass,d,volume*.41,'sub',0,attack)
        self.play(t+.084,'cello',cello,d,volume*.89,attack,1.074)
        if viola is not None:self.play(t+.167,'viola',viola,d,volume*.62,attack,.964)
        if violin is not None:self.play(t+.241,'violin',violin,d,volume*.524,attack,.965)
        if horn:
            self.play(t+.153,'horn',cello+12 if cello<43 else cello,d,volume*.79,attack*1.142,1.3)
