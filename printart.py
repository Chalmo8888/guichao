"""Rephotograph the harbour on vertical and flat camera gates. Originals are rendered, not cropped."""
import studio
from screen import *
from PIL import Image
from math import sin,cos,pi
# Vary dolly distance, eye height and the amount of visible salt foreground.
angles=[
 ((-.51,.611,4.14),(-.523,2.24,.0),.54),
 ((-.86,.762,4.84),(-.61,2.47,.0),.627),
 ((-.17,.511,3.85),(-.426,2.46,.0),.504),
 ((-.65,.955,4.13),(-.38,2.31,.0),.591),
 ((-.45,.734,4.66),(-.88,2.63,.0),.61),
 ((-.72,1.36,4.36),(-.744,2.131,.0),.661),
 ((.534,.613,4.02),(-.717,2.261,.0),.52),
 ((.719,.38,3.81),(-.616,2.288,.0),.548),
 ((.18,.54,4.07),(-.684,2.416,.0),.556),
 ((.63,1.122,4.71),(-.753,2.025,.0),.612),
 ((.321,.551,3.756),(-.521,2.183,.0),.435)]
flat=[
 ((-1.1,.957,5.484),(-1.684,1.819,.0),1.04),
 ((-.901,.621,4.562),(-1.431,1.64,.0),.914),
 ((-.953,1.166,5.2),(-1.493,1.73,.0),1.126),
 ((-.901,.621,4.562),(-1.431,2.063,.0),.905),
 ((-.831,.542,4.598),(-1.618,2.204,.0),.871),
 ((-1.112,.891,5.622),(-1.78,2.512,.0),1.01),
 ((-1.368,.664,5.103),(-1.777,2.04,.0),.88)]
mask=studio.caption
def lettering(size,lines):
    # Warm title plate. The tiny emblem repeats the one chased around the bell.
    w,h=size
    x=.5 if w<h else .282
    from tide_mark import draw
    from PIL import ImageChops
    if w<h:
        line=mask(size,[('海走了一万年，铃还在等。',.927,.0161,.0054,'STZHONGS.TTF')]).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        im=ImageChops.lighter(line,draw(size,h*.094,(x,.171)))
    else:
        im=draw(size,h*.142,(x,.169))
    if w<h:
        d=ImageDraw.Draw(im)
        def coords(x,y):return round(w*.5+x*h*.016),round(h*(.063+y*.016))
        lw=max(1,round(.00095*h))
        d.ellipse([coords(-1,-1),coords(1,1)],outline=255,width=lw)
        d.arc([coords(-.36,-.54),coords(.36,.18)],start=20,end=160,fill=0,width=lw)
        d.arc([coords(-.36,-.54),coords(.36,.18)],start=136,end=405,fill=255,width=lw)
        for off in [.19,.41]:
            pts=[coords(a,off-.076*sin(7.4*a)) for a in np.linspace(-.66,.66,96)]
            d.line(pts,fill=255,width=lw)
    return im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def artgate(f,wide,proof,choice):
    selects=flat if wide else angles
    w,h=((1152,648) if wide else (540,810)) if proof else ((3840,2160) if wide else (2400,3600))
    name='横版' if wide else '竖版'
    camera0=f.camera
    studio.caption=lettering
    f.envelope=lambda t:(1.,1.,(1.,.931,.79))
    ren=Renderer(f,w,h,3)
    for i in (range(choice,len(selects)) if proof else [choice]):
        def camera(t):
            c=camera0(t)
            eye,g,l=selects[i]
            c.eye=V(*eye);c.target=V(*g);c.lens=l;c.roll=0.
            c.focus=np.linalg.norm(c.eye-V(0.,1.47,0.))
            c.aperture=.049;c.expose=.921;c.bloom=.145
            c.grade=V(1.07,.973,.989)
            return c
        from pace import slot
        slot()
        f.camera=camera
        t=27.068
        if proof:
            time.sleep(1.64)
            slot()
            ren.image(t,8).save(f.folder/'样片'/(name+str(i)+'.jpg'),quality=95,subsampling=0)
            print(name,i,flush=True)
        else:
            (f.folder/'剧照/索引').mkdir(parents=True,exist_ok=True)
            file=f.folder/'剧照'/('归潮 · '+name+'海报.png')
            data=ren.frame(t,36,wide=True)
            savehdr(data,w,h,file)
            im=Image.fromarray((np.frombuffer(data,dtype='<u2').reshape(h,w,4)[::-1,:,:3]>>8).astype('u1'))
            im.thumbnail((1600,1450),Image.Resampling.LANCZOS)
            im.save(f.folder/'剧照/索引'/(name+'海报.jpg'),quality=96,subsampling=0)
            print(file.name,file.stat().st_size)
    f.camera=camera0
if __name__=='__main__':
    nice()
    a=argparse.ArgumentParser()
    a.add_argument('--wide',action='store_true')
    a.add_argument('--proof',action='store_true')
    a.add_argument('--choice',type=int)
    opt=a.parse_args()
    selected=(0 if opt.proof else (6 if opt.wide else 9)) if opt.choice is None else opt.choice
    artgate(load(1),opt.wide,opt.proof,selected)
