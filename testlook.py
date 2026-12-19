"""Small Cycles renders to check the packed, editable surfaces."""
import bpy,sys,os,math
from pathlib import Path
here=Path(__file__).resolve().parent
project=next(here.glob('01_*'))
work=project/'工作区'
path=(work/'试灯.blend') if os.environ.get('LOOK_TEST') else project/'三维工程'/'归潮.blend'
bpy.context.preferences.filepaths.temporary_directory=str(work)
bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=int(os.environ.get('QUALITY','8'))
scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED';scene.render.threads=3
scene.render.resolution_percentage=int(os.environ.get('PERCENT','21'))
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.use_sequencer=False
print('Packed maps',[(im.name,im.size[0]) for im in bpy.data.images if im.packed_file])
for time in [float(n) for n in sys.argv[sys.argv.index('--')+2:]]:
    scene.frame_set(round(time*24)+1)
    name='Cycles'+os.getenv('LOOK_TAG','')+str(round(time*24))
    file=work/(name+'.png')
    scene.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    print('Rendered',time,file,file.stat().st_size,flush=True)
