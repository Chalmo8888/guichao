import bpy,sys,os,json,math,mathutils,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
folder=next(root.glob(f'{int(sys.argv[-1]):02d}_*'))
temp=folder/'工作区';dest=folder/'三维工程'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.temporary_directory=str(temp)
bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
scene=bpy.context.scene
d=json.loads((temp/'layout.json').read_text('utf8'))
scene.name=d['name']
scene.render.resolution_x=3840;scene.render.resolution_y=1632;scene.render.resolution_percentage=100;scene.render.fps=24
scene.render.filepath='//../样片/layout_'
scene.frame_start=1;scene.frame_end=round(d['cuts'][-1]*24)
scene.world=bpy.data.worlds.new('Dusk');scene.world.color=(.065,.098,.156)
Matrix=mathutils.Matrix
axis=Matrix.Rotation(math.pi/2,4,'X')
data=np.load(temp/'mesh.npz')
meshes={};groups={}
sys.path.insert(0,str(root))
import blender_look
def build(mid):
    if mid in meshes:return meshes[mid]
    v=data['v'+mid];idx=data['i'+mid]
    animated=mid in d['shapes']
    if not animated:
        a,b,c=[v[ix,:3] for ix in idx.T]
        flip=(np.cross(b-a,c-a)*v[idx[:,0],3:6]).sum(axis=1)<-.0000001
        idx[flip]=idx[flip,::-1]
    me=bpy.data.meshes.new(folder.name+' • '+mid)
    me.vertices.add(len(v));me.vertices.foreach_set('co',v[:,:3].copy().ravel())
    me.loops.add(idx.size);me.loops.foreach_set('vertex_index',np.ascontiguousarray(idx,dtype='i').ravel())
    me.polygons.add(len(idx));me.polygons.foreach_set('loop_start',np.arange(0,idx.size,3,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(idx),np.bool_))
    me.update(calc_edges=True)
    colors=me.color_attributes.new(name='Ink',type='FLOAT_COLOR',domain='POINT')
    rgba=np.ones((len(v),4),'f');rgba[:,:3]=v[:,6:9]
    colors.data.foreach_set('color',rgba.ravel())
    me.color_attributes.active_color=colors
    for label,nums in [('Roughness',v[:,10]),('Metallic',v[:,11]),('Luminous',np.where(v[:,9]==3.,3.2,0.))]:
        a=me.attributes.new(name=label,type='FLOAT',domain='POINT')
        a.data.foreach_set('value',np.ascontiguousarray(nums,dtype='f'))
    blender_look.materials(me,v,idx)
    meshes[mid]=me
    return me
def make(name,dat,fam):
    if fam not in groups:
        g=bpy.data.collections.new(fam);scene.collection.children.link(g);groups[fam]=g
    obj=bpy.data.objects.new(name,dat);groups[fam].objects.link(obj);obj.rotation_mode='QUATERNION'
    return obj
def curves(o,channel,frames,values,constant=False):
    anim=o.animation_data_create()
    if anim.action is None:anim.action=bpy.data.actions.new(o.name+' · keys')
    for i,dims in enumerate(np.asarray(values).reshape(len(frames),-1).T):
        fun=anim.action.fcurve_ensure_for_datablock(o,channel,index=i)
        keys=fun.keyframe_points
        keys.add(len(frames))
        keys.foreach_set('co',np.stack([frames,dims],axis=1).astype('f').ravel())
        mode='CONSTANT' if constant else 'LINEAR'
        for key in keys:key.interpolation=mode
        fun.update()
def motion(ob,keys):
    f=[];loc=[];rot=[];scl=[];visible=[];when=[]
    for frame,m in keys:
        hide=m is None
        if not visible or visible[-1]!=hide:
            visible.append(hide);when.append(frame)
        if hide:continue
        p,q,s=(axis@Matrix(m)).decompose()
        if rot:q.make_compatible(rot[-1])
        f.append(frame);loc.append(p);rot.append(q);scl.append(s)
    for ch in ['hide_viewport','hide_render']:
        if len(visible)>1:curves(ob,ch,when,visible,True)
        else:setattr(ob,ch,visible[0])
    if f:
        for ch,vals in [('location',loc),('rotation_quaternion',rot),('scale',scl)]:
            ar=np.array(vals)
            if np.max(np.ptp(ar,axis=0))<1.e-8:setattr(ob,ch,vals[0])
            else:curves(ob,ch,f,vals)
def deform(ob,mid):
    timings=d['shapes'][mid];samples=data['s'+mid]
    for i,(t,points) in enumerate(zip(timings,samples)):
        sk=ob.shape_key_add(name=f'{t:04d}',from_mix=False)
        if i==0:ob.data.shape_keys.use_relative=False
        sk.interpolation='KEY_LINEAR'
        sk.data.foreach_set('co',points.flatten())
    value=ob.data.shape_keys
    vals=[x.frame for x in value.key_blocks]
    assert max(vals)>min(vals),vals
    curves(value,'eval_time',timings,vals)
    print('Deformed surface',ob.name,len(vals),vals[0],vals[-1],flush=True)
for name,mid,kf in d['objects']:
    ob=make(name,build(mid),name.split(' • ')[0])
    ob.data.name=ob.name.split(' • ')[-1]+' · '+mid
    if mid in d['shapes']:deform(ob,mid)
    motion(ob,kf)
ca=bpy.data.cameras.new('Scope');ca.sensor_fit='VERTICAL';ca.sensor_height=24.;ca.clip_start=.0005;ca.clip_end=16000.
cam=make('CAM | scope',ca,'00 | Camera');scene.camera=cam
li=bpy.data.lights.new('Key',type='SUN');li.energy=3.45;li.angle=.044
sun=make('SUN | key',li,'00 | Camera')
frames,matrices,lens,directions,focus=zip(*d['camera'])
motion(cam,list(zip(frames,matrices)))
curves(ca,'lens',frames,[24*l for l in lens])
curves(ca,'dof.focus_distance',frames,focus)
ca.dof.use_dof=True
ca.dof.aperture_ratio=.86
ca.dof.aperture_blades=9
ca.dof.aperture_rotation=.116
if 'optics' in d:curves(ca,'dof.aperture_fstop',frames,d['optics'])
sunkeys=[]
for s in directions:
    q=axis.to_quaternion()@mathutils.Vector(s).to_track_quat('Z','Y')
    if sunkeys:q.make_compatible(sunkeys[-1])
    sunkeys.append(q)
curves(sun,'rotation_quaternion',frames,sunkeys)
for i,name in enumerate(d['notes']):scene.timeline_markers.new(f'M{i:02d}   {name}',frame=round(d['cuts'][i]*24)+1)
for fn in [*dest.glob('*.py'),*dest.glob('*.glsl'),root/'common.glsl',root/'post.glsl',root/'model.py',root/'studio.py',root/'blender_look.py',root/'skies.py',root/'cinema.py',root/'subtitle_tracks.py',root/'pace.py',root/'camera_bridge.py',folder/'镜头本.md']:
    if fn.exists():
        datablock=bpy.data.texts.new(fn.name);datablock.write(fn.read_text('utf-8-sig'))
guide=bpy.data.texts.new('00 • 使用说明')
guide.write('《归潮》三维场景与机位。按数字键 0 切换摄影机，Alt + 滚轮或拖动时间轴查看运动。\n摄影机和浮标用逐帧动作，海面、水冠与冰体用形态键。场景按当前镜头自动显示。\n实体视图显示顶点色。按 F12 可用 Cycles 预览材质和全景光照。正片的粒子、景深与调色在剪辑工程中查看，最终画面由外部 Python 与 GLSL 脚本生成。\n在工程副本里可以选择另一台透视摄影机。使用 camera_bridge.py 将该机位带回电影渲染器。操作见制作说明.md。\n镜头信息见镜头本.md。\n')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.clip_start=.0005;space.clip_end=16000
        space.shading.color_type='VERTEX';space.shading.light='STUDIO'
        space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
        space.overlay.show_overlays=False
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=23
scene.frame_set(d['hero'])
scene.render.use_sequencer=False
blender_look.lighting(scene,li,d)
blender_look.rig(scene,d)
scene.frame_set(d['hero'])
scene.display.shading.color_type='VERTEX';scene.display.shading.light='STUDIO'
scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='WORLD'
scene.render.filepath='//../样片/布局_'
target=(temp/'试灯.blend') if os.environ.get('LOOK_TEST') else dest/(d['name']+'.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
print('ARCHIVE OK',len(scene.objects),scene.frame_end,flush=True)
