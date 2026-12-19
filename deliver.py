"""Create a smaller high-definition copy, preserving the master sound and subtitles."""
from studio import *
from sound import credit
def hd(i=1):
    from cinema import nice
    nice()
    p=folder(i)
    src=next(p.glob('*4K.mp4'))
    orig=next(p.glob('*ProRes*.mov'))
    output=p/(p.name[3:]+' · HD.mp4');tmp=p/'工作区'/'HD.partial.mp4'
    cmd=[FF,'-v','error','-y','-filter_threads','3','-threads','3','-i',str(orig),'-i',str(src),'-map','0:v:0','-map','1:a:0','-map','1:s','-vf','zscale=width=1920:height=816:filter=spline36:dither=error_diffusion,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:v','libx264','-threads','6','-preset','slow','-crf','16','-g','48','-profile:v','high','-level:v','4.0','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-c:a','copy','-c:s','copy','-metadata','comment='+credit(),'-movflags','+faststart',str(tmp)]
    subprocess.run(cmd,check=True)
    from subtitle_tracks import selectable
    selectable(tmp)
    tmp.replace(output)
    print(output,output.stat().st_size,flush=True)
if __name__=='__main__':hd()
