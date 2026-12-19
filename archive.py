"""Archive only specified assets with relative paths. No logins, caches, executables or raw rushes."""
from audit import *
import zipfile
zipname=p/'归潮 · 源工程.zip'
root_files='README.md requirements.txt studio.ps1 common.glsl post.glsl model.py studio.py cinema.py sound.py surround.py pace.py deliver.py subtitle_tracks.py screen.py comparison.py clay.py tide_mark.py lines.py subbed.py theater.py printart.py skies.py layout.py to_blender.py to_edit.py blender_look.py verify_blender.py testlook.py camera_bridge.py check.py folio.py audit.py archive.py'.split()
def selected():
    files={root/name for name in root_files}
    for key in ('归潮 · 4K 中文字幕.mp4','三维工程/归潮 · 题字.svg','归潮 · HD.mp4','归潮 · 4K.mp4','归潮 · 分镜手册.pdf','归潮 · 放映室.html','发布署名.txt','归潮.srt','归潮.en.srt','制作说明.md','镜头本.md','交付检查.md','样片/美术概念 · 干港.png','样片/概念图提示词.txt','样片/4K · 成片总览.jpg','工作区/layout.json','工作区/mesh.npz'):
        files.add(p/key)
    for proof in ('CN','HD','4K','ProRes','HEVC','5.1','摄影机','放映室','Blender'):
        files.add(w/(proof+' · 技术检查.txt'))
    for proof in ('CN','4K','HD','ProRes','HEVC'):
        files.add(w/(proof+' · 验片.csv'))
    for s in ('归潮.blend','归潮 · 剪辑.blend','放映页模板.html'):
        files.add(p/'三维工程'/s)
    for sub in ('三维工程/*.py','三维工程/*.glsl','三维工程/天光/*.hdr','三维工程/材质/*.jpg','镜头/M[0-9][0-9].mp4'):
        files.update(p.glob(sub))
    for name in ('配乐.wav','旁白.wav','音效.wav','混音.wav','环绕声 5.1.wav','EL_take1.mp3','EL_take2.mp3','采样/samples.json'):
        files.add(p/'原声'/name)
    for name in json.loads((p/'原声/采样/samples.json').read_text('utf8')):
        files.add(p/'原声/采样'/name)
    for name in ('竖版海报','横版海报'):
        files.add(p/'剧照'/('归潮 · '+name+'.png'))
        files.add(p/'剧照/索引'/(name+'.jpg'))
    for name in ('潮前','潮后'):
        files.add(p/'剧照'/('同机位 · '+name+'.png'))
        files.add(p/'剧照/索引'/(name+'.jpg'))
    files.add(p/'剧照/索引/放映封面.jpg')
    for n in PAIRS:
        files.add(p/'剧照/索引'/f'Clay{n:02d}.png')
        files.add(p/'剧照/索引'/f'Finish{n:02d}.jpg')
    f=load(1)
    for ix in range(25):
        row=field(f,ix)
        files.add(p/'剧照/索引'/(row['id']+'.jpg'))
        if row['png']:files.add(p/'剧照'/row['png'])
    return sorted(files,key=relative)
def inspect_sources(files,partial=False):
    paths=set(files)
    for f in files:
        if not f.is_file():
            if partial:continue
            raise FileNotFoundError(f)
        assert f.stat().st_size>0 and f.resolve()==f and f.is_relative_to(root),relative(f)
        if f.suffix in ('.py','.ps1','.glsl','.md','.srt','.html','.txt','.json'):
            val=f.read_text('utf-8-sig')
            assert not re.search(r'\b(?:sk-[0-9a-zA-Z]{23,}|AKL[0-9a-zA-Z]{25,}|AIzaSy[\w-]{27,})',val)
            assert all(q not in val for q in ('Authorization:'+' Bearer ','C:'+'\\Users\\','C:'+'/Users/')),relative(f)
        if not partial and (f==root/'README.md' or f.parent==p):
            links(f,lambda path:path in paths or any(name.is_relative_to(path) for name in paths))
    print('Selected files',len(files),'present',sum(f.is_file() for f in files),'bytes',sum(f.stat().st_size for f in files if f.exists()),flush=True)
def test_archive(path=zipname):
    with zipfile.ZipFile(path,'r') as z:
        listing=z.namelist()
        hashes={k:h for h,k in (line.split('  ',1) for line in z.read('SHA256SUMS.txt').decode('utf8').splitlines())}
        assert len(listing)==len(hashes)+1 and set(listing)==set(hashes)|{'SHA256SUMS.txt'}
        for name,expected in hashes.items():
            assert '..' not in Path(name).parts and not Path(name).is_absolute()
            with z.open(name) as inp:
                actual=hashlib.file_digest(inp,'sha256').hexdigest()
            assert actual==expected,name
    print('CRC and SHA-256 verified',len(hashes),'files',flush=True)
def create():
    import time
    files=selected()
    growing='--in-progress' in sys.argv
    report=p/'交付检查.md'
    if growing:
        files.sort(key=lambda path:(path==report or path.suffix in ('.txt','.csv') and path.parent==w,relative(path)))
    inspect_sources(files,growing)
    ready=not growing
    temp=w/'project.partial.zip'
    manifest=[]
    with zipfile.ZipFile(temp,'w',allowZip64=True,compresslevel=2) as z:
        for source in files:
            if not ready and (source==report or source.parent==w and source.suffix in ('.txt','.csv')):
                print('Finishing with the completed technical reports.',flush=True)
                deadline=time.monotonic()+720.
                while not report.exists() or report.stat().st_mtime < max(x.stat().st_mtime for x in p.glob('归潮 · *') if x.suffix in ('.mkv','.mp4','.mov')):
                    if time.monotonic()>deadline:raise TimeoutError(report)
                    time.sleep(2.)
                inspect_sources(files)
                ready=True
            key=relative(source)
            stat=source.stat()
            mode=zipfile.ZIP_DEFLATED if source.suffix in {'.npz','.wav','.ps1','.txt','.glsl','.html','.srt','.md','.json','.csv','.py'} else zipfile.ZIP_STORED
            info=zipfile.ZipInfo.from_file(source,key)
            info.compress_type=mode
            if mode==zipfile.ZIP_DEFLATED:
                if hasattr(info,'compress_level'):info.compress_level=2
                else:info._compresslevel=2
            h=hashlib.sha256()
            with source.open('rb') as inp, z.open(info,'w',force_zip64=stat.st_size>=2**31-1) as out:
                for chunk in iter(lambda:inp.read(2**20),b''):
                    out.write(chunk);h.update(chunk)
            assert source.stat().st_mtime_ns==stat.st_mtime_ns,key
            manifest.append(h.hexdigest()+'  '+key+'\n')
            if len(manifest)%70==0 or source.stat().st_size>400_000_000:print('Packed',len(manifest),key,flush=True)
        z.writestr('SHA256SUMS.txt',''.join(manifest).encode('utf8'))
    test_archive(temp)
    digest=sha(temp)
    temp.replace(zipname)
    (p/(zipname.name+'.sha256')).write_text(digest+'  '+zipname.name+'\n',encoding='utf8')
    print(zipname.name,zipname.stat().st_size,digest,flush=True)
if __name__=='__main__':
    nice()
    if '--quick' in sys.argv:inspect_sources(selected(),True)
    elif '--verify' in sys.argv:test_archive()
    else:create()
