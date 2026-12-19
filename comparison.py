"""Shoot both states of the same port from a locked camera, for the offline programme."""
from screen import *
from pace import slot
def plates(test=False):
    nice()
    f=load(1)
    base=f.camera
    def camera(t):
        c=base(t)
        c.eye=V(-1.31,2.31,7.59)
        c.target=V(-1.786,2.221,0.)
        c.roll=0.;c.lens=1.201
        c.aperture=.024;c.focus=np.linalg.norm(c.eye-V(0.,2.,0.))
        return c
    f.camera=camera
    w,h=(960,408) if test else (3840,1632)
    slot()
    ren=Renderer(f,w,h,3)
    for label,t in (('潮前',27.81),('潮后',118.69)):
        slot()
        if test:ren.image(t,7).save(f.folder/'工作区'/(label+'.png'))
        else:
            data=ren.frame(t,24,wide=True)
            folder=f.folder/'剧照'
            path=folder/('同机位 · '+label+'.png')
            savehdr(data,w,h,path)
            im=Image.fromarray((np.frombuffer(data,dtype='<u2').reshape(h,w,4)[::-1,:,:3]>>8).astype('u1'))
            im.thumbnail((2560,1088),Image.Resampling.LANCZOS)
            (folder/'索引').mkdir(exist_ok=True,parents=True)
            im.save(folder/'索引'/(label+'.jpg'),quality=96,subsampling=0)
        print(label,flush=True)
        time.sleep(3.)
if __name__=='__main__':plates('--proof' in sys.argv)
