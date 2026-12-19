"""Produce 10-bit ProRes 422 HQ editorial reels and H.264 releases in one pass.
Usage: python -B cinema.py [--shots n ...] [--force] [--test] [--mux]
"""
from studio import *
from sound import credit
import shutil,hashlib
LOCKED=[16,16,16,24,20,28,20,16,24,20,16,16,16,20,32,36,28,20,24,24,24,28,40,24,16]
def nice():
    # Keep interactive software responsive. No changes are made to other processes.
    if os.name=='nt':
        import ctypes
        k=ctypes.WinDLL('kernel32')
        k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
def encode_targets(target,proxy,w,h):
    color=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
    flt='vflip,format=gbrp16le,zscale=matrixin=gbr:rangein=full:primariesin=bt709:transferin=bt709:matrix=bt709:transfer=bt709:primaries=bt709:range=limited:dither=error_diffusion:filter=spline36'
    return [FF,'-hide_banner','-loglevel','error','-y','-filter_threads','2','-f','rawvideo','-pixel_format','rgba64le','-s:v',f'{w}x{h}','-framerate','24','-i','pipe:0',
       '-map','0:v','-an','-vf',flt+',format=yuv422p10le','-c:v','prores_ks','-profile:v','3','-threads','5','-pix_fmt','yuv422p10le',*color,'-bsf:v','prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-video_track_timescale','24000',str(target),
       '-map','0:v','-an','-vf',flt+',format=yuv420p','-c:v','libx264','-preset','medium','-crf','12','-threads','4','-g','48','-profile:v','high','-level','5.1',*color,'-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-movflags','faststart',str(proxy)]
def outputs(f):
    dst=f.folder/'工作区'/'高精度分镜'
    dst.mkdir(exist_ok=True,parents=True)
    low=f.folder/'镜头'
    low.mkdir(exist_ok=True)
    return dst,low
def render(f,opts):
    w=3840;h=1632
    d,low=outputs(f)
    begin=time.time()
    ids=opts.shots if opts.shots is not None else range(len(LOCKED))
    ren=Renderer(f,w,h,3)
    print('Quality 3 • native UHD scope • 16-bit/channel pipe',flush=True)
    for j in ids:
        a,b=f.CUTS[j:j+2];count=round((b-a)*24);samples=LOCKED[j]
        if opts.test:count=8;a=(a+b)*.5
        key=f'M{j:02d}'
        target=d/(key+'.mov')
        copy=low/(key+'.mp4')
        if opts.test:target=d/'test.mov';copy=d/'test.mp4'
        if target.exists() and copy.exists() and not opts.force and not opts.test:continue
        if shutil.disk_usage(d).free<16e9:raise OSError('Keep space for the assembled 10-bit master.')
        hiTmp=d/(key+'.progress.mov');loTmp=d/(key+'.progress.mp4')
        start=time.time()
        proc=subprocess.Popen(encode_targets(hiTmp,loTmp,w,h),stdin=subprocess.PIPE)
        try:
            for k in range(count):
                t=a+(k+.5)/24
                from pace import slot
                slot()
                data=ren.frame(t,samples,wide=True)
                proc.stdin.write(data)
                if k%48==0 or k==count-1:
                    fps=(k+1)/max(.001,time.time()-start)
                    print(time.strftime('%H:%M:%S'),key,f'{k+1}/{count}',samples,'taps',round(fps,2),'fps',flush=True)
                if k in (0,count//2,count-1):
                    arr=np.frombuffer(data,dtype='<u2').reshape(h,w,4)[::-1,:,:3]
                    im=Image.fromarray((arr>>8).astype('u1'))
                    if opts.test and k==0:im.save(d/'test_frame.png',compress_level=1)
                    im.thumbnail((1200,510),Image.Resampling.LANCZOS)
                    im.save(d/(target.stem+f'_{k:03d}.jpg'),quality=95,subsampling=0)
                if opts.interval>0:time.sleep(opts.interval)
        finally:
            if proc.stdin:proc.stdin.close()
            code=proc.wait()
        if code:raise RuntimeError(f'Encode failed with code {code}')
        hiTmp.replace(target);loTmp.replace(copy)
        print('Reel ready',target.name,round(target.stat().st_size/1e6,2),'MB',round(time.time()-start,2),'s',flush=True)
    print('Total',round(time.time()-begin,2),'s',flush=True)
def assemble(f):
    from sound import mux
    mux(1)
    path=f.folder;name=path.name[3:];dst,_=outputs(f)
    films=[dst/f'M{j:02d}.mov' for j in range(len(LOCKED))]
    if not all(x.is_file() for x in films):raise RuntimeError('Missing 10-bit source clips')
    index=dst/'reels.ffconcat'
    index.write_text('ffconcat version 1.0\n'+''.join(f"file '{clip.name}'\n" for clip in films),encoding='utf-8')
    out=path/(name+' · 10bit ProRes 422 HQ.mov')
    temp=dst/'master.partial.mov'
    names=['-metadata','title='+name+' | THE RETURNING TIDE','-metadata','comment='+credit()]
    cmd=[FF,'-hide_banner','-v','error','-y','-f','concat','-safe','0','-i',str(index),'-i',str(path/'原声/混音.wav'),
       '-i',str(path/(name+'.srt')),'-i',str(path/(name+'.en.srt')),'-i',str(path/'原声'/'环绕声 5.1.wav'),
       '-map','0:v:0','-map','1:a:0','-map','4:a:0','-map','2:s:0','-map','3:s:0',
       '-c:v','copy','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:a','pcm_s24le','-c:s','mov_text',
       '-metadata:s:a:0','language=zho','-metadata:s:a:1','language=zho','-metadata:s:a:0','handler_name=Mandarin Stereo','-metadata:s:a:1','handler_name=Mandarin 5.1 Surround',
       '-disposition:a:0','default','-disposition:a:1','0','-metadata:s:s:0','language=zho','-metadata:s:s:1','language=eng',
       '-metadata:s:s:0','handler_name=简体中文','-metadata:s:s:1','handler_name=English',
       '-disposition:s:0','0','-disposition:s:1','0','-video_track_timescale','24000',*names,str(temp)]
    subprocess.run(cmd,check=True)
    from subtitle_tracks import selectable
    selectable(temp)
    temp.replace(out)
    print('Master',out,out.stat().st_size)
if __name__=='__main__':
    nice()
    a=argparse.ArgumentParser()
    a.add_argument('--shots',type=int,nargs='+')
    a.add_argument('--test',action='store_true')
    a.add_argument('--force',action='store_true')
    a.add_argument('--mux',action='store_true')
    a.add_argument('--interval',type=float,default=0.)
    opts=a.parse_args()
    f=load(1)
    if opts.mux:assemble(f)
    else:render(f,opts)
