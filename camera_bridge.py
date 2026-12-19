"""Pass the camera of a duplicate Blender scene back to the film renderer.
Export: blender -b ... -P camera_bridge.py -- --shots 4 --tag A
Preview: python -B camera_bridge.py --tag A --frames 646 --width 1280 --samples 8
Render to a new folder: python -B camera_bridge.py --tag A --clips
"""
from pathlib import Path
import re,json,sys,math,argparse
import numpy as np
base=Path(__file__).resolve().parent
project=next(base.glob('01_*'))
root=project/'样片'/'改机位'
work=project/'工作区'

def options():
    is_blender='bpy' in sys.modules
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='A')
    p.add_argument('--shots',type=int,nargs='+')
    if is_blender:p.add_argument('--camera')
    else:
        p.add_argument('--frames',type=int,nargs='+')
        p.add_argument('--width',type=int,default=1280)
        p.add_argument('--samples',type=int,default=8)
        p.add_argument('--clips',action='store_true')
        p.add_argument('--interval',type=float,default=.25)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:] if is_blender else sys.argv[1:])
    if not re.fullmatch('[a-zA-Z0-9_-]{1,32}',opt.tag):p.error('use a short alphanumeric take name')
    if opt.shots and not all(0<=n<25 for n in opt.shots):p.error('Shot numbers 0 through 24')
    opt.dir=root/opt.tag
    opt.dir.mkdir(exist_ok=True,parents=True)
    opt.data=opt.dir/'camera.json'
    return is_blender,opt

def export(opt):
    import bpy
    sc=bpy.context.scene
    assert (sc.frame_start,sc.frame_end,sc.render.fps)==(1,3120,24)
    bpy.context.preferences.filepaths.temporary_directory=str(work)
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
    assert opt.shots,'Use --shots 4 or an explicit list of shots'
    shots=sorted(set(opt.shots))
    markers={int(x.name[1:3]):x.frame for x in sc.timeline_markers if re.match(r'M[0-9]{2}',x.name)}
    markers[25]=3121
    assert len(markers)==26
    camname=opt.camera
    old=sc.frame_current
    shots_data={}
    # Invert the +90 degree X rotation used by to_blender.py.
    axis=np.array([[1.,0.,0.,0.],[0.,0.,1.,0.],[0.,-1.,0.,0.],[0.,0.,0.,1.]])
    try:
        for shot in shots:
            items=[]
            for frame in range(markers[shot],markers[shot+1]):
                sc.frame_set(frame)
                ob=sc.objects[camname] if camname else sc.camera
                cam=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
                lens=cam.data
                assert lens.type=='PERSP' and not abs(lens.shift_x)+abs(lens.shift_y)>1e-7,'Use a centred perspective camera'
                m=axis@np.array(cam.matrix_world.normalized())
                assert abs(np.linalg.det(m)-1.)<.0001,'Check camera scale/shear'
                focal=lens.lens/lens.sensor_height if lens.sensor_fit=='VERTICAL' else lens.lens/lens.sensor_width*(3840/1632)
                focus=lens.dof.focus_distance
                if lens.dof.focus_object:
                    to=np.array(lens.dof.focus_object.matrix_world.translation)-np.array(cam.matrix_world.translation)
                    focus=abs(np.dot(to,np.array(cam.matrix_world.normalized())[:3,2]))
                items.append([frame,m.tolist(),float(focal),float(focus)])
            shots_data[shot]=items
            print(f'Camera M{shot:02} sampled',len(items),flush=True)
    finally:sc.frame_set(old)
    tmp=opt.data.with_suffix('.partial')
    tmp.write_text(json.dumps(shots_data,ensure_ascii=False),encoding='utf8')
    tmp.replace(opt.data)

def conform(f,data):
    from model import V,cammatrix,unit,cut
    native=f.camera
    moves={};errors=[]
    for name,keys in data.items():
        shot=int(name)
        a,b=map(lambda t:round(24*t),f.CUTS[shot:shot+2])
        assert [k[0] for k in keys]==list(range(a+1,b+1))
        shifts=[]
        for frame,m,l,z in keys:
            c=native((frame-.5)/24.)
            r=cammatrix(c.eye,c.target,c.roll)
            mat=np.array(m)
            shift=np.r_[mat[:3,3]-c.eye,(mat[:3,:3]-r).ravel(),l-c.lens,z-c.focus]
            assert np.isfinite(shift).all() and l>.0001
            errors.append(np.max(np.abs(shift)))
            if np.max(np.abs(shift))<.000022:shift[:]=0.
            shifts.append(shift)
        moves[shot]=np.asarray(shifts)
    print('Largest camera / focus change',float(max(errors)),flush=True)
    def revised(t):
        c=native(t)
        j,a,b,u=cut(f.CUTS,t)
        if j not in moves:return c
        keys=moves[j]
        k=float(np.clip((t-a)*24-.5,0.,len(keys)-1))
        base=int(k);alpha=k-base
        diff=(1.-alpha)*keys[base]+alpha*keys[min(base+1,len(keys)-1)]
        if not np.any(diff):return c
        rot=cammatrix(c.eye,c.target,c.roll)+diff[3:12].reshape(3,3)
        c.eye=(c.eye+diff[:3]).astype('f')
        c.focus=max(.0001,c.focus+diff[13])
        c.target=(c.eye-unit(rot[:,2])*max(1.,c.focus)).astype('f')
        c.lens=max(.001,c.lens+diff[12])
        up=cammatrix(c.eye,c.target,0)
        c.roll=math.atan2(np.dot(rot[:,0],up[:,1]),np.dot(rot[:,0],up[:,0]))
        return c
    f.camera=revised

def preview(opt):
    from screen import savehdr
    from cinema import load,Renderer,render,nice
    from pace import slot
    nice()
    f=load(1)
    data=json.loads(opt.data.read_text('utf-8'))
    conform(f,data)
    if opt.clips:
        import cinema
        targets=opt.shots or sorted(map(int,data))
        assert all(str(k) in data for k in targets)
        def outputs(f):
            hi=opt.dir/'ProRes';lo=opt.dir/'4K'
            for folder in (hi,lo):folder.mkdir(exist_ok=True)
            return hi,lo
        cinema.outputs=outputs
        opt.shots=targets;opt.force=True;opt.test=False
        render(f,opt)
        return
    assert opt.frames,'Choose Blender frame numbers, for example --frames 646 712'
    w=opt.width;h=round(w*.425/2)*2
    assert 320<=w<=3840 and 0<opt.samples<=64
    renderer=Renderer(f,w,h,3)
    for frame in opt.frames:
        assert any(s[0][0]<=frame<=s[-1][0] for s in data.values()),'Frame outside of exported camera range'
        path=opt.dir/(f'frame_{frame:04d}.png')
        slot()
        buf=renderer.frame((frame-.5)/24,opt.samples,wide=True)
        savehdr(buf,w,h,path)
        print('Proof',path,flush=True)

if __name__=='__main__':
    is_blender,opt=options()
    if is_blender:export(opt)
    else:preview(opt)
