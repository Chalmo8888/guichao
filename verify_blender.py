"""Reopen both files in a fresh background session. Validate independent playback."""
import json,bpy,mathutils,math,sys
from pathlib import Path
root=Path(__file__).resolve().parent
p=next(root.glob(f'{int(sys.argv[-1]):02d}_*'))
work=p/'工作区'
dest=p/'三维工程'
spec=json.loads((work/'layout.json').read_text('utf-8'))
bpy.context.preferences.filepaths.temporary_directory=str(work)
bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
def still(s,frame,tag):
    s.render.filepath=str(work/(tag+'.png'))
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=25
    s.frame_set(frame)
    bpy.ops.render.render(write_still=True,use_viewport=False)
    assert (work/(tag+'.png')).is_file()
def open_file(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert sc.frame_start==1 and sc.frame_end==3120 and sc.render.fps==24
    assert sc.render.resolution_x==3840 and sc.render.resolution_y==1632
    assert len(sc.timeline_markers)==25
    return sc
name=p.name[3:]
output=[]
def note(msg):
    print(msg,flush=True);output.append(msg)
sc=open_file(dest/(name+' · 剪辑.blend'))
strips=list(sc.sequence_editor.strips)
movies=sorted((x for x in strips if x.type=='MOVIE'),key=lambda x:x.frame_start)
sounds=[x for x in strips if x.type=='SOUND']
assert len(movies)==25 and len(sounds)==4
for n,(a,b,strip) in enumerate(zip(spec['cuts'],spec['cuts'][1:],movies)):
    assert strip.filepath.startswith('//') and Path(bpy.path.abspath(strip.filepath)).is_file(),strip.filepath
    assert strip.name.startswith(f'M{n:02d}') and not strip.mute
    assert strip.frame_start==round(a*24)+1 and strip.frame_final_end==round(b*24)+1,(strip.name,strip.frame_start,strip.frame_final_end)
for st in sounds:
    assert st.sound.filepath.startswith('//') and Path(bpy.path.abspath(st.sound.filepath)).is_file(),st.sound.filepath
    assert st.frame_start==1 and st.frame_final_end==3121 and (st.mute==(st.channel!=4))
note('Edit reloaded • 25 movies and 4 stereo tracks, relative paths, 25 markers, correct bounds and mute states')
for id,sec in [(4,29.64),(14,84.38),(19,103.886),(24,126.92)]:still(sc,round(sec*24)+1,'VSE'+str(id))
sc=open_file(dest/(name+'.blend'))
assert len(sc.objects)==len(spec['objects'])+2+sum(1 for o in sc.objects if o.get('lighting_rig'))
assert sc.render.engine=='CYCLES' and len(bpy.data.materials)>=18
assert sum(1 for im in bpy.data.images if im.packed_file)>=12
note(f'Cycles setup • {len(bpy.data.materials)} materials, {sum(1 for im in bpy.data.images if im.packed_file)} packed maps')
sc.render.engine='BLENDER_WORKBENCH'
# A volume container is invisible in the viewport. Exclude its box from solid renders, too.
sc.view_layers[0].layer_collection.children['00 | Lighting'].exclude=True
assert len(bpy.data.shape_keys)==len(spec['shapes'])>=7
assert sc.camera.data.sensor_fit=='VERTICAL'
assert sc.camera.data.clip_start<.00055
nkeys=sum(len(k.key_blocks) for k in bpy.data.shape_keys)
assert nkeys==sum(len(v) for v in spec['shapes'].values())
note(f'Layout reloaded • {len(sc.objects)} objects, {len(bpy.data.meshes)} unique meshes, {nkeys} shape keys')
axis=mathutils.Matrix.Rotation(math.pi/2,4,'X')
err=0.
for i,(a,b) in enumerate(zip(spec['cuts'],spec['cuts'][1:])):
    indices=(round(24*a),round((a+b)*12),round(24*b)-1)
    for frame in indices:
        _,m,lens,sun,dof=spec['camera'][frame]
        sc.frame_set(frame+1)
        target=axis@mathutils.Matrix(m)
        conv=sc.camera.matrix_world
        err=max(err,max(abs(conv[j][q]-target[j][q]) for j in range(4) for q in range(4)),abs(sc.camera.data.lens-lens*24.))
        vis=[o for o in sc.objects if o.type=='MESH' and not o.hide_viewport]
        assert len(vis)>0,(i,frame,'empty')
        if i in [0,1,10,24]:assert any('PLANET' in o.name for o in vis)
        if 6<=i<=9:assert any('VAULT' in o.name for o in vis)
        if i in [2,3,4,5,11,12] or 14<=i<=23:assert any('BELL 07' in o.name for o in vis)
        if i==14:assert any('first rain' in o.name for o in vis)
        if 16<=i<=23:assert any('SEA' in o.name for o in vis)
        if i==22:assert any('striker' in o.name for o in vis)
assert err<.00005,err
note(f'Camera and visible geometry verified at 75 frames • maximum matrix / lens error {err:.9f}')
for i,t in [(1,14.96),(4,29.64),(7,51.3),(15,88.13),(20,107.724)]:
    still(sc,round(24*t)+1,'Layout'+str(i))
note('Test outputs • 4 edit frames + 5 workbench frames')
(work/'Blender · 技术检查.txt').write_text('\n'.join(output)+'\n',encoding='utf8')
