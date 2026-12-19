"""Verify the single-file master: pictures, title timing, speech sync, audio and retained credit."""
from prologue import *
from hashlib import file_digest
import re,io,soundfile as sf
from fractions import Fraction
import cv2
cv2.setNumThreads(2)
report=[]
def note(*parts):
    a=' '.join(map(str,parts))
    print(a,flush=True);report.append(a)
def pictures(path,n):
    # Compare H.264 slices, leaving container headers and repeated SPS/PPS out of the digest.
    stream=media(['-i',path,'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb,filter_units=pass_types=1|5','-f','framehash','-hash','sha256','-'],capture_output=True)
    data=stream.stdout.decode('ascii')
    num,den=map(int,re.search(r'#tb 0: (\d+)/(\d+)',data).groups())
    assert '#dimensions 0: 3840x1632' in data and '#codec_id 0: h264' in data
    tb=Fraction(num,den)
    index={}
    for s in data.splitlines():
        if not s.startswith('0,'):continue
        row=s.split(',')
        k=int(row[2])*tb*fps
        assert k.denominator==1 and int(row[3])*tb*fps==1
        assert int(k) not in index
        index[int(k)]=row[5].strip()
    assert len(index)==n and sorted(index)==list(range(n))
    return [index[i] for i in range(n)]

def pixels(path):
    # Full decode, every frame in presentation order. Compare card dissolves against their planned curves.
    w,h=480,204
    cmd=[FF,'-nostdin','-v','error','-xerror','-filter_threads','2','-threads','4','-i',str(path),
        '-map','0:v:0','-vf',f'scale={w}:{h}:flags=area:in_color_matrix=bt709,format=gray','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','pipe:1']
    n=0
    samples=[];dark=[];previous=None;body=[]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        while True:
            chunk=proc.stdout.read(w*h)
            if not chunk:break
            assert len(chunk)==w*h
            arr=np.frombuffer(chunk,dtype='u1').reshape((h,w))
            if n<288:
                samples.append(arr.copy())
            elif n>288+46 and n<288+2997:
                if arr.mean()<2.25 or arr.std()<.7:dark.append(n)
                if previous is not None:body.append(float(cv2.absdiff(arr,previous).mean()))
            previous=arr
            n+=1
        assert proc.wait()==0
    assert n==3408 and not dark,(n,dark)
    sample=np.stack(samples)
    assert min(sample[0:90].mean((1,2)))>34.
    assert sample[119:124].max()<=2 and sample[201:208].max()<=2 and sample[284:288].max()<=2
    assert sample[158].max()>=230 and sample[241].max()>=220
    for lo,hi,key in ((120,204,159),(204,288,240)):
        target=cv2.resize(cards_frame(card_design(1),key),(w,h),interpolation=cv2.INTER_AREA)
        assert np.corrcoef(sample[key].reshape(-1),target.reshape(-1))[0,1]>.989
        for k in range(lo,hi):
            t=(k+.5)/24
            level=float(sample[k].mean())/sample[key].mean()
            expected=fade(t)
            assert min(expected[0:2] if key==159 else [expected[3]])-.033<=level<=max(expected[0:2] if key==159 else [expected[3]])+.033,(k,level,expected)
    note('Full decode:',n,'frames, no unexpected black frames. Two card masks and both fade curves verified.')
    note('Intentional pure black holds at the expected 5, 8.5 and 12 s joins.')
    np.savetxt(out/'开场亮度.csv',np.c_[np.arange(288),np.arange(288)/fps,sample.mean((1,2)),sample.max((1,2))],delimiter=',',header='index,time,mean_luma,max_luma',fmt='%.6f')
def contact(path):
    source=cv2.VideoCapture(str(path),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert source.isOpened() and source.get(cv2.CAP_PROP_FRAME_COUNT)==3408 and source.get(cv2.CAP_PROP_FPS)==24
    tiles=[]
    for t in (.35,3.86,6.53,10.11,17.54,33.875,123.,138.68):
        j=round(t*24);source.set(cv2.CAP_PROP_POS_FRAMES,j)
        ok,arr=source.read();assert ok and arr.shape==(1632,3840,3)
        assert abs(source.get(cv2.CAP_PROP_POS_MSEC)*.001-j/24)<.0001
        tiles.append(cv2.resize(arr,(640,272),interpolation=cv2.INTER_AREA))
    source.release()
    img=np.vstack([np.hstack(tiles[t:t+2]) for t in range(0,len(tiles),2)])
    cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,96])[1].tofile(str(out/'成片抽帧.jpg'))
def audio_test(path):
    cmd=[FF,'-hide_banner','-nostdin','-i',str(path),'-map','0:a:0','-af','ebur128=peak=true','-f','null','-']
    log=subprocess.run(cmd,capture_output=True,check=True).stderr.decode('utf8','replace')
    assert 'Duration: 00:02:22.00' in log and 'bt709' in log and '24 fps' in log
    assert 'Oculus Audio Pack 01' in log and '48000 Hz, stereo' in log and 'aac' in log
    loud=float(re.findall(r'\bI:\s+(-?[\d.]+) LUFS',log)[-1])
    peak=float(re.findall(r'\bPeak:\s+(-?[\d.]+) dBFS',log)[-1])
    assert -17.8<loud<-15. and peak<-.5,(loud,peak)
    ref,sr=sf.read(out/'整片混音.wav',dtype='float32')
    assert sr==48000 and len(ref)==142*sr
    decoded=media(['-i',path,'-map','0:a:0','-c:a','pcm_f32le','-ar','48000','-ac','2','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(decoded,'<f4').reshape(-1,2)
    assert len(ref)<=len(x)<len(ref)+1024,(len(ref),len(x))
    # Check zero-delay coherence around all important joins and every narrated phrase.
    tests=[]
    for t in (.3,4.7,5.5,8.83,11.44,12.41,17.5,33.6,41.86,53.39,61.56,122.57,124.2,139.12):
        a=int(t*sr);b=a+sr
        tests.append(float(np.corrcoef(ref[a:b].reshape(-1),x[a:b].reshape(-1))[0,1]))
    assert min(tests)>.975,tests
    note('Stereo AAC, 48000 Hz. Loudness',loud,'LUFS. True peak',peak,'dBTP.')
    note('Timing against the PCM master at 14 events, minimum zero-lag correlation',round(min(tests),6))
    note('Oculus Audio Pack attribution retained in MP4 metadata.')
if __name__=='__main__':
    if '--contact' in sys.argv:contact(complete)
    if '--check' in sys.argv:
        a=pictures(complete,3408);b=pictures(feature,3120)
        assert a[288:]==b
        assert a[:120]==pictures(out/'harbor.mp4',120) and a[120:288]==pictures(out/'credits.mp4',168)
        note('3840 x 1632 at 24 fps. 142 s with 3408 consecutive presentation timestamps.')
        note('H.264 SHA-256 on all video access units. Matches 120 harbour + 168 credits + 3120 original subtitled frames.')
        audio_test(complete)
        pixels(complete)
        with complete.open('rb') as src:note('SHA-256',file_digest(src,'sha256').hexdigest())
        (out/'核验.txt').write_text('\n'.join(report)+'\n',encoding='utf8')
