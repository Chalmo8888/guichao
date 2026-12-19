"""Decode the final delivery, inspect every frame and extract the soft subtitles."""
from studio import *
import cv2,hashlib
from cinema import nice
nice()
cv2.setNumThreads(3)
i=int(sys.argv[1]);f=load(i);tag=sys.argv[2] if len(sys.argv)>2 else '4K'
p=next(f.folder.glob('*ProRes*.mov' if tag=='ProRes' else '*HEVC.mkv' if tag=='HEVC' else '*4K 中文字幕.mp4' if tag=='CN' else '*'+tag+'.mp4'));out=f.folder/'工作区'
if tag=='CN':
    from subbed import events,plaque,xoff,yoff,sh,sw
    cue_frames={(a+b)//2:title for a,b,title in events}
    cue_scores=[];cue_tiles=[]
cap=cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,4])
n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));rate=cap.get(cv2.CAP_PROP_FPS)
assert n==round(f.CUTS[-1]*24) and rate==24,(n,rate)
W,H=int(cap.get(3)),int(cap.get(4))
assert (W,H)==((3840,1632) if tag!='HD' else (1920,816))
print('Frames',n,'FPS',rate,'size',W,H,'seconds',n/rate,flush=True)
k=0;rows=[];down=[];last=None
show=[5.54,14.97,21.011,24.149,26.88,36.93,44.319,51.34,55.389,59.61,66.863,71.682,74.54,78.462,84.38,88.196,93.32,94.56,100.91,104.24,107.924,110.739,114.572,119.62,121.51]
indices=set(round(x*rate) for x in show)
cuts=set(round(x*rate) for x in f.CUTS)
jump=[];edges=[];prev=None
while True:
    ok,frame=cap.read()
    if not ok:break
    msec=cap.get(cv2.CAP_PROP_POS_MSEC)
    thumb=cv2.resize(frame,(192,82),interpolation=cv2.INTER_AREA)
    diff=cv2.absdiff(thumb,last).mean() if last is not None else 0.
    down.append([k,k/rate,msec*.001,float(thumb.mean()),float(thumb.std()),float(diff)])
    if tag=='CN' and k in cue_frames:
        mask=plaque(cue_frames[k])
        roi=frame[yoff:yoff+sh,xoff:xoff+sw].astype('f')
        ink=(mask[:,:,0]>251)&(mask[:,:,3]>244)
        assert ink.sum()>420
        value=roi[ink][:,2].mean()
        assert value>218,(k,value)
        cue_scores.append(round(float(value),2))
        cue_tiles.append(cv2.resize(frame,(720,306),interpolation=cv2.INTER_AREA))
    if k in indices:rows.append(cv2.resize(frame,(480,204),interpolation=cv2.INTER_AREA))
    if k in cuts and k>0:
        edges.append(np.hstack([prev,cv2.resize(frame,(320,136),interpolation=cv2.INTER_AREA)]))
    if k+1 in cuts:prev=cv2.resize(frame,(320,136),interpolation=cv2.INTER_AREA)
    last=thumb
    if k%480==0:print('frame',k,round(msec*.001,4),flush=True)
    k+=1
cap.release()
assert k==n,(k,n)
cols=5
board=np.vstack([np.hstack(rows[j:j+cols]) for j in range(0,len(rows),cols)])
cv2.imencode('.jpg',board,[cv2.IMWRITE_JPEG_QUALITY,95])[1].tofile(str(f.folder/'样片'/(tag+' · 成片总览.jpg')))
for j in range(3):
    v=edges[j*8:(j+1)*8]
    cv2.imencode('.jpg',np.vstack(v),[cv2.IMWRITE_JPEG_QUALITY,91])[1].tofile(str(out/(tag+f'接点{j+1}.jpg')))
ar=np.array(down)
body=ar[(ar[:,1]>1.9)&(ar[:,1]<124.9)]
black=body[(body[:,3]<3)|(body[:,4]<1),1]
frozen=body[body[:,5]<.021,1]
steps=body[[int(i) not in cuts for i in body[:,0]]]
dt=abs(ar[:,1]-ar[:,2]).max()
q=steps[np.argsort(steps[:,5])[::-1][:12]]
q1='\n'.join([f'{k} frames decoded at {W} x {H}, 24 fps, {n/rate:.3f} s',f'PTS max error {dt:.9f} s',f'dark at {black[:14]}',f'still at {frozen[:14]}',f'median frame difference {np.median(ar[:,5]):.3f}','largest intra-shot changes at '+str(np.round(q[:,1],3))])
print(q1)
np.savetxt(out/(tag+' · 验片.csv'),ar,fmt='%.6f',delimiter=',',header='frame,time_s,pts_s,light,std,motion')
probe=subprocess.run([FF,'-hide_banner','-i',str(p),'-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],capture_output=True)
assert probe.returncode==0
log=probe.stderr.decode('utf8','replace')
brief='\n'.join(line.strip() for line in log.splitlines() if 'Stream #' in line or 'Duration:' in line or 'I: ' in line and 'LUFS' in line and 't:' not in line or 'Peak:' in line and 't:' not in line)
print(brief[-880:])
assert 'bt709' in brief and '48000 Hz' in brief and 'stereo' in brief
if tag=='HEVC':
    assert 'hevc (Main 10)' in brief and 'yuv420p10le' in brief and 'Audio: flac' in brief
    assert '5.1' in brief and 'attached pic' in brief
    from theater import inspect,folder,seekpoints
    inspect(p)
    q1+='\n'+(folder/'音轨与章节.txt').read_text('utf8').split('Input #')[0].strip()
    q1+='\n25 named chapters, cover and dual 24-bit FLAC mixes verified\n'+seekpoints(p)
if tag=='ProRes':
    assert 'prores' in brief and 'yuv422p10le' in brief and 'pcm_s24le' in brief and 'apch' in brief
    def pcm_hash(source,index=0):
        return subprocess.check_output([FF,'-v','error','-i',str(source),'-map',f'0:a:{index}','-c:a','pcm_s24le','-f','hash','-hash','sha256','-']).decode('ascii').strip()
    h0=pcm_hash(p)
    assert h0==pcm_hash(f.folder/'原声'/'混音.wav')
    q1+='\nMaster mix sample-for-sample match '+h0
    print('Lossless mix verified',h0)
    assert '5.1' in brief
    h1=pcm_hash(p,1)
    assert h1==pcm_hash(f.folder/'原声'/'环绕声 5.1.wav')
    q1+='\n5.1 sample-for-sample match '+h1
    print('Discrete 5.1 verified',h1)
elif tag!='HEVC':
    assert 'h264' in brief and 'yuv420p' in brief and 'aac' in brief
assert 'Oculus Audio Pack' in log
if tag=='CN':
    assert len(cue_scores)==len(cue_frames)==8 and 'Subtitle:' not in brief
    board=np.vstack([np.hstack(cue_tiles[k:k+2]) for k in range(0,8,2)])
    cv2.imencode('.jpg',board,[cv2.IMWRITE_JPEG_QUALITY,97])[1].tofile(str(out/'字幕/字幕实帧.jpg'))
    q1+='\nEight caption masks match the eight spoken phrases. Mean red channel of lettering '+str(cue_scores)
else:
    lines=[s for s in brief.splitlines() if 'Subtitle:' in s]
    assert len(lines)==2 and '(zho)' in lines[0] and '(eng)' in lines[1] and not any('default' in s for s in lines)
    q1+='\nEmbedded captions selectable, both disabled by default'
    for ix,src in enumerate([f.folder/'归潮.srt',f.folder/'归潮.en.srt']):
        a=subprocess.check_output([FF,'-v','error','-i',str(p),'-map',f'0:s:{ix}','-c:s','srt','-f','srt','-']).decode('utf8').strip()
        a=a.replace('\r','').strip()
        ref=src.read_text('utf-8-sig').strip()
        ok=a==ref
        print('track',ix,'matches',ok)
        if not ok:
            print(a[:620]);raise ValueError(src)
h=hashlib.sha256()
with open(p,'rb') as stream:
    for chunk in iter(lambda:stream.read(2**20),b''):h.update(chunk)
if tag!='CN':q1+='\nChinese and English subtitle timing and text verified'
q1+='\nSHA256 '+h.hexdigest()
(out/(tag+' · 技术检查.txt')).write_text(q1+'\n'+brief,encoding='utf8')
assert len(black)==0 and dt<(.00051 if tag=='HEVC' else .00005)
