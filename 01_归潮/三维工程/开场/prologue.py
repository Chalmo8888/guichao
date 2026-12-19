"""Create the new prologue natively at the same gate as the final reels. No online model calls."""
from pathlib import Path
from math import sin,cos,pi
import os,sys,time,subprocess
project=Path(__file__).resolve().parent
filmroot=project.parents[1]
root=filmroot.parent
sys.path.insert(0,str(root))
import studio,numpy as np
from studio import V,Renderer,FF,load
from cinema import nice
from tide_mark import draw
from PIL import Image,ImageDraw,ImageFont
from pace import slot
nice()
out=filmroot/'工作区/开场'
out.mkdir(exist_ok=True,parents=True)
fps=24
W,H=3840,1632
T0=26.88
nport=120
count=288
s0=time.monotonic()
def ease(a,b,t):
    x=min(max((t-a)/(b-a),0.),1.)
    return x*x*(3.-2.*x)
def title(size,lines):
    return draw(size,em=size[1]*.141,anchor=(.291,.143)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def rig(w,h,variant=0):
    f=load(1)
    base=f.camera
    studio.caption=title
    def cam(t):
        c=base(t)
        s=min(1.,max(0.,(t-T0)/5.))
        u=.665*s+.335*ease(0.,1.,s)
        if f.pick==0:
            eye=(-1.368,.664,5.103)
            aim=(-1.777,2.04,0)
            lens=.88
        elif f.pick==1:
            eye=(-2.67+.335*u,.697+.126*u,5.333-.428*u)
            aim=(eye[0]-.088+.059*u,2.101-.105*u,0.)
            lens=.935+.012*u
        elif f.pick==2:
            eye=(-2.028+.224*u,.651+.138*u,5.248-.461*u)
            aim=(eye[0]-.22+.065*u,2.062-.062*u,0.)
            lens=.936+.021*u
        elif f.pick==3:
            eye=(-2.353+.284*u,.656+.123*u,5.552-.543*u)
            aim=(eye[0]-.081+.02*u,2.049-.017*u,0.)
            lens=1.006+.012*u
        elif f.pick==4:
            eye=(-2.551+.446*u,.607+.127*u,5.188-.552*u)
            aim=(eye[0]-.138-.021*u,eye[1]+eye[2]*(.289-.001*u),0.)
            lens=.858+.006*u
        elif f.pick==5:
            eye=(-2.362+.38*u,.654+.112*u,5.012-.543*u)
            aim=(eye[0]-.19+.045*u,eye[1]+eye[2]*(.27+.002*u),0.)
            lens=.851+.01*u
        elif f.pick==6:
            eye=(-2.097+.218*u,.678+.141*u,4.93-.379*u)
            aim=(eye[0]-.319+.048*u,eye[1]+eye[2]*(.285+.002*u),0.)
            lens=.836+.007*u
        c.eye=V(*eye);c.target=V(*aim);c.lens=lens;c.roll=0.
        c.focus=np.linalg.norm(c.eye-V(0.,1.47,0.))
        c.aperture=.049;c.expose=.921;c.bloom=.145
        c.grade=V(1.07,.973,.989)
        return c
    def envelope(t):
        s=t-T0
        fall=1.-ease(3.9375,4.99,s)
        return 1.-ease(3.685,4.68,s),fall,(1.,.936,.803)
    f.envelope=envelope
    f.pick=variant
    f.camera=cam
    ren=Renderer(f,w,h,3)
    return f,ren
def layouts():
    w,h=1280,544
    f,r=rig(w,h)
    for i in (4,5,6):
        f.pick=i
        for k in ([0] if i==0 else [0,91]):
            slot()
            im=r.image(T0+(k+.5)/fps,10)
            im.save(out/f'景别{i}_{k}.jpg',quality=96,subsampling=0)
            print(i,k,round(time.monotonic()-s0,2),flush=True)
            time.sleep(.34)
if __name__=='__main__' and '--layout' in sys.argv:layouts()


def render():
    from cinema import encode_targets
    f,r=rig(W,H,4)
    hi=out/'harbor.wip.mov';lo=out/'harbor.wip.mp4'
    cmd=encode_targets(hi,lo,W,H)
    flags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=flags) as proc:
        for k in range(nport):
            slot()
            frame=r.frame(T0+(k+.5)/fps,32,wide=True)
            proc.stdin.write(frame)
            if k in (0,36,72,91,106,119):
                arr=np.frombuffer(frame,dtype='<u2').reshape(H,W,4)[::-1,:,:3]
                pic=Image.fromarray((arr>>8).astype('u1'))
                pic.thumbnail((1600,680),Image.Resampling.LANCZOS)
                pic.save(out/f'开场{k:03}.jpg',quality=98,subsampling=0)
            if k%12==0 or k==nport-1:
                print(f'{k+1}/{nport}   {time.monotonic()-s0:.2f} s',flush=True)
            time.sleep(.166)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Video encoding failed')
    hi.replace(out/'harbor.mov');lo.replace(out/'harbor.mp4')
    print('4K harbour complete.',flush=True)
if __name__=='__main__' and '--render' in sys.argv:render()


# These lines are the editorial copy supplied for the opening.
MODEL_TITLE='GPT-6.3 Astra直出'
STATEMENT='未使用任何视频生成模型'
fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'

def type_layer(text,fontfile,px,space=0):
    # Place each glyph at four times the final size and use the actual ink extents.
    k=4
    f=ImageFont.truetype(str(fonts/fontfile),round(px*k))
    field=Image.new('L',(round((px+space)*(len(text)+2)*k),int(px*2.2*k)))
    d=ImageDraw.Draw(field)
    if not space:d.text((k*px,k*px),text,fill=255,font=f,anchor='lm')
    else:
        x=k*px
        for char in text:
            d.text((x,k*px),char,fill=255,font=f,anchor='lm')
            x+=f.getlength(char)+space*k
    b=field.getbbox()
    shape=(round((b[2]-b[0])/k),round((b[3]-b[1])/k))
    return field.crop(b).resize(shape,Image.Resampling.LANCZOS)

def card_design(variant=0):
    with Image.open(project/'OAI_OpenAI-Blossom_White.png') as asset:
        assert asset.mode=='RGBA' and asset.size==(716,716)
        side=[548,600,524][variant]
        shape=asset.getchannel('A').resize((side,side),Image.Resampling.LANCZOS)
    latin,cn,body=[('segoeui.ttf','msyh.ttc','msyh.ttc'),('seguisb.ttf','msyh.ttc','msyh.ttc'),('segoeui.ttf','STZHONGS.TTF','STZHONGS.TTF')][variant]
    first=type_layer(MODEL_TITLE[:-2],latin,[111,109,112][variant])
    suffix=type_layer(MODEL_TITLE[-2:],cn,[89,91,91][variant],5)
    statement=type_layer(STATEMENT,body,[91,94,99][variant],[10,11,14][variant])
    gap=round(.337*first.height);wid=first.width+suffix.width+gap
    mx=W//2;my=H//2;symbol_y=[704,680,700][variant]
    baseline=symbol_y+side//2+70
    parts=[(shape,mx-side//2,symbol_y-side//2),(first,mx-wid//2,baseline-first.height//2),
           (suffix,mx-wid//2+first.width+gap,baseline-suffix.height//2),(statement,mx-statement.width//2,my-statement.height//2)]
    return [(np.array(a,dtype='uint8'),x,y) for a,x,y in parts]

def fade(t):
    # Both plates rest on absolute black. The model credit trails the mark by four frames.
    logo=ease(5.21,5.93,t)*(1-ease(7.63,8.32,t))
    copy=ease(5.38,6.06,t)*(1-ease(7.63,8.32,t))
    text=ease(8.68,9.33,t)*(1-ease(11.11,11.78,t))
    return [logo,copy,copy,text]

def cards_frame(parts,k):
    gains=fade((k+.5)/fps)
    frame=np.zeros((H,W),dtype='u1')
    for (layer,x,y),gain in zip(parts,gains):
        if gain==0:continue
        h,w=layer.shape
        tile=frame[y:y+h,x:x+w]
        assert tile.shape==layer.shape
        np.maximum(tile,np.rint(layer.astype('f')*gain).astype('u1'),out=tile)
    return frame

def boards():
    for v in (0,1,2):
        design=card_design(v)
        for k in (159,240):
            frame=Image.fromarray(cards_frame(design,k))
            frame.thumbnail((1280,544),Image.Resampling.LANCZOS)
            frame.save(out/f'排版{v}_{k}.jpg',quality=100,subsampling=0)
if __name__=='__main__' and '--boards' in sys.argv:boards()


def cards():
    # Full resolution, neutral Rec.709 code values. Never premultiply against any of the scenery.
    layout=card_design(1)
    temp=out/'credits.wip.mp4'
    cmd=[FF,'-hide_banner','-v','error','-y','-f','rawvideo','-pixel_format','yuv420p',
        '-s:v',f'{W}x{H}','-framerate',str(fps),'-i','pipe:0','-an',
        '-c:v','libx264','-preset','medium','-crf','12','-threads','4','-g','48','-forced-idr','1','-force_key_frames','3.5',
        '-profile:v','high','-level','5.1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
        '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
        '-movflags','faststart',str(temp)]
    flags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    neutral=bytes([128])*(W*H//2)
    lut=np.rint(16.+219.*np.arange(256)/255.).astype('u1')
    import cv2
    cv2.setNumThreads(1)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=flags) as proc:
        for k in range(nport,count):
            y=cards_frame(layout,k)
            if k in (159,240):
                im=Image.fromarray(y);im.thumbnail((1600,680),Image.Resampling.LANCZOS)
                im.save(out/f'字卡{k}.jpg',quality=99)
            proc.stdin.write(cv2.LUT(y,lut).data)
            proc.stdin.write(neutral)
            if k%48==0:print('Frame',k,flush=True)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Credits')
    temp.replace(out/'credits.mp4')
    print('Black title plates',count-nport,'frames',flush=True)
if __name__=='__main__' and '--cards' in sys.argv:cards()


def score_master():
    # The opening borrows the D–A–E intervals and actual instrument samples of the film.
    # No speech or bell cue is introduced. The first bell strike belongs to the last act.
    from sound import Room,ticks,env,ramp,filt,R,signal
    import soundfile as sf
    sys.path.insert(0,str(filmroot/'三维工程'))
    from orchestra import Orchestra
    a=Room(1,12)
    o=Orchestra(a)
    a.rng=np.random.default_rng(13301)
    a.noise(.007,5.53,(94,407),.0162,attack=.6,release=1.58,stereo=True,mod=lambda t:.71+.23*np.sin(t*1.7+.3)+.14*np.sin(t*3.31))
    a.noise(.12,4.73,(521,3093),.0043,attack=1.91,release=1.66,stereo=True)
    a.noise(.51,4.16,(2510,8800),.0015,pan=-.31,attack=1.85,release=1.52)
    a.noise(.04,6.15,(29,69),.0139,attack=.95,release=2.22,stereo=True)
    o.fx(1.71,'anchor',1.87,.0064,-.21,.607,offset=.745,atk=.24,rel=.953,lp=2069)
    o.play(.728,'piano',62,5.94,.043,pan=-.235)
    o.play(.79,'harp',50,4.97,.020,pan=.201)
    o.section(.021,(26,38,57,None),5.6,.023,1.77)
    a.chord(.01,[38,45,52],7.41,.0162,'air',.071,1.53)
    a.note(.178,26,5.35,.032,'sub',.0,.89)
    # The distant answering notes begin a few frames after the two fades.
    o.play(5.493,'piano',69,5.69,.0264,pan=.147)
    o.play(5.532,'harp',57,3.95,.009,pan=-.231)
    o.play(8.894,'piano',76,3.08,.0236,pan=.06)
    o.play(8.917,'harp',64,2.77,.0077,pan=-.143)
    a.chord(4.72,[26,45,52],7.74,.012,'air',.063,1.87)
    a.sweep(4.83,2.08,83,36.7,.019,attack=.52,release=1.49,exp=.74)
    a.sweep(8.50,2.27,67,36.7,.013,attack=.51,release=1.71,exp=.77)
    for bus,wall,wet in [(a.s,4.69,.533),(a.f,2.08,.204)]:
        for lag,power in ((.032,.132),(.055,.098),(.092,.134),(.129,.083)):
            ns=int(lag*R)
            bus[ns:]+=power*bus[:-ns,::-1]
        ti=ticks(wall)
        for ch in range(2):
            ir=filt(a.rng.standard_normal(len(ti),dtype='f'),136,4870)*np.exp(-ti*5.37/wall)
            ir[:int(.032*R)]=0
            ir/=np.linalg.norm(ir)+1e-12
            bus[:,ch]+=wet*signal.oaconvolve(bus[:,ch],ir)[:len(bus)]
    initial=filt(a.s+a.f,26,None)
    t=ticks(12)
    initial*=((ramp(t,.0,.124)*ramp(t,11.99,10.41))[:,None])
    gain=.063/np.sqrt(np.mean(initial[48000:4*48000]**2))
    initial*=min(gain,.679/(np.max(abs(initial))+1e-9))
    print('Lead-in 1 s RMS dB',np.round(10*np.log10(np.mean(initial.reshape(-1,R,2)**2,axis=(1,2))+1e-12),2),flush=True)
    print('Lead-in peak dB',round(float(20*np.log10(np.max(abs(initial)))),3),flush=True)
    sf.write(out/'片头混音.wav',initial,R,subtype='PCM_24')
    pre,rate=sf.read(out/'片头混音.wav',dtype='int32')
    body,sr=sf.read(filmroot/'原声/混音.wav',dtype='int32')
    assert pre.shape==(12*R,2) and body.shape==(130*R,2) and sr==R==rate
    assert np.max(np.abs(pre[-1]))==0 and np.max(np.abs(body[0]))==0
    wav=out/'整片混音.wav'
    sf.write(wav,np.concatenate([pre,body]),R,subtype='PCM_24')
    with sf.SoundFile(wav) as s:
        assert len(s)==142*R
        s.seek(12*R)
        assert np.array_equal(s.read(dtype='int32'),body)
    print('Feature PCM matches at frame 288, sample 576000.',flush=True)
if __name__=='__main__' and '--audio' in sys.argv:score_master()


feature=filmroot/'归潮 · 4K 中文字幕.mp4'
complete=filmroot/'归潮 · 4K 片头完整版.mp4'
def media(cmd,**kw):
    return subprocess.run([FF,'-nostdin','-y','-hide_banner','-v','error',*map(str,cmd)],check=True,
        creationflags=(subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0),**kw)
def extract():
    from hashlib import file_digest
    with feature.open('rb') as src:
        fingerprint=file_digest(src,'sha256').hexdigest()
    assert fingerprint=='665738abec13c43aca33dd6f0f4fc85d33e4dd27c6ad2a7b0decabc89d28f609',fingerprint
    print('Verified original 4K captioned feature',fingerprint,flush=True)
    media(['-i',feature,'-map','0:v:0','-an','-sn','-c:v','copy','-map_metadata','-1','-video_track_timescale','12288',out/'film.wip.mp4'])
    (out/'film.wip.mp4').replace(out/'film.mp4')
    print('Picture track extracted with stream copy',flush=True)
def assemble():
    from sound import credit
    concat=out/'reel.ffconcat'
    pieces=[('harbor.mp4',5.),('credits.mp4',7.),('film.mp4',130.)]
    for a,b in pieces:assert (out/a).stat().st_size>1024
    concat.write_text('ffconcat version 1.0\n'+''.join(f"file '{name}'\nduration {length:.6f}\n" for name,length in pieces),encoding='utf8')
    temp=out/'full.wip.mp4'
    cmd=['-f','concat','-safe','1','-i',concat,'-i',out/'整片混音.wav',
        '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
        '-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-video_track_timescale','24000',
        '-c:a','aac','-b:a','320k','-threads:a','2','-ar','48000',
        '-metadata:s:a:0','language=zho','-metadata','title=归潮 | THE RETURNING TIDE · 片头完整版',
        '-metadata','comment='+credit(),'-movflags','+faststart',temp]
    media(cmd)
    temp.replace(complete)
    print('Assembled',complete,complete.stat().st_size,flush=True)
if __name__=='__main__':
    if '--prepare' in sys.argv:extract()
    if '--assemble' in sys.argv:assemble()
