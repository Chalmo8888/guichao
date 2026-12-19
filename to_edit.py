"""Conform the locked 25 shots and 48 kHz stems in a portable Blender Video Sequencer edit."""
from pathlib import Path
import sys, bpy,json
root=Path(__file__).resolve().parent
folder=next(root.glob(f'{int(sys.argv[-1]):02d}_*'))
temp=folder/'工作区'
dest=folder/'三维工程'
d=json.loads((temp/'layout.json').read_text('utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
pref=bpy.context.preferences
pref.filepaths.save_version=0
pref.filepaths.temporary_directory=str(temp)
pref.filepaths.use_auto_save_temporary_files=False
scene=bpy.context.scene
scene.name=d['name']+' · 剪辑'
scene.render.resolution_x=3840;scene.render.resolution_y=1632;scene.render.resolution_percentage=100
scene.render.fps=24;scene.render.fps_base=1.
scene.render.use_sequencer=True
scene.render.use_compositing=False
scene.render.filepath='//../样片/剪辑_'
scene.view_settings.view_transform='Standard'
scene.frame_start=1;scene.frame_end=round(24*d['cuts'][-1])
scene.sync_mode='AUDIO_SYNC'
seq=scene.sequence_editor_create()
for j,(a,b,title) in enumerate(zip(d['cuts'],d['cuts'][1:],d['notes'])):
    p=folder/'镜头'/f'M{j:02d}.mp4'
    name=f'M{j:02d}  '+title
    assert p.is_file(),p
    start=round(a*24)+1
    clip=seq.strips.new_movie(name,str(p),5,start)
    assert int(clip.frame_duration)==round((b-a)*24),(name,clip.frame_duration,(b-a)*24)
    clip.use_proxy=False
    clip.color_tag='COLOR_0'+str(1 if j in [0,1,24] else 2 if j<6 else 5 if j<10 else 3 if j<14 else 6 if j<20 else 4)
    clip.filepath='//../镜头/'+p.name
    clip.select=False
    mark=scene.timeline_markers.new(name,frame=start)
for j,(label,ch) in enumerate([('混音',4),('旁白',3),('音效',2),('配乐',1)]):
    p=folder/'原声'/(label+'.wav')
    strip=seq.strips.new_sound(label,str(p),ch,1)
    strip.mute=ch!=4;strip.select=False
    strip.show_waveform=True
    strip.color_tag='COLOR_0'+str([4,2,5,6][j])
    strip.sound.filepath='//../原声/'+p.name
    assert strip.frame_duration==scene.frame_end,(strip.frame_duration,scene.frame_end)
for i,n in enumerate(['配乐','音效','旁白','母带','画面'],1):
    seq.channels[i].name=n
readme=bpy.data.texts.new('00 • 使用说明')
readme.write('《归潮》  3840 × 1632  /  24 fps  /  02′10″\n\n通道 5 为成片的 25 个无声画面镜头。\n通道 4 是混音母带。通道 3、2、1 分别为旁白、音效、配乐。\n单独调整声轨时请静音母带并取消分轨静音。分轨保留母带处理前的电平。\n请保留上一级镜头和原声目录。两条可关闭字幕另存为根目录的 SRT。\n')
scene.frame_set(712)
bpy.context.window.workspace.name='归潮 · 剪辑'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        sp=area.spaces.active
        sp.view_type='SEQUENCER_PREVIEW'
        sp.show_region_ui=False
        sp.show_region_toolbar=False
        # The UI defaults are used for preview resolution in background mode.
        if hasattr(sp,'show_strip_name'):sp.show_strip_name=True
        if hasattr(sp,'show_strip_source'):sp.show_strip_source=False
        if hasattr(sp,'show_strip_duration'):sp.show_strip_duration=True
        for region in area.regions:
            if region.type=='WINDOW':
                with bpy.context.temp_override(area=area,region=region):
                    if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
scene.render.filepath='//../样片/剪辑_'
bpy.ops.wm.save_as_mainfile(filepath=str(dest/(scene.name+'.blend')),compress=True,relative_remap=False)
print('Conform',len(seq.strips),scene.frame_end)
