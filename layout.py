from studio import *
from model import *
def archive(i):
    f=load(i);st=Stage(f.folder); f.build(st)
    from preview import bake
    shapes=bake(f,st)
    path=st.folder/'工作区';path.mkdir(exist_ok=True)
    optics=[]
    frames=[];samples={key:[] for key in st.objects}
    for frame in range(round(f.CUTS[-1]*24)):
        c=f.camera((frame+.5)/24)
        value=.012*c.lens**2/max(.00001,.0131*c.aperture*c.focus)
        optics.append(float(np.clip(value,.679,116.)) if c.aperture>=.075 else 116.)
        m=M(c.eye);m[:3,:3]=cammatrix(c.eye,c.target,c.roll)
        frames.append([frame+1,m.tolist(),float(c.lens),[float(v) for v in c.sun],float(c.focus)])
        for k,ls in samples.items():ls.append(st.model(k,c.t,c))
    meshes={}; arrays={};obj=[];deform={}
    for name,(mesh,tf,sh) in st.objects.items():
        if id(mesh) not in meshes:
            mid=str(len(meshes));meshes[id(mesh)]=mid
            v,ix=mesh.arrays()
            arrays['v'+mid]=v;arrays['i'+mid]=ix
            if name in shapes:
                deform[mid]=shapes[name][0]
                arrays['s'+mid]=shapes[name][1]
        ls=samples[name]
        kf=[]
        def same(a,b):return (a is None and b is None) or (a is not None and b is not None and np.array_equal(a,b))
        for n,m in enumerate(ls):
            if n>0 and same(m,ls[n-1]) and (n==len(ls)-1 or same(m,ls[n+1])):continue
            kf.append((frames[n][0],None if m is None else m.tolist()))
        obj.append([name,meshes[id(mesh)],kf])
    np.savez(path/'mesh.npz',**arrays)
    (path/'layout.json').write_text(json.dumps(dict(name=st.folder.name[3:],objects=obj,camera=frames,optics=optics,cuts=f.CUTS,notes=f.NOTES,hero=int(getattr(f,'HERO',f.CUTS[2]+2)*24)+1,shapes=deform),ensure_ascii=False),encoding='utf-8')
    d=['# 归潮  /  镜头本',f'\n全长 {f.CUTS[-1]} 秒，3840 × 1632，24 fps。影片从第 0 秒起算。Blender 从第 1 帧起算，区间包含首尾帧。\n','| 镜头 | 起止秒 | 工程帧 | 画面 |','|---|---|---|---|']
    for j,(a,b,note) in enumerate(zip(f.CUTS,f.CUTS[1:],f.NOTES)):
        d.append(f'| M{j:02} | {a} – {b} | {round(a*24)+1} – {round(b*24)} | {note} |')
    srt=f.folder/(st.folder.name[3:]+'.srt')
    if srt.exists():d+=['\n## 旁白与入点\n','~~~',srt.read_text('utf-8-sig').strip(),'~~~']
    d+=['\n## 动作和声音\n','第 87.790 秒，第一滴水触到浮标。镜头跟随水滴落向红漆，水冠散开，中央水柱回弹。第 94 秒以后，闪电先于雷声。','第 110.43 秒，旁白说出最后一个字。首声铃响落在第 112.3125 秒，后三次接触在第 113.7708、115.2708 和 118.2708 秒。最后的行星镜头保留余音。','\n## 工程说明\n','模型、摄影机和形态键见三维工程下的《归潮.blend》。剪辑和分轨见《归潮 · 剪辑.blend》。成片光影、波谱、粒子、景深等由 Python 与 GLSL 工程计算。详细复现步骤见[制作说明](制作说明.md)。']
    (st.folder/'镜头本.md').write_text('\n'.join(d)+'\n',encoding='utf8')
    print(len(obj),'parts',len(frames),'sampled keys',len(deform),'deforming meshes',flush=True)
if __name__=='__main__':archive(int(sys.argv[1]))
