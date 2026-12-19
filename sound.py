"""Stereo scoring room. All foley, impulses, harmonic voices and mix automation are synthesized here."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
import os,subprocess,sys,json,time,re,math
from pathlib import Path
from studio import FF,load,folder
R=48000
PI=np.pi
def curve(times,pts):
    a,b=zip(*pts);return np.interp(times,a,b).astype('f')
def ticks(d):return np.arange(round(d*R),dtype='f')/R
def ramp(t,a,b):
    q=np.clip((t-a)/(b-a),0.,1.);return q*q*(3.-2.*q)
def env(t,a=.015,b=.15):
    return np.minimum(1.,t/max(.0005,a))*np.minimum(1.,(t[-1]-t)/max(.001,b))
def hz(n):return 440*2.**((n-69)/12)
def run(cmd,data=None):
    return subprocess.check_output([FF,'-nostdin','-hide_banner','-loglevel','error','-y']+list(map(str,cmd)),input=data)
def norm(x):return x/(np.sqrt(np.mean(x*x))+.0000001)
def filt(x,l,h,order=2):
    if l and h:sos=signal.butter(order,[l,h],fs=R,btype='bandpass',output='sos')
    elif l:sos=signal.butter(order,l,fs=R,btype='highpass',output='sos')
    else:sos=signal.butter(order,h,fs=R,output='sos')
    return signal.sosfilt(sos,x,axis=0).astype('f')
def read(path):
    return np.frombuffer(run(['-i',path,'-ar',R,'-ac',1,'-f','f32le','-']),'f').copy()
def stamp(x):
    n=int(round(1000*x));return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'
class Room:
    def __init__(self,i,sec):
        self.id=i;self.sec=sec;self.path=folder(i)/'原声';self.n=round(sec*R)
        self.s=np.zeros((self.n,2),'f');self.f=self.s.copy();self.vo=self.s.copy()
        self.rng=np.random.default_rng(713*i);self.captions=[];self.ducks=[]
    def place(self,start,x,level=1,pan=0,src='s'):
        start=round(start*R);dest=getattr(self,src)
        offset=max(-start,0);end=min(self.n,start+len(x));start=max(0,start)
        if end<=start:return
        v=x[offset:offset+end-start];p=pan[offset:offset+end-start] if isinstance(pan,np.ndarray) else pan
        if v.ndim==1:
            dest[start:end,0]+=level*v*np.sqrt((1.-p)*.5)
            dest[start:end,1]+=level*v*np.sqrt((1.+p)*.5)
        else:dest[start:end]+=v*level
    def voice(self,take,segments):
        a=filt(read(self.path/f'EL_take{take}.mp3'),72,None)
        for t,u,v,caption in segments:
            x=a[round(R*u):round(R*v)].copy()
            x*=env(ticks(len(x)/R),.018,.042)
            x=norm(x)*.179
            x=.71*np.tanh(x/.71)
            self.place(t,x,1,0,'vo')
            self.ducks.append((t,t+len(x)/R))
            self.captions.append((t,t+len(x)/R,caption))
    def noise(self,t,d,band,level=.05,pan=0,attack=.01,release=.4,mod=None,src='f',stereo=False,order=2):
        for ch in range(2 if stereo else 1):
            a=ticks(d);x=norm(filt(self.rng.standard_normal(len(a),dtype='f'),*band,order=order))
            e=env(a,attack,release)
            if mod is not None:e*=mod(a) if callable(mod) else curve(a,mod)
            self.place(t,x*e,level,(-.9+ch*1.8) if stereo else pan,src)
    def note(self,t,n,d=4,g=.05,kind='felt',pan=0,attack=None,src='s'):
        f=hz(n);a=ticks(d);rand=self.rng.uniform
        if kind in ['felt','pluck','hammer','glass','chime','tube','brass','glock']:
            profile={
            'felt':([1,2.001,3.006,4.018,5.04,6.08],[1,.47,.213,.174,.083,.03],.006,1.46),
            'pluck':([1,2.003,3.008,4.013,5.027,6.05,7.109],[1,.76,.41,.25,.21,.084,.039],.003,3.2),
            'hammer':([1,2.01,2.76,4.11,5.27,8.04,9.86],[1,.51,.79,.37,.46,.24,.126],.001,4.1),
            'glass':([1,2.68,4.72,6.38,8.67],[1,.41,.21,.097,.026],.015,1.43),
            'chime':([.501,1,1.203,1.504,2.011,2.67,3.031,4.15,5.795],[.44,1,.44,.49,.83,.66,.4,.31,.21],.002,1.21),
            'tube':([1,2.748,5.417,8.96],[1,.78,.52,.18],.002,3.11),
            'brass':([1,1.01,1.51,2.02,2.344,3.509,4.138,6.17],[.85,.69,.41,.62,.51,.38,.47,.21],.001,2.5),
            'glock':([1,2.005,3.08,4.11,5.296],[1,.28,.234,.096,.077],.012,1.8)}[kind]
            ratios,gains,at,dc=profile
            v=np.zeros_like(a)
            for j,(r,y) in enumerate(zip(ratios,gains)):
                if r*f>17900:continue
                phase=(2*PI*f*r)*a
                v+=np.sin(phase)*y*np.exp(-a*(dc+j*.58)/max(d/3,.28))
                if j<3:v+=.34*y*np.sin(phase*(1.+.0031))*np.exp(-a*(dc+j*1.19))
            v*=env(a,at if attack is None else attack,min(.41,d*.26))
            if kind in ('felt','hammer','pluck','chime'):
                self.noise(t,.043,(370,4100),g*.086,pan,.002,.041,src=src)
        else:
            v=np.zeros_like(a)
            if kind=='sub':
                v=np.sin(2*PI*f*a)+.28*np.sin(4*PI*f*a);at=.24
            else:
                ratios={'bow':[1,.54,.32,.19,.12,.09,.075,.049], 'air':[1,.16,.09,.074],'reed':[1,.19,.39,.09,.11], 'horn':[1,.71,.43,.25,.20,.1],'choir':[1,.43,.12,.26,.061], 'celeste':[1,.21,.08]}
                at=min(1.5,d*.31)
                for j,y in enumerate(ratios[kind]):
                    rate=rand(3.,5.7)
                    phase=2*PI*(a*f*(j+1)+.029*(j+1)*np.sin(a*2*PI*rate))
                    v+=y*(np.sin(phase+rand(0,6))+.68*np.sin(phase*1.0033+rand(0,6))+.51*np.sin(phase*.997+rand(0,6)))
                v*=.54+.089*np.sin(a*2*PI*rand(.12,.43))
            v*=env(a,at if attack is None else attack,min(2.4,d*.39))
        self.place(t,v,g,pan,src)
    def chord(self,t,chord,d,g=.04,kind='air',roll=0,attack=None):
        for j,n in enumerate(chord):
            self.note(t+j*roll,n,d,g*(1. if j==0 else .71),kind,float(self.rng.uniform(-.66,.66)),attack)
    def melody(self,t,notes,beat,g=.052,kind='felt',decay=4,pan=0):
        for j,n in enumerate(notes):
            if n is None:continue
            if not isinstance(n,(tuple,list)):n=[n]
            for k,num in enumerate(n):
                self.note(t+j*beat+.034*k,num,decay,g*self.rng.uniform(.75,1.07),kind,pan+self.rng.uniform(-.19,.19))
    def sweep(self,t,d,f1,f2,g=.18,pan=0,attack=.01,release=.2,exp=1,src='f'):
        a=ticks(d)
        b=f1*(f2/f1)**((a/d)**exp)
        phase=np.cumsum(2*PI/R*b,dtype='d')
        self.place(t,(np.sin(phase)*env(a,attack,release)).astype('f'),g,pan,src)
    def impact(self,t,power=1.,f=42,pan=0):
        self.sweep(t,1.52,135,f,.28*power,pan,.015,1.44,.16)
        self.noise(t,1.84,(29,121),.094*power,0,.021,1.81,stereo=True)
        self.noise(t,.27,(126,1760),.071*power,pan,.004,.264)
    def swell(self,t,d,power=1.,band=(160,5300),pan=0):
        self.noise(t,d,band,.067*power,pan,d*.92,d*.081)
        self.sweep(t,d,49,98,.11*power,pan,d*.9,.1*d)

    def finish(self,room=2.8,wet=.32,score=.85,fx=.93):
        def spatial(x,length,gain):
            irt=ticks(length)
            for ch in range(2):
                ir=filt(self.rng.standard_normal(len(irt),dtype='f'),180,5700)*np.exp(-irt*6.3/length)
                ir[:1200]=0;ir/=np.linalg.norm(ir)+1e-10
                x[:,ch]+=gain*signal.oaconvolve(x[:,ch],ir)[:self.n]
        # Discrete early reflections, then a diffuse tail. The dry voice stays in front.
        for n in [self.s,self.f]:
            taps=[(.023,.089),(.049,.079),(.077,.069),(.106,.043)] if n is self.s else [(.033,.047),(.071,.04),(.142,.029)]
            for lag,level in taps:
                k=round(lag*R)
                n[k:]+=level*n[:-k,::-1]
        spatial(self.s,room,wet);spatial(self.f,room*.64,.181);spatial(self.vo,.72,.071)
        x=ticks(self.sec);duck=np.ones_like(x)
        for u,v in self.ducks:duck-=.55*ramp(x,u-.72,u+.024)*ramp(x,v+.77,v-.16)
        y=env(x,.28,2.43)[:,None];duck=np.clip(duck,.35,1.)[:,None]
        self.s*=score*y*duck;self.f*=fx*y*np.sqrt(duck)
        mix=self.s+self.f+self.vo
        mix=filt(mix,27,None)
        for name,a in [('配乐',self.s),('音效',self.f),('旁白',self.vo),('混音',mix)]:
            print(name,'peak',round(float(np.max(abs(a))),3),'rms',round(float(np.sqrt(np.mean(a*a))),4),flush=True)
            if name!='混音':
                import soundfile as sf
                sf.write(self.path/(name+'.wav'),a,R,subtype='PCM_24')
        wavfile.write(self.path/'预混.wav',R,mix)
        params='loudnorm=I=-16:TP=-1.6:LRA=14'
        cmd=[FF,'-v','info','-hide_banner','-i',str(self.path/'预混.wav'),'-af',params+':print_format=json','-f','null','-']
        info=subprocess.run(cmd,capture_output=True,check=True).stderr.decode('utf8',errors='replace')
        j=json.loads(info[info.rfind('{'):info.rfind('}')+1])
        print('R128 input',j['input_i'],'LUFS, peak',j['input_tp'],flush=True)
        config=params+':measured_I='+j['input_i']+':measured_TP='+j['input_tp']+':measured_LRA='+j['input_lra']+':measured_thresh='+j['input_thresh']+':offset='+j['target_offset']+':linear=true'
        run(['-i',self.path/'预混.wav','-af',config,'-ar',R,'-c:a','pcm_s24le',self.path/'混音.wav'])
        (self.path/'预混.wav').unlink()
        from lines import sheet
        (self.path.parent/(self.path.parent.name[3:]+'.srt')).write_text(sheet(self.captions),'utf-8-sig')
def credit():
    return '"Oculus Audio Pack 01" by Oculus VR, LLC (https://developers.meta.com/vr/downloads/package/oculus-audio-pack-1/), licensed under CC BY 4.0. Files renamed to the UCS naming convention; OGG previews transcoded from the original WAVs. Selected effects edited, repitched, filtered and mixed into this film. https://creativecommons.org/licenses/by/4.0/'
def mux(i):
    f=load(i);base=f.folder;name=base.name[3:]
    clips=[base/'镜头'/f'M{j:02d}.mp4' for j in range(len(f.CUTS)-1)]
    assert all(p.exists() for p in clips),[p for p in clips if not p.exists()]
    files=base/'工作区'/'edit.ffconcat'
    files.write_text('ffconcat version 1.0\n'+''.join("file '../镜头/"+p.name+"'\n" for p in clips),encoding='utf-8')
    output=base/(name+' · 4K.mp4')
    temp=base/'工作区'/'4K.partial.mp4'
    run(['-f','concat','-safe',0,'-i',files,'-i',base/'原声'/'混音.wav','-i',base/(name+'.srt'),'-i',base/(name+'.en.srt'),'-map','0:v:0','-map','1:a:0','-map','2:s:0','-map','3:s:0','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-c:s','mov_text','-metadata:s:a:0','language=zho','-metadata:s:s:0','language=zho','-metadata:s:s:1','language=eng','-metadata:s:s:0','handler_name=简体中文','-metadata:s:s:1','handler_name=English','-disposition:s:0','0','-disposition:s:1','0','-metadata','title='+name+' | THE RETURNING TIDE','-metadata','comment='+credit(),'-movflags','faststart',temp])
    from subtitle_tracks import selectable
    selectable(temp)
    temp.replace(output)
    print(output,output.stat().st_size,flush=True)
if __name__=='__main__':
    i=int(sys.argv[1]);f=load(i)
    if 'mux' in sys.argv:mux(i)
    else:
        from score import score
        score(Room(i,f.CUTS[-1]))
