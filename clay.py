"""Clayed Blender views for the interactive VFX comparisons in the offline programme."""
from pathlib import Path
import os,sys,time,bpy
root=Path(__file__).resolve().parent
p=next(root.glob('01_*'))
work=p/'工作区'
here=p/'剧照/索引'
here.mkdir(exist_ok=True,parents=True)
test=os.getenv('CLAY_TEST')=='1'
if test:here=work
bpy.context.preferences.filepaths.temporary_directory=str(work)
bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
bpy.ops.wm.open_mainfile(filepath=str(p/'三维工程'/'归潮.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.view_layers[0].layer_collection.children['00 | Lighting'].exclude=True
s.render.threads_mode='FIXED';s.render.threads=3
s.render.use_sequencer=False;s.render.use_compositing=False
s.render.resolution_percentage=25 if test else 50
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.render.film_transparent=False
s.camera.data.dof.use_dof=False
s.display.render_aa='8' if test else '32'
s.view_settings.view_transform='AgX'
sh=s.display.shading
sh.color_type='SINGLE';sh.single_color=(.642,.676,.71)
sh.light='STUDIO'
available=[x.name for x in bpy.context.preferences.studio_lights if x.type=='STUDIO']
key=os.getenv('CLAY_LIGHT','rim.sl')
if key in available:sh.studio_light=key
print('Lighting',available,sh.studio_light,flush=True)
sh.background_type='WORLD'
s.world.color=(.025,.045,.072)
sh.show_cavity=True;sh.cavity_type='BOTH'
sh.cavity_ridge_factor=1.068;sh.cavity_valley_factor=1.341
sh.curvature_ridge_factor=1.41;sh.curvature_valley_factor=1.18
sh.show_specular_highlight=True;sh.show_shadows=False
s.display.matcap_ssao_samples=16 if test else 40
sh.show_object_outline=False
s.view_settings.exposure=float(os.getenv('CLAY_GAIN','.49'))
series={1:(14.97,.041),4:(26.88,.14),5:(36.93,.026),7:(51.34,.34),15:(88.196,.027),19:(104.24,.121),20:(107.924,.211)}
for n,(sec,distance) in series.items():
    if test and n not in (4,7,15,20):continue
    s.display.matcap_ssao_distance=distance
    s.frame_set(round(24*sec)+1)
    file=here/(os.getenv('CLAY_TAG','')+f'Clay{n:02d}.png')
    s.render.filepath=str(file)
    bpy.ops.render.render(write_still=True,use_viewport=False)
    assert file.stat().st_size>12341,file
    print('Clay',n,s.frame_current,file.stat().st_size,flush=True)
    time.sleep(1.)
