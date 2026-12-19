"""Check the finished screening set and archive metadata, without changing the footage."""
import re,struct,json,hashlib,subprocess,os,sys
from pathlib import Path
from cinema import nice,FF
from screen import KEYS,STILLS,PAIRS,field,load
from pypdf import PdfReader
from urllib.parse import unquote
from PIL import Image
import soundfile as sf
root=Path(__file__).resolve().parent
p=next(root.glob('01_*'))
w=p/'工作区'
fn=p.name[3:]
def sha(src):
    with src.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def audio_assets():
    src=p/'原声/采样'
    files=json.loads((src/'samples.json').read_text('utf-8-sig'))
    assert len(files)==109
    for name,(link,ident,n) in files.items():
        assert Path(name).name==name and link.startswith('https://')
        m=src/name
        assert m.stat().st_size==n and hashlib.sha1((f'blob {n}\0').encode()+m.read_bytes()).hexdigest()==ident,m
    assert len([k for k in files if k.endswith(('.mp3','.wav','.ogg'))])==105
    for n in ['混音','旁白','配乐','音效','环绕声 5.1']:
        info=sf.info(p/'原声'/(n+'.wav'))
        assert info.frames==6240000 and info.samplerate==48000 and info.subtype=='PCM_24'
        assert info.channels==(6 if '5.1' in n else 2)
    print('Verified 109 sampled assets / credits and five 24-bit WAVs.',flush=True)
def relative(path):
    return path.relative_to(root).as_posix()
def links(e,check):
    if e.suffix=='.md':
        targets=re.findall(r'\]\(([^)]+)\)',e.read_text('utf-8-sig'))
    elif e.suffix=='.html':
        targets=re.findall(r'(?:src|href)="([^"]+)"',e.read_text('utf-8-sig').split('<script>')[0])
    else:return
    for item in targets:
        if not item.startswith(('#','http://','https://')):
            result=(e.parent/unquote(item)).resolve()
            assert result.is_relative_to(root) and check(result),(item,e.name)
def preflight():
    audio_assets()
    for folder in (root,p/'三维工程'):
        for path in folder.glob('*.py'):compile(path.read_text('utf-8-sig'),relative(path),'exec')
    for sub,count,mask in [('材质',13,'*.jpg'),('天光',11,'*.hdr')]:
        a=[x for x in (p/'三维工程'/sub).glob(mask) if x.stat().st_size>1024]
        assert len(a)==count,(len(a),sub)
        if sub=='材质':
            for x in a:
                with Image.open(x) as im:im.verify()
    assert len(list((p/'镜头').glob('M[0-9][0-9].mp4')))==25
    print('Source syntax, 13 PBR images, 11 HDR images and 25 shot files available.',flush=True)
def pictures():
    f=load(1)
    stills=p/'剧照'
    previews=stills/'索引'
    names=[field(f,k)['png'] for k in STILLS]+['同机位 · 潮前.png','同机位 · 潮后.png','归潮 · 竖版海报.png','归潮 · 横版海报.png']
    for name in names:
        path=stills/name
        with path.open('rb') as fp:header=fp.read(26)
        assert header[:8]==b'\x89PNG\r\n\x1a\n'
        sizes=(2400,3600) if '竖版' in name else (3840,2160) if '横版' in name else (3840,1632)
        assert struct.unpack('>IIBB',header[16:26])==(*sizes,16,2),name
        with Image.open(path) as im:im.verify()
    for j in range(25):
        shot=f'M{j:02d}'
        jpg=previews/(shot+'.jpg')
        assert jpg.stat().st_mtime>=(p/'镜头'/(shot+'.mp4')).stat().st_mtime
        with Image.open(jpg) as im:
            assert im.size==(640,272)
            im.verify()
    for img in (previews/'放映封面.jpg',previews/'横版海报.jpg',previews/'竖版海报.jpg',previews/'潮前.jpg',previews/'潮后.jpg'):
        with Image.open(img) as im:im.verify()
    assert len(PAIRS)==7
    for n in PAIRS:
        for path in (previews/f'Clay{n:02d}.png',previews/f'Finish{n:02d}.jpg'):
            with Image.open(path) as im:
                assert im.size==(1920,816),path
                im.verify()
    print('Verified 25 16-bit originals and 44 programme previews.',flush=True)
def packet_hash(inputs,stream):
    cmd=[FF,'-hide_banner','-v','error',*map(str,inputs),'-map',stream,'-c','copy','-f','hash','-hash','sha256','-']
    return subprocess.check_output(cmd).decode('ascii').strip().split('=')[-1].lower()
def films():
    import time
    idx=w/'高精度分镜'/'reels.ffconcat'
    m=next(p.glob('*ProRes*.mov'))
    frames=packet_hash(['-f','concat','-safe',0,'-i',idx],'0:v:0')
    assert frames==packet_hash(['-i',m],'0:v:0')
    print('ProRes video payload matches all 25 editorial reels.',frames,flush=True)
    results={}
    for tag in ('CN','4K','HD','ProRes','HEVC'):
        src=next(p.glob('*ProRes*.mov' if tag=='ProRes' else '*HEVC.mkv' if tag=='HEVC' else '*4K 中文字幕.mp4' if tag=='CN' else '*'+tag+'.mp4'))
        proof=w/(tag+' · 技术检查.txt')
        if '--in-progress' in sys.argv:
            timeout=time.monotonic()+450.
            while not proof.exists() or proof.stat().st_mtime<src.stat().st_mtime:
                if time.monotonic()>timeout:raise TimeoutError(tag)
                time.sleep(2.)
        spec=proof.read_text('utf8')
        assert proof.stat().st_mtime>=src.stat().st_mtime
        assert '3120 frames decoded' in spec and 'dark at []' in spec and 'still at []' in spec
        dt=float(re.search(r'PTS max error ([\d.]+) s',spec)[1])
        assert dt<(.00051 if tag=='HEVC' else .00005)
        if tag=='CN':assert 'Eight caption masks match' in spec
        else:assert 'both disabled by default' in spec
        if tag=='HEVC':assert '25 named chapters' in spec and '25 chapter starts coincide with keyframes.' in spec
        if tag=='ProRes':assert '5.1 sample-for-sample match' in spec and 'Master mix sample-for-sample match' in spec
        digest=re.search(r'(?m)^SHA256 ([0-9a-f]{64})',spec)[1]
        assert sha(src)==digest,(tag,'file changed after full decode')
        print('Digest matches decoded file',src.name,flush=True)
        loud=re.search(r'(?m)^I:\s+(-?[\d.]+) LUFS',spec)[1]
        peak=re.search(r'(?m)^Peak:\s+(-?[\d.]+) dBFS',spec)[1]
        assert -17.1<float(loud)<-14.9 and float(peak)<-.49
        results[tag]=(src,digest,loud,peak)
    music=[packet_hash(['-i',results[k][0]],'0:a:0') for k in ('4K','HD','CN')]
    assert len(set(music))==1
    print('HD, 4K and subtitled 4K audio payloads match.',flush=True)
    return results,frames
def report():
    preflight()
    pictures()
    assert len(PdfReader(p/'归潮 · 分镜手册.pdf').pages)==12
    assert '75 frames' in (w/'Blender · 技术检查.txt').read_text('utf8')
    assert 'renderer change 0' in (w/'摄影机 · 技术检查.txt').read_text('utf8')
    assert 'All local links available.' in (w/'放映室 · 技术检查.txt').read_text('utf8')
    results,digest=films()
    s=['# 归潮　交付检查','',
       '下列五份交付片均解码得到 3,120 帧，24 fps，130.000 秒。MP4 和 MOV 的时间戳与时间线一致。MKV 以毫秒为单位，时间戳最大取整误差不超过半毫秒。按 192 × 82 亮度和相邻帧差检查，正片主体未发现黑帧或停帧。片头、片尾的设计性黑场单独处理。','',
       '| 成片 | 大小 | 立体声响度 | 真峰值 |','| --- | --- | --- | --- |']
    for tag,(src,sha256,loud,peak) in results.items():
        s.append(f'| {src.name} | {src.stat().st_size/(1024**2):,.1f} MiB | {loud} LUFS | {peak} dBTP |')
    s+=['','中文字幕版里有八处字幕，逐条抽取了字幕帧并核对了文字覆盖区域。其余四份正片的中英文字幕与源 SRT 的文字和出入点一致，内封轨道默认关闭。五份成片均保留声音署名。','','- 三份 MP4 的 AAC 码流 SHA-256 一致。ProRes 母版的立体声与 5.1 PCM 分别与对应 WAV 逐样本一致。',
       '- 家庭影院版的 25 个双语章节起点均对应视频关键帧。提取出的封面与竖版 JPEG 摘要相同。立体声与 5.1 两轨 FLAC 解码后和原始 PCM 逐样本一致。',
       '- 母版与 25 个 ProRes 分镜按顺序拼接后的视频数据摘要一致。5.1 WAV 为 6 个独立声道，24 位、48 kHz，每声道 6,240,000 个采样点。环绕版未作实体多扬声器试听。',
       '- 在独立 Blender 进程重开场景和剪辑，复查了 75 处机位、25 个镜头的边界与所有音轨静音状态。另测试了十段原机位与一段替换机位的往返。',
       '- 核对 21 张电影剧照、2 张同机位对照图、2 张海报的 PNG 格式、色深与尺寸。检查了 44 张放映页预览图和 12 页 PDF。',
       '- 离线页面已在 Chromium 测试播放、选镜、切换画质与字幕、播放结束、潮前潮后对照、七组灰模与正片对照、手机宽度和页面文件链接。',
       '- 音频采样及其许可说明共 109 项，Git 对象标识和字节数全部吻合。',
       '','## SHA-256','',
       '用 PowerShell 的 Get-FileHash 命令或其他 SHA-256 工具核对原始文件。若重新渲染、剪辑或更新了元数据，摘要会改变。','']
    for tag,(src,sha256,_,_) in results.items():s.extend([f'**{src.name}**','',f'~~~\n{sha256}\n~~~',''])
    s+=['**25 个 ProRes 视频分镜依次拼接的数据摘要**','',f'~~~\n{digest}\n~~~','',
        '原工作区保留家庭影院版、独立 ProRes 母版及中间分镜。源工程压缩包内另有 SHA256SUMS.txt，按相对路径记录收录的每个文件。']
    (p/'交付检查.md').write_text('\n'.join(s)+'\n',encoding='utf8')
    for doc in [root/'README.md',*p.glob('*.md'),p/'归潮 · 放映室.html']:links(doc,lambda x:x.exists())
    print('Delivery report ready.',flush=True)
if __name__=='__main__':
    nice()
    if '--quick' in sys.argv:preflight()
    else:report()
