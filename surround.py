"""Discrete 5.1 alternate mix from the individual score and effects events.
Run after sound.py. The stereo master, stems and narrator takes are never modified.
WAVEFORMATEXTENSIBLE order: FL FR FC LFE BL BR. BL/BR carry the surround pair.
"""
from sound import *
import soundfile as sf
import hashlib
from cinema import nice
class Surround(Room):
    def __init__(self,*args):
        super().__init__(*args)
        self.front=self.f
        self.back=np.zeros_like(self.f)
        self.isolated=np.zeros(self.n,'f')
        self.air=np.zeros(self.n,'f')
        self.seq=0
    def place(self,start,x,level=1,pan=0,src='s'):
        if src!='f':
            return super().place(start,x,level,pan,src)
        # Route before mixing so that simultaneous moving sounds stay independent.
        self.seq+=1
        begin=round(start*R)
        end=min(self.n,begin+len(x))
        j=max(begin,0)
        if end<=j:return
        raw=x[j-begin:end-begin]
        p=pan[j-begin:end-begin] if isinstance(pan,np.ndarray) else pan
        if raw.ndim==1:
            v=np.stack([raw*np.sqrt(.5-.5*p),raw*np.sqrt(.5+.5*p)],axis=1).astype('f')
        else:v=raw
        v=v*np.float32(level)
        dur=(end-j)/R
        s=start;seed=(self.seq*.61803398875)%1
        depth=.092;center=.06;cross=0.;sub=0.
        def sweep(begin=.03,end=.85):
            w=ramp(ticks(dur),dur*.08,dur*.81)[:,None]
            return begin+(end-begin)*w
        if s<17.3:
            depth=.45 if dur>5 else sweep(.11,.626)
            sub=.079
        elif s<38.2:
            depth=.57 if dur>5 else .24
            center=.17 if dur<3 else .022
            if dur>4 and dur<5:depth=sweep(.79,.16)
        elif s<48.:
            depth=sweep(.789,.09) if self.seq%2 else sweep(.07,.77)
            if dur>5:depth=.417
            sub=.082
        elif s<54.:
            # The eight lock motors step around the listener in sequence.
            depth=.03+.836*(.5-.5*math.cos((s-48.)*1.324)) if dur<1.5 else .22
            sub=.093
        elif s<62.:
            center=.198
            depth=sweep(.059,.449 if s<57.42 else .819)
            sub=.137
        elif s<81.91:
            # Fly-bys cross the listening plane, alternating the passing side.
            sub=.154
            if dur<2.8:
                depth=sweep(.782,.041) if seed<.39 else sweep(.053,.916)
                cross=seed*.5
            else:
                depth=.516 if dur>4.3 else sweep(.251,.652)
                cross=.15
        elif s<90.14:
            # Confine the first impact to the picture. Only a reflection reaches the rear.
            center=.48 if s>=87.577 else .251
            depth=.037;sub=.0
        elif s<94.481:
            depth=.59 if dur>2 else .016+.843*seed
        elif s<97.5:
            depth=sweep(.057,.669) if dur>=.38 else .106
            sub=.183;center=.16
        elif s<105.:
            depth=.37 if dur>1.6 else .276
            sub=.127
            if 101.34<s<103.:
                depth=sweep(.826,.224)
                cross=.41
        elif s<112.2:
            depth=.51 if dur>2 else .281
            sub=.06
        elif s<119.7:
            center=.283 if dur<1. or dur>6. else .139
            depth=.041 if dur<1. else sweep(.027,.497)
            if 112.46<s<112.51:depth=.582
        else:depth=sweep(.17,.581)
        fg=np.sqrt(1.-np.square(depth)-center*center)
        self.front[j:end]+=v*fg
        self.back[j:end]+=(v[:,::-1]*cross+v*(1.-cross))*depth
        self.isolated[j:end]+=center*(v[:,0]+v[:,1])*.681
        if sub:self.air[j:end]+=(v[:,0]+v[:,1])*.5*sub
    def finish(self,room=4.27,wet=.391,score=.932,fx=.886):
        import gc
        # Separate decorrelated room impulses for the four corners.
        rng=np.random.default_rng(1192)
        def roomtail(x,d,delay,lo,hi):
            t=ticks(d)
            a=filt(rng.standard_normal(len(t),dtype='f'),lo,hi)*np.exp(-t*(6./d))
            a*=ramp(t,delay,delay+.056)
            a/=np.linalg.norm(a)+1.e-9
            return signal.oaconvolve(x,a)[:self.n].astype('f')
        def echo(x,delay):
            k=round(R*delay)
            return np.pad(x[:-k],(k,0))
        t=ticks(self.sec)
        duck=np.ones_like(t)
        for a,b in self.ducks:duck-=.55*ramp(t,a-.72,a+.024)*ramp(t,b+.77,b-.16)
        y=env(t,.28,2.43)
        music=y*np.clip(duck,.35,1.)*score
        effect=y*np.sqrt(np.clip(duck,.35,1.))*fx
        # Low-frequency effects are written explicitly and never copied from music.
        room51=np.zeros((self.n,6),'f')
        for ch in (0,1):
            v=self.s[:,ch]+.083*echo(self.s[:,1-ch],.026+ch*.013)
            v+=wet*.771*roomtail(v,room,.019+ch*.004,175,6381)
            room51[:,ch]=v*music
            f=self.front[:,ch]
            f=f+.046*echo(self.front[:,1-ch],.046+ch*.012)+.126*roomtail(f,room*.634,.029,160,6182)
            room51[:,ch]+=f*effect
            # A little reflected dialogue at the front. No direct dialogue in the surrounds.
            room51[:,ch]+=.091*roomtail(self.vo[:,ch],.79,.033,221,4496)
            rear=roomtail(self.s[:,1-ch]+self.s[:,ch]*.36,room*1.177,.044,155,5322)
            room51[:,4+ch]=.287*rear*music
            field=echo(self.back[:,ch],.0097+ch*.0031)
            field+=.217*roomtail(self.front[:,1-ch],room*.887,.064,178,5194)
            field+=.136*roomtail(self.back[:,ch],room*.713,.039,104,4072)
            room51[:,4+ch]+=field*effect
        room51[:,2]=1.39*self.vo[:,0]+self.isolated*effect
        for i in (0,1,2,4,5):
            room51[:,i]=filt(room51[:,i],28 if i<3 else 45,None,2)
        room51[:,3]=filt(self.air*effect,25.,89.,6)
        assert np.isfinite(room51).all()
        tmp=self.path.parent/'工作区'/'P51.wav'
        tmp.parent.mkdir(parents=True,exist_ok=True)
        def meter(file):
            z=subprocess.run([FF,'-v','info','-hide_banner','-i',str(file),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True).stderr.decode('utf8','replace')
            h=z.rsplit('Summary:',1)[-1]
            return float(re.search(r'I:\s*([-\d.]+) LUFS',h).group(1)),float(re.search(r'Peak:\s*([-\d.]+) dBFS',h).group(1)),h
        sf.write(str(tmp),room51,R,subtype='FLOAT',format='WAVEX')
        loud,peak,_=meter(tmp)
        change=min(-18.-loud,-2.1-peak)
        room51*=10**(change/20.)
        print('Input LUFS / true peak',loud,peak,'trim',round(change,3),flush=True)
        dest=self.path/'环绕声 5.1.wav'
        sf.write(str(tmp),room51,R,subtype='PCM_24',format='WAVEX')
        loud,peak,report=meter(tmp)
        v=sf.info(tmp)
        assert v.channels==6 and v.frames==self.n and v.samplerate==48000 and v.subtype=='PCM_24'
        assert peak<=-1.99 and -23.<loud<-16.
        levels=np.sqrt(np.mean(room51.astype('d')**2,axis=0))
        assert np.min(levels)>.0005
        rb=np.corrcoef(room51[::5].T)
        assert np.max(np.abs(rb-np.eye(6)))<.992
        check=['Discrete 5.1 WAV, 48 kHz 24-bit. 6,240,000 samples per channel.','FL FR FC LFE BL BR','Loudness report'+report,'RMS dBFS '+str(np.round(20*np.log10(levels),2)),'Correlation\n'+str(np.round(rb,3))]
        print('\n'.join(check),flush=True)
        (tmp.parent/'5.1 · 技术检查.txt').write_text('\n'.join(check),encoding='utf8')
        tmp.replace(dest)
if __name__=='__main__':
    nice()
    f=load(1)
    from score import score
    score(Surround(1,f.CUTS[-1]))
