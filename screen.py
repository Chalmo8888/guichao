"""Assemble an offline screening page, shot index, high-resolution stills and public credit."""
from cinema import *
import re
KEYS=[5.54,14.97,21.011,24.149,26.88,36.93,44.319,51.34,55.389,59.61,66.863,71.682,74.54,78.462,84.38,88.196,93.32,94.56,100.91,104.24,107.924,110.739,114.572,119.62,121.51]
STILLS=[0,1,2,4,5,6,7,9,10,11,12,13,14,15,17,18,19,20,22,23,24]
def captions(file):
    def seconds(s):
        h,m,t=s.split(':')
        return int(h)*3600+int(m)*60+float(t.replace(',','.'))
    cues=[]
    for block in re.split(r'\n\n+',file.read_text('utf-8-sig').strip()):
        idx,times,text=block.split('\n',2)
        begin,end=map(seconds,times.split(' --> '))
        cues.append([begin,end,text])
    return cues
def field(f,i):
    a=f.CUTS[i]
    k=round(KEYS[i]*24)
    assert a*24<=k<f.CUTS[i+1]*24
    name,descr=f.NOTES[i].split(' / ')
    return {'id':f'M{i:02}','start':a,'end':f.CUTS[i+1],'frame':k,'name':name,'shot':descr,'png':f'M{i:02} · {name}.png' if i in STILLS else ''}
def savehdr(buf,w,h,file):
    import cv2
    cv2.setNumThreads(3)
    img=np.frombuffer(buf,dtype='<u2').reshape(h,w,4)
    bgr=np.ascontiguousarray(img[::-1,:,2::-1])
    temp=file.with_suffix('.tmp')
    ok,out=cv2.imencode('.png',bgr,[cv2.IMWRITE_PNG_COMPRESSION,3])
    assert ok
    out.tofile(str(temp))
    decoded=cv2.imdecode(np.fromfile(str(temp),'u1'),cv2.IMREAD_UNCHANGED)
    assert np.array_equal(decoded,bgr)
    temp.replace(file)
def art(f,force):
    dst=f.folder/'剧照'
    dst.mkdir(exist_ok=True)
    w,h=3840,1632
    ren=Renderer(f,w,h,3)
    for j in STILLS:
        row=field(f,j)
        file=dst/row['png']
        if file.exists() and not force:continue
        t=(row['frame']+.5)/24
        from pace import slot
        slot()
        savehdr(ren.frame(t,LOCKED[j],wide=True),w,h,file)
        print('RGB16',file.name,f'{t:.4f}s',flush=True)
        time.sleep(2.46)
def thumbnails(f,force):
    import cv2
    cv2.setNumThreads(2)
    dst=f.folder/'剧照/索引'
    dst.mkdir(parents=True,exist_ok=True)
    for j in range(len(KEYS)):
        row=field(f,j)
        file=f.folder/'镜头'/(row['id']+'.mp4')
        thumb=dst/(row['id']+'.jpg')
        if thumb.exists() and thumb.stat().st_mtime>file.stat().st_mtime and not force:continue
        src=cv2.VideoCapture(str(file),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
        k=row['frame']-round(row['start']*24)
        src.set(cv2.CAP_PROP_POS_FRAMES,k)
        ok,im=src.read();src.release()
        assert ok,(file,k)
        def save(path,width):
            crop=cv2.resize(im,(width,round(width*.425)),interpolation=cv2.INTER_AREA)
            ok,img=cv2.imencode('.jpg',crop,[cv2.IMWRITE_JPEG_QUALITY,95])
            assert ok
            img.tofile(str(path))
        save(thumb,640)
        if j==4:save(dst/'放映封面.jpg',2560)
    print('Thumbnails verified',flush=True)
PAIRS={1:'星环',4:'干港',5:'铜铃',7:'冰库',15:'水冠',19:'水下',20:'风浪'}
def closeups(f,force):
    folder=f.folder/'剧照';dest=folder/'索引'
    for i in PAIRS:
        tag=f'{i:02d}'
        plate=folder/field(f,i)['png']
        file=dest/('Finish'+tag+'.jpg')
        if not plate.exists():continue
        if file.exists() and file.stat().st_mtime>plate.stat().st_mtime and not force:continue
        with Image.open(plate) as pic:
            pic.thumbnail((1920,816),Image.Resampling.LANCZOS)
            pic.save(file,quality=96,subsampling=0)
        print('Comparison',tag,flush=True)
def build(f):
    data=dict(shots=[field(f,i) for i in range(len(KEYS))],sub=[captions(f.folder/k) for k in ('归潮.srt','归潮.en.srt')])
    html=(f.folder/'三维工程/放映页模板.html').read_text('utf8')
    html=html.replace('/*filmData*/',json.dumps(data,ensure_ascii=False))
    (f.folder/'归潮 · 放映室.html').write_text(html,encoding='utf8')
    credits='《归潮》  /  THE RETURNING TIDE\n\n中文旁白由 ElevenLabs 合成，使用 Pangge – Chinese Narrator 声线。\n使用了 Oculus Audio Pack 01 的音效。公开发布时请保留以下署名和链接。\n\n'+credit()+'\n'
    (f.folder/'发布署名.txt').write_text(credits,encoding='utf-8-sig')
if __name__=='__main__':
    nice()
    parser=argparse.ArgumentParser()
    parser.add_argument('--stills',action='store_true')
    parser.add_argument('--force',action='store_true')
    parser.add_argument('--html',action='store_true')
    args=parser.parse_args()
    f=load(1)
    if args.stills:art(f,args.force)
    if not args.html:
        thumbnails(f,args.force)
        closeups(f,args.force)
    build(f)
