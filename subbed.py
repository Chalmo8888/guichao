"""Picture subtitles composited at source resolution. Only the six speaking shots are re-encoded."""
from pathlib import Path
import numpy as np,subprocess,sys,os,time
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from cinema import FF,load,credit,nice
from lines import ZH,srt
nice()
f=load(1);p=f.folder
tmp=p/'工作区/字幕'
tmp.mkdir(exist_ok=True)
sw,sh=1488,232
w,h=3840,1632
xoff,yoff=(w-sw)//2,1344
source=p/'工作区/高精度分镜'
dest=p/'归潮 · 4K 中文字幕.mp4'
font_path=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/STZHONGS.TTF'
def plaque(text):
    k=4;size=94 if text=='听' else 85
    mult=(sw*k,sh*k)
    font=ImageFont.truetype(str(font_path),k*size)
    m=Image.new('L',mult)
    g=ImageDraw.Draw(m)
    step=2.5*k
    advance=[g.textlength(char,font=font) for char in text]
    cur=(sw*k-sum(advance)-step*(len(text)-1))/2
    for char,adv in zip(text,advance):
        g.text((cur+adv*.5,sh*k*.48),char,font=font,fill=255,anchor='mm',stroke_width=round(1.25*k),stroke_fill=255)
        cur+=adv+step
    tile=m.resize((sw,sh),Image.Resampling.LANCZOS)
    a=tile.getbbox();assert a[0]>32 and a[2]<sw-32
    q=(round((a[0]+a[2]-sw)*.5),round((a[1]+a[3]-sh)*.5))
    tile=tile.crop((q[0],q[1],sw+q[0],sh+q[1]))
    import cv2
    cv2.setNumThreads(1)
    A=np.array(tile,'f')*(1/255.)
    def feather(x,r):
        return cv2.GaussianBlur(x,(0,0),r)
    under=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    shad=.72*feather(under,1.9)
    pen=.86*feather(np.roll(under,4,axis=0),6.2)
    wash=.72*feather(np.roll(under,5,axis=0),16.5)
    dark=1.-(1.-shad)*(1.-pen)*(1.-wash)
    alpha=A+(1.-A)*dark
    k=np.linspace(.12,.96,sh,dtype='f')[:,None,None]
    ink=np.array([255,255,250])*(1.-k)+np.array([255,236,204])*k
    if text=='听':ink-=np.array([0,6,14])
    rgb=(A[:,:,None]*ink+((1.-A)*dark)[:,:,None]*np.array([5,11,16]))/np.maximum(alpha[:,:,None],.00001)
    pixels=np.concatenate((rgb,alpha[:,:,None]*255),axis=2)
    return np.rint(np.clip(pixels,0,255)).astype('u1')
events=[(round(a*24),round(b*24),s) for a,b,s in ZH]
shots=[i for i,(start,end) in enumerate(zip(f.CUTS,f.CUTS[1:])) if any(a<round(end*24) and b>round(start*24) for a,b,s in events)]
assert shots==[2,3,4,6,7,21]
def preview():
    import cv2
    cv2.setNumThreads(2)
    frames=[]
    for n,(a,b,text) in enumerate(events):
        k=(a+b)//2
        j=next(i for i in shots if round(f.CUTS[i]*24)<=k<round(f.CUTS[i+1]*24))
        cap=cv2.VideoCapture(str(p/'镜头'/f'M{j:02}.mp4'),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
        cap.set(cv2.CAP_PROP_POS_FRAMES,k-round(f.CUTS[j]*24));ok,pic=cap.read();cap.release();assert ok
        plate=plaque(text)
        roi=pic[yoff:yoff+sh,xoff:xoff+sw]
        alpha=plate[:,:,3:4]/255.
        roi[:]=np.round(roi*(1.-alpha)+plate[:,:,2::-1]*alpha)
        frames.append(cv2.resize(pic,(720,306),interpolation=cv2.INTER_AREA))
        if n in (2,4,7):
            cv2.imencode('.png',cv2.resize(pic,(1440,612),interpolation=cv2.INTER_AREA))[1].tofile(str(tmp/f'测试{n}.png'))
    cv2.imencode('.png',np.vstack([np.hstack(frames[i:i+2]) for i in range(0,8,2)]))[1].tofile(str(tmp/'字幕预览.png'))
def render(j):
    path=tmp/f'M{j:02}.mp4'
    partial=tmp/(path.stem+'.working.mp4')
    start,end=[round(t*24) for t in f.CUTS[j:j+2]]
    maps={}
    blank=bytes(sw*sh*4)
    for a,b,title in events:
        if a>=end or b<=start:continue
        ar=plaque(title)
        full=ar.tobytes()
        for k in range(max(start,a),min(end,b)):
            fade=1.
            if not any(k2==a for k1,k2,s in events):fade=min(fade,(k-a+.5)/3.)
            if not any(k1==b for k1,k2,s in events):fade=min(fade,(b-k-.5)/3.)
            if fade<1.:
                v=ar.copy();v[:,:,3]=np.rint(v[:,:,3]*(fade*fade*(3.-2.*fade)))
                maps[k]=v.tobytes()
            else:maps[k]=full
    filters='[0:v]zscale=matrixin=bt709:rangein=limited:matrix=bt709:range=limited:filter=spline36:dither=error_diffusion,format=yuv420p[footage];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[ink];[footage][ink]overlay='+str(xoff)+':'+str(yoff)+':shortest=1:format=yuv420[out]'
    cmd=[FF,'-v','error','-y','-filter_complex_threads','2','-threads','2','-i',str(source/path.with_suffix('.mov').name),'-f','rawvideo','-pixel_format','rgba','-s:v',f'{sw}x{sh}','-framerate','24','-i','pipe:0','-filter_complex',filters,'-map','[out]','-an','-c:v','libx264','-crf','12','-threads','4','-preset','medium','-g','48','-profile:v','high','-level:v','5.1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-movflags','faststart',str(partial)]
    t0=time.time()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for k in range(start,end):proc.stdin.write(maps.get(k,blank))
        proc.stdin.close()
        if proc.wait():raise RuntimeError(path)
    partial.replace(path)
    print(path.name,end-start,'frames',round(time.time()-t0,1),'sec',flush=True)
def pack():
    clips=[(tmp if j in shots else p/'镜头')/f'M{j:02}.mp4' for j in range(25)]
    assert all(k.exists() for k in clips)
    assert (p/'归潮.srt').read_text('utf-8-sig')==srt(ZH)
    concat=tmp/'cn.ffconcat'
    concat.write_text('ffconcat version 1.0\n'+''.join("file '"+Path(os.path.relpath(k,tmp)).as_posix()+"'\n" for k in clips),encoding='utf8')
    partial=tmp/'cn.partial.mp4'
    subprocess.run([FF,'-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-i',str(p/'归潮 · 4K.mp4'),'-map','0:v:0','-map','1:a:0','-c','copy','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-metadata','title=归潮 | THE RETURNING TIDE · 中文字幕','-metadata','comment='+credit(),'-metadata:s:a:0','language=zho','-movflags','faststart',str(partial)],check=True)
    partial.replace(dest)
    print('Ready',dest.name,dest.stat().st_size,flush=True)
if __name__=='__main__':
    if '--preview' in sys.argv:preview()
    elif '--pack' in sys.argv:pack()
    else:
        for i in shots:
            if '--reuse' in sys.argv and (tmp/f'M{i:02}.mp4').is_file():continue
            render(i)
        if '--reels' not in sys.argv:pack()
