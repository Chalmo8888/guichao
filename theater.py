"""10-bit home cinema file with two lossless mixes, 25 seek points and a cover."""
import sys,re,hashlib,json,argparse,subprocess,time,os
from cinema import FF,load,credit,nice
nice()
f=load(1)
root=f.folder
work=root/'工作区'
folder=work/'家庭影院'
folder.mkdir(exist_ok=True,parents=True)
master=root/'归潮 · 10bit ProRes 422 HQ.mov'
out=root/'归潮 · 4K 10bit HEVC.mkv'
cover=root/'剧照/索引/竖版海报.jpg'
def chapters():
    path=folder/'chapters.ffmetadata'
    lines=[';FFMETADATA1']
    labels=['First Light','The Rings','Harbor','Links','The Rule','Silence','The Vault','The Gate','Release','Descent','Breakup','Fire Rain','Overhead','Freefall','Condensation','First Contact','Rain','Lightning','Rising Tide','Below','The Swell','Stillness','The Bell','The Harbor','The Returning Tide']
    assert len(labels)==len(f.CUTS)-1==25
    for j,(a,b,n,en) in enumerate(zip(f.CUTS,f.CUTS[1:],f.NOTES,labels)):
        lines+=['[CHAPTER]','TIMEBASE=1/24000',f'START={round(a*24000)}',f'END={round(b*24000)}',f'title=M{j:02d}  '+n.split(' / ')[0]+'  ·  '+en]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return path
def command(test=False,crf=12,preset='medium',threads=6,nvenc=False):
    src=work/'高精度分镜'/'test.mov' if test else master
    final=folder/'test.mkv' if test else out
    partial=folder/'theater.partial.mkv'
    meta=chapters()
    if not src.is_file():raise FileNotFoundError(src)
    if not cover.is_file():raise FileNotFoundError(cover)
    cpus=max(2,min(int(threads),16))
    x265=(f'pools={cpus}:frame-threads=2:wpp=1:log-level=warning:keyint=96:min-keyint=1:open-gop=0:'
          'colorprim=bt709:transfer=bt709:colormatrix=bt709:aq-mode=3:aq-strength=0.85:qcomp=0.71:'
          'psy-rd=1.86:psy-rdoq=1.12:deblock=-1,-1:strong-intra-smoothing=0')
    filt='zscale=matrixin=bt709:rangein=limited:matrix=bt709:range=limited:filter=spline36:dither=error_diffusion,format=yuv420p10le'
    cmd=[FF,'-y','-hide_banner','-loglevel','warning','-filter_threads','2','-threads','2',
            '-i',src,'-i',root/'原声/混音.wav','-i',root/'原声/环绕声 5.1.wav',
            '-i',root/'归潮.srt','-i',root/'归潮.en.srt','-f','ffmetadata','-i',meta,
            '-map','0:v:0','-map','1:a:0','-map','2:a:0','-map','3:s:0','-map','4:s:0','-map_metadata','-1','-map_chapters','5',
            '-c:v','libx265','-preset',preset,'-profile:v','main10','-x265-params',x265,'-crf',str(crf),'-vf',filt,
            '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-force_key_frames','chapters',
            '-c:a','flac','-sample_fmt:a','s32','-compression_level:a','6','-threads:a','1','-c:s','srt',
            '-disposition:v:0','default','-disposition:a:0','default','-disposition:a:1','0','-disposition:s:0','0','-disposition:s:1','0',
            '-metadata','title=归潮  |  THE RETURNING TIDE','-metadata','comment='+credit(),
            '-metadata:s:v:0','title=4K Scope  /  HEVC Main 10  /  Rec. 709  /  24 fps',
            '-metadata:s:a:0','language=zho','-metadata:s:a:0','title=普通话立体声  /  Mandarin 2.0',
            '-metadata:s:a:1','language=zho','-metadata:s:a:1','title=普通话环绕声  /  Mandarin 5.1',
            '-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文',
            '-metadata:s:s:1','language=eng','-metadata:s:s:1','title=English',
            '-attach',cover,'-metadata:s:t:0','mimetype=image/jpeg','-metadata:s:t:0','filename=cover.jpg',
            '-progress','pipe:1','-stats_period','4',partial]
    if nvenc:
        # A separate encoder can work without tying up the host CPU. Maintain closed chapter boundaries.
        a=cmd.index('-c:v')
        b=cmd.index('-color_primaries',a)
        cmd[a:b]=['-c:v','hevc_nvenc','-tune','hq','-preset','p7','-profile:v','main10','-pix_fmt','p010le','-forced-idr','1','-g','96','-rc','vbr','-cq',str(crf),'-b:v','0','-rc-lookahead','10','-multipass','fullres','-spatial-aq','1','-aq-strength','6','-temporal-aq','1','-bf','3','-b_ref_mode','middle','-bsf:v','hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-vf',filt+',scale=iw:ih:flags=bilinear,format=p010le,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709']
    cmd=add_titles(cmd,meta)
    flags=(subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW) if os.name=='nt' else 0
    start=time.time()
    with (folder/'编码记录.log').open('wb') as log:
        proc=subprocess.Popen([str(a) for a in cmd],stdout=subprocess.PIPE,stderr=log,creationflags=flags)
        with (folder/'进度.txt').open('w',encoding='utf8') as progress:
            for line in proc.stdout:
                row=line.decode('utf8','replace').strip()
                if row.startswith(('frame=','fps=','out_time=','progress=')):
                    if row.startswith('frame='):progress.write(time.strftime('%H:%M:%S')+'  ')
                    progress.write(row+'  ')
                    if row.startswith('progress='):progress.write('\n');progress.flush()
        rc=proc.wait()
    if rc:
        print((folder/'编码记录.log').read_text('utf8',errors='replace')[-1600:])
        raise RuntimeError(rc)
    inspect(partial,not test)
    partial.replace(final)
    print(final.name,final.stat().st_size,'bytes',round(time.time()-start,2),'s',flush=True)
def add_titles(cmd,meta):
    names=[row for row in meta.read_text('utf8').splitlines() if row.startswith('title=')]
    assert len(names)==25
    return cmd[:-1]+[option for j,name in enumerate(names) for option in (f'-metadata:c:{j}',name)]+[cmd[-1]]
def seekpoints(path,through=None):
    # Keep only independently flagged access units without re-encoding the video.
    cmd=[FF,'-v','error','-i',str(path)]
    if through is not None:cmd+=['-t',str(through)]
    stream=subprocess.check_output(cmd+['-map','0:v:0','-c:v','copy','-bsf:v','noise=drop=not(key)','-f','framecrc','-']).decode('ascii')
    assert '#tb 0: 1/1000' in stream
    key_times={int(line.split(',')[2]) for line in stream.splitlines() if line.startswith('0,')}
    required={round(t*1000) for t in f.CUTS[:-1] if through is None or t<through}
    assert required.issubset(key_times),sorted(required-key_times)
    cover_hash=subprocess.check_output([FF,'-v','error','-i',str(path),'-map','0:v:1','-c:v','copy','-f','hash','-hash','sha256','-']).decode('ascii').strip().split('=')[-1].lower()
    assert cover_hash==hashlib.sha256(cover.read_bytes()).hexdigest()
    msg=f'{len(required)} chapter starts coincide with keyframes. Cover matches original SHA256='+cover_hash
    print(msg,flush=True)
    return msg
def inspect(path,exact=True):
    args=[FF,'-hide_banner','-i',str(path)]
    hdr=subprocess.run(args,capture_output=True).stderr.decode('utf8','replace')
    line=lambda q:[s.strip() for s in hdr.splitlines() if q in s]
    print('\n'.join(line('Stream #')),flush=True)
    assert 'Oculus Audio Pack' in hdr
    assert 'hevc (Main 10)' in hdr and 'yuv420p10le' in hdr and 'bt709' in hdr
    assert len(line('Audio: flac'))==2 and '5.1' in line('Audio: flac')[1]
    assert len(line('Subtitle:'))==2 and all('default' not in s for s in line('Subtitle:'))
    assert 'cover.jpg' in hdr
    times=re.findall(r'Chapter #0:\d+: start ([\d.]+), end ([\d.]+)',hdr)
    assert len(times)==25,times[:2]
    assert all(f'M{j:02d}  '+name.split(' / ')[0] in hdr for j,name in enumerate(f.NOTES))
    for timepair,a,b in zip(times,f.CUTS,f.CUTS[1:]):
        assert abs(float(timepair[0])-a)<.0001 and abs(float(timepair[1])-b)<.0001
    def audio(src,index=0):
        return subprocess.check_output([FF,'-v','error','-threads','2','-i',str(src),'-map',f'0:a:{index}','-c:a','pcm_s24le','-f','hash','-hash','sha256','-']).decode('ascii').strip()
    if exact:
        matches=[]
        for i,a in enumerate(['混音.wav','环绕声 5.1.wav']):
            dig=audio(path,i)
            assert dig==audio(root/'原声'/a)
            matches.append(a+' '+dig)
        for i,s in enumerate(('归潮.srt','归潮.en.srt')):
            txt=subprocess.check_output([FF,'-v','error','-i',str(path),'-map',f'0:s:{i}','-c:s','srt','-f','srt','-']).decode('utf8').replace('\r','').strip()
            assert txt==(root/s).read_text('utf-8-sig').strip(),txt[:100]
        (folder/'音轨与章节.txt').write_text('\n'.join(matches+[hdr]),encoding='utf8')
    print('Verified both audio stream types, soft subtitle flags, 25 chapter timings and attached cover.',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--test',action='store_true')
    parser.add_argument('--nvenc',action='store_true')
    parser.add_argument('--verify',action='store_true')
    parser.add_argument('--preset',default='medium')
    parser.add_argument('--threads',type=int,default=6)
    parser.add_argument('--crf',type=int,default=12)
    args=parser.parse_args()
    if args.verify:inspect(out)
    else:command(args.test,args.crf,args.preset,args.threads,args.nvenc)
