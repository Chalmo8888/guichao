"""The stranded harbour. All dimensions in metres, the floating bell is 3.37m high."""
from model import *
from PIL import Image
import functools
def textures(s):
    folder=s.folder/'三维工程'/'材质'
    def px(asset,channel):
        return np.array(Image.open(folder/(asset+'_'+channel+'.jpg')).transpose(Image.Transpose.FLIP_TOP_BOTTOM))
    def load(n,a,b,c='Rough'):
        p=px(n,c);q=px(n,'nor_gl');d=px(n,'Diffuse')
        if p.ndim==3:p=p[:,:,0]
        s.extras[a]=np.dstack([d,p])
        s.extras[b]=np.dstack([q,px(n,'AO')]) if c=='Displacement' else q
    load('mud_cracked_dry_riverbed_002','saltMap','saltNorm','Displacement')
    load('rusty_painted_metal','steelMap','steelNorm')
    a=px('rust_coarse_01','Diffuse');b=px('rusty_metal_03','Diffuse')
    s.extras['stainMap']=np.dstack([a,b[:,:,0]])
dark=mat('343332',7,.69,.73)
pale=mat('e6e1ce',6,.605,.18)
rust=mat('7e3721',7,.79,.47)
iron=mat('50463d',7,.64,.67)
steel=mat('463a30',1,.44,.68)
orange=mat('d43113',5,.39,.32)
orange2=mat('942a11',5,.49,.38)
gold=mat('ce8d43',2,.32,.89)
lens=mat('fcb93b',3,.15,.36)
light=mat('673f14',3,.24,.71)
port=lambda t,c:M() if c.sky==1 else None
def waveHeight(t):
    return .103*sin(t*1.534)+.071*sin(t*2.06+.92)
def root(t,c):
    if c.sky!=1:return None
    sea=step(97,103,t)
    a=sea*(1.-step(110,118,t)*.54)
    # Incoming crests load one side, lift the hull, then produce a damped recovery.
    def kick(crest,delay,spread):
        d=t-crest-delay
        return math.exp(-(d/spread)**2)*cos(d*4.513)
    push=kick(100.547,.126,.489)
    lateral=kick(106.311,.146,.552)
    lift=.091*push+.079*lateral
    l=max(.0,c.aux[0]-.618+waveHeight(t)*a+lift)
    pitch=.102*a*sin(t*1.86)+.071*kick(100.547,-.137,.512)-.038*push
    roll=-.029*(1.-sea)+a*(.116*cos(t*1.534)+.042*cos(t*2.641))+.058*kick(106.311,-.137,.51)-.061*lateral
    return M((a*(.098*sin(t*1.22)+.078*cos(t*1.437))-.034*lateral,l,.08*sin(t*1.81)*a+.047*push),(pitch,.013+.042*a*sin(t*1.36),roll))
# Closest points of the ellipsoidal bob and inner flare meet at 0.235114 rad.
STRIKES=(112.3125,113.7708333333,115.2708333333,118.2708333333)
def phase(t):
    return (t-STRIKES[0])*(2*pi/(STRIKES[1]-STRIKES[0])) if t<STRIKES[1] else (t-STRIKES[1])*(2*pi/1.5)
def bellm(t,c):
    m=root(t,c)
    if m is None:return
    k=step(110.97,112.116,t)*(1.-.56*step(115,121,t))
    return m@M((0,2.51,0),(.035*k*cos(t*4),0,.241*k*cos(phase(t))+.029*step(104,108,t)*sin(t*2.69)))
def impact_angle(t):
    k=step(111.22,112.24,t)*(1.-.51*step(115,121,t))
    theta=.182*k*cos(phase(t))
    for t0 in STRIKES:
        dt=abs(t-t0)
        if dt<.19:
            strength=.23511416*(1.-dt*.546)-1.16*dt*dt
            theta=theta+(strength-theta)*step(.19,.0,dt)
    return -theta
def strikerm(t,c):
    m=bellm(t,c)
    if m is None:return
    return m@M(r=(0,0,impact_angle(t)))
def buoy(s):
    b=s.group('01 | BELL 07 • welded float',root)
    b.lathe([(0,-.18),(.72,-.18),(.92,-.09),(1.044,.011),(1.061,.064),(1.063,.821),(1.049,.89),(.979,.937),(.71,1.024),(.52,1.058),(.001,1.058)],orange,142,hard=True)
    b.pole(0,.339,0,1.064,.191,pale,146)
    for y,r,w,ma in [(.121,1.062,.014,orange2),(.837,1.059,.019,orange2),(.894,1.039,.016,rust),(.967,.874,.008,orange2),(1.025,.7,.012,dark)]:
        b.ring((0,y,0),r,w,ma,128,9)
    b.pole(0,1.04,0,.606,.066,orange2,82,bevel=.013)
    b.pole(0,1.106,0,.482,.028,orange,72,bevel=.011)
    b.ring((0,1.121,0),.447,.017,rust,79,7)
    for i in range(36):
        a=i*2*pi/36
        x,z=sin(a),cos(a)
        mm=M(r=(0,a,0))
        for y in [.173,.773]:
            b.cyl((0,y,1.053),(0,y,1.074),.042,orange2,16,m=mm)
            b.cyl((0,y,1.065),(0,y,1.102),.031,iron,6,m=mm,bevel=.005)
        if i%3==0:
            b.box((0,.65,1.062),(.008,.19,.007),orange2,m=mm)
            b.box((0,.259,1.062),(.008,.159,.007),orange2,m=mm)
            b.box((0,.424,1.066),(.008,.19,.007),pale,m=mm)
    for i in range(16):
        a=i*pi/8
        b.pole(.55*sin(a),1.101,.55*cos(a),.036,.029,dark,7,bevel=.005)
    fix=M(r=(0,-.535,0))
    for z,r,h,ma in [(1.021,.208,.063,orange2),(1.072,.194,.025,iron),(1.08,.102,.081,rust)]:
        b.cyl((0,.412,z),(0,.412,z+h),r,ma,48,m=fix,bevel=.008)
    for i in range(7):
        a=i*2*pi/7;x,y=.151*sin(a),.412+.151*cos(a)
        b.cyl((x,y,1.091),(x,y,1.118),.023,steel,6,m=fix)
    b.ring((0,.412,1.193),.087,.039,iron,48,14,m=fix,rot=(0,0,pi/2))
    truss=s.group('01 | BELL 07 • stays / mounting plates',root)
    for k in range(4):
        a=pi/4+k*pi/2
        m=M(r=(0,a,0))
        for sgn in [-1,1]:
            t=sgn*.047
            truss.face([(t,.92,1.),(t,1.112,.96),(t,1.31,.788),(t,1.275,.704),(t,1.0,.681)],orange2,m)
            truss.cyl((t,1.135,.859),(1.76*t,1.135,.859),.034,iron,6,m=m)
        truss.box((0,1.091,.829),(.091,.13,.246),orange2,m=m)
        for lo,hi,diam,ma in [(1.025,2.72,.058,orange),(1.033,1.282,.079,orange2),(1.26,1.29,.084,iron),(2.45,2.7,.076,orange2),(2.47,2.498,.081,rust)]:
            def pt(y):return (0,y,.849-(y-1.02)*.342)
            truss.cyl(pt(lo),pt(hi),diam,ma,26,m=m,bevel=.005)
        if k==2:
            truss.tube([(-.066,2.63,.266),(-.078,2.16,.299),(-.06,1.56,.454),(-.08,1.31,.673),(-.07,1.04,.764)],.012,dark,9,m)
    b=s.group('01 | BELL 07 • lantern / guard',root)
    b.pole(0,2.604,0,.395,.117,orange2,76,bevel=.013)
    b.pole(0,2.714,0,.419,.032,iron,76,bevel=.009)
    b.pole(0,2.738,0,.231,.078,steel,54,bevel=.012)
    b.pole(0,2.797,0,.174,.395,lens,48,bevel=.024)
    for j in range(14):b.ring((0,2.815+j*.026,0),.177,.011,light,50,7)
    for i in range(8):
        a=2*pi*i/8+.24;x,z=sin(a),cos(a)
        b.pole(x*.379,2.727,z*.379,.017,.561,iron,10)
        b.pole(x*.379,2.731,z*.379,.031,.063,steel,10)
        b.pole(x*.205,2.78,z*.205,.011,.452,iron,9)
    for i in range(18):
        m=M(r=(0,i*pi/9,0))
        b.cyl((0,2.661,.382),(0,2.661,.411),.022,dark,6,m=m)
    for y in [2.983,3.26]:b.ring((0,y,0),.374,.017,iron,80,9)
    b.pole(0,3.186,0,.211,.041,iron,48)
    b.pole(0,3.22,0,.197,.081,orange2,48,r2=.091)
    b.ring((0,3.331,0),.051,.015,dark,26,8,rot=(pi/2,0,0))
    b.pole(0,2.469,0,.064,.141,iron,18)
    b.cyl((-.136,2.503,0),(.136,2.503,0),.041,iron,12)
    for x in [-.078,.078]:
        b.box((x,2.517,0),(.042,.22,.125),orange2)
        b.cyl((x,2.511,-.067),(x,2.511,.087),.04,steel,7)
    # Bronze trunnion, washers, a lock nut and a retaining pin over the casting.
    trunnion=mat('6f5b3a',1,.36,.747)
    for side in [-1,1]:
        for h0,h1,r,material,n in [(.095,.123,.051,iron,32),(.123,.132,.054,trunnion,32),(.126,.146,.041,steel,6),(.146,.149,.026,rust,28),(.148,.154,.021,trunnion,24)]:
            b.cyl((0,2.503,side*h0),(0,2.503,side*h1),r,material,n,bevel=.0022)
    b.cyl((-.115,2.503,.106),(.115,2.503,.106),.0091,iron,14)
    for j in range(18):
        mm=M(r=(0,2*pi*j/18.,0))
        b.pole(0,2.58,.371,.014,.044,steel,6,m=mm)
        b.pole(0,2.594,.371,.021,.012,iron,18,m=mm)
    for h in [2.632,2.702]:
        b.ring((0,h,0),.395,.003,iron,128,9)
    # Straps with small through bolts and two metal ties keeping the power cable against the frame.
    for k0 in range(4):
        m=M(r=(0,pi/4+k0*pi/2,0))
        def pc(y):return (0,y,.849-(y-1.02)*.342)
        for y in [1.212,2.514]:
            truss.cyl(pc(y),pc(y+.021),.0786,steel,38,m=m,bevel=.0021)
            gz=pc(y+.008)[2]
            for side in [-1,1]:
                truss.cyl((.072*side,y+.009,gz),(.091*side,y+.009,gz),.0125,iron,7,m=m,bevel=.001)
        if k0==2:
            for y,z in [(2.156,.299),(1.56,.454)]:
                truss.rail((-.073,y,z),(-.006,y,pc(y)[2]),.012,steel,m=m)
                truss.ring((-.073,y,z),.0126,.003,iron,22,7,m=m)
            truss.tube([(-.078,2.16,.299),(-.098,1.989,.323),(-.102,1.766,.362),(-.062,1.567,.454)],.0046,rust,8,m)
    bl=s.group('02 | VOTIVE • bell casting',bellm)
    bl.ring((0,-.051,0),.058,.024,dark,32,9,rot=(pi/2,0,0))
    bl.lathe([(.039,-.09),(.089,-.087),(.118,-.099),(.141,-.117),(.156,-.148),(.162,-.184),(.166,-.219),(.176,-.31),(.187,-.392),(.201,-.443),(.219,-.478),(.248,-.513),(.287,-.548),(.299,-.57),(.294,-.591),(.279,-.6),(.251,-.596),(.223,-.547),(.195,-.51),(.166,-.422),(.123,-.208),(.049,-.135)],gold,198)
    for r,y,w in [(.293,-.584,.012),(.212,-.462,.009),(.205,-.444,.005),(.167,-.219,.004),(.163,-.191,.007),(.131,-.112,.008)]:
        bl.ring((0,y,0),r,w,gold,100,9)
    for y0,r0 in [(-.176,.1618),(-.202,.166),(-.416,.1945),(-.429,.1976),(-.529,.267),(-.543,.282),(-.565,.2977)]:
        bl.ring((0,y0,0),r0,.00157,gold,177,8)
    ob=s.group('02 | VOTIVE • striker',strikerm)
    ob.pole(0,-.628,0,.024,.491,iron,18)
    ob.ball((0,-.57,0),(.075,.087,.075),dark,72)
    ob.pole(0,-.666,0,.032,.036,dark,10)
    ob.ring((0,-.694,0),.031,.013,gold,64,16,rot=(pi/2,0,0))
    for y in [-.633,-.658]:
        ob.ring((0,y,0),.031,.0039,trunnion,48,10)
    ob.pole(0,-.644,0,.034,.008,rust,41,bevel=.002)
    for y in [-.438,-.463]:
        ob.ring((0,y,0),.023,.004,iron,48,10)

def moor(s):
    link=Mesh()
    pts=[]
    for a in np.linspace(0,pi,24):pts.append((.077*cos(a),.079+.077*sin(a),0))
    for a in np.linspace(pi,2*pi,24):pts.append((.077*cos(a),-.079+.077*sin(a),0))
    allpoints=[]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        steps=max(1,round(np.linalg.norm(np.subtract(a,b))/.012))
        allpoints.extend([lerp(a,b,k/steps) for k in range(steps)])
    radii=[.0417+.001327*sin(43.*x+73.*y)+.0014*cos(98.*x-74.*y) for x,y,z in allpoints]
    link.tube(allpoints+[allpoints[0]],radii+[radii[0]],dark,24)
    ver,ids=link.arrays()
    ver[:,:3]+=ver[:,3:6]*(.00083*np.sin(ver[:,:3]@V(97.,131.,170.))+.0007*np.sin(ver[:,:3]@V(213.,-341.,194.)))[:,None]
    @functools.lru_cache(1)
    def path(t,c):
        m=root(t,c);start=tr(m,(-.633,.411,1.071))
        p=start.copy()
        out=[]
        for i in range(47):
            y=max(.047,p[1]-.186) if i<2 else max(.041,p[1]-.203)
            if i>2:y+=.012*sin(i*2.38)-.121*step(29,45,i)
            dxz=sqrt(max(.005,.226**2-(p[1]-y)**2))
            ang=-.777-.319*sin(i*.832+.37)-.008*i
            q=p+V(dxz*sin(ang),y-p[1],dxz*cos(ang))
            side=unit(q-p)
            b=unit(np.cross((0,1,0),side));k=np.cross(b,side)
            obj=M((p+q)*.5);obj[:3,:3]=np.array([b,side,k]).T
            out.append(obj@M(r=(0,i*pi*.5+.227*cos(i*2.61)+.286,0)))
            p=q
        return out
    for j in range(47):
        s.put('03 | CHAIN • %02d'%j,link,lambda t,c,j=j:path(t,c)[j] if c.sky==1 and (c.aux[0]<.74 or j<12) else None)
    # Flakes on the windward sides and crystal clusters rooted at the chain contact points.
    coral=s.group('06 | SALT • mooring crust',lambda t,c:M() if c.sky==1 and c.aux[0]<.35 else None)
    rng=random.Random(164318)
    pose=Cam(2,25.,22.5,26.,(0,0,1),(0,0,0),1.,sky=1,aux=(-.3,0,0,0))
    grid=path(pose.t,pose)
    geo=link.arrays()[0]
    for k,mm in enumerate(grid[:26]):
        for seed in range(22):
            row=geo[rng.randrange(len(geo))]
            p0=tr(mm,row[:3]);normal=mm[:3,:3]@row[3:6]
            if p0[1]<-.009 or normal[1]<-.12 or (p0[1]>.131 and rng.random()<.74):continue
            if rng.random()<.316 and p0[1]>.051:continue
            r=rng.uniform(.0027,.0116)
            for j in range(rng.randrange(6,17)):
                rad=r*rng.uniform(.27,1.14)
                jitter=np.array([rng.uniform(-1.6,1.6),rng.uniform(-.67,.67),rng.uniform(-1.6,1.6)])
                center=p0+r*jitter
                color=mat(rng.choice(['cfaf82','c6a072','e6c990','d6cbc4']),8,.76)
                coral.box(center,[rad*1.1,rad,rad*1.34],color,r=(rng.random(),rng.random()*3.,rng.random()))
        for p0 in [tr(mm,[.09,0,.043]),tr(mm,[-.09,.0,-.023])]:
            for j in range(18):
                r=rng.uniform(.009,.03)
                coral.box((p0[0]+rng.uniform(-.072,.072),rng.uniform(-.022,.018),p0[2]+rng.uniform(-.067,.067)),(r*1.76,r,r*.96),mat('ded1b8',8),r=(rng.random(),rng.random()*2.24,rng.random()))
def scaffolding(s):
    rng=random.Random(2535)
    g=s.group('04 | PORT • cranes & horizon',port,False)
    for j in range(19):
        x=rng.uniform(85.,189.)
        z=-rng.uniform(123.,193.)
        m=M((x,-.1,z),(0,rng.uniform(-.48,.48),rng.uniform(-.11,.11)),rng.uniform(.389,.851))
        height=rng.uniform(9.,19.)
        for side in [-1,1]:
            for k in [-1,1]:
                g.rail((3.61*side,0,2.68*k),(1.63*side,height,1.44*k),.441,dark,m)
                g.rail((3.32*side,3,2.64*k),(-1.76*side,height,1.34*k),.135,iron,m)
                g.rail((3.52*side,0,2.6*k),(3.1*side,5,2.61*k),.72,iron,m)
            g.rail((1.61*side,height,0),(0,height+6.,0),.23,steel,m)
        g.box((0,height,0),(8,.91,4),iron,m=m)
        g.box((-3.,height+1,0),(2.3,2,2.74),rust,m=m)
        g.rail((-6,height,0),(16,height+2,0),[.34,.84],dark,m)
        for x1 in [-6.,8.,16.]:g.rail((x1,height+1,0),(0,height+6.,0),.09,iron,m)
        g.rail((14,height+1.5,0),(14,4,0),.066,iron,m)
    
    dock=s.group('04 | PORT • decayed jetty',lambda t,c:M((-58,0,-66)) if c.sky==1 else None)
    for j in range(17):
        x=j*2.6
        if j in [9,10,12,13,15,16]:continue
        for z in [-1.9,1.9]:
            for q in [-1,1]:
                dock.rail((x,0,z),(x+q*2.56,1.92,z),.155,iron)
            dock.pole(x,-.19,z,.21,2.72,iron,9)
        if j<9:
            dock.cyl((x,2.31,1.07),(x,2.98,1.08),.044,iron,6)
            dock.rail((x,2.98,1.08),(x+2.61,2.98,1.08),.043,iron)
            dock.box((x+1.28,2.16,0),(2.53,.38,4.13),iron)
    # Eroded piles, cables draped over a collapsed deck, piers that stand above the first flood.
    for x,z,lean,h in [(26.1,1.45,.36,1.8),(29.2,-1.63,.111,2.06),(31.4,1.91,-.12,1.43),(34.31,1.94,.043,2.11),(35.62,-1.84,-.27,1.43),(38.02,1.66,-.12,2.327),(41.32,1.91,.395,1.99),(44.51,1.91,.613,.72)]:
        dock.cyl((x,-.31,z),(x+lean*h,h,z),.168,dark,9,r2=.114)
        dock.cyl((x+lean*(h-.176),h-.176,z),(x+lean*(h-.15),h-.15,z),.149,steel,9)
    for x1,h1,x2,h2,r in [(23.2,1.631,29.4,1.771,.957),(29.4,1.771,33.97,1.899,.431),(34.32,1.96,38,2.16,.36),(38,2.16,42.22,1.811,.926)]:
        pts=[(x1+u*(x2-x1),h1+(h2-h1)*u-r*sin(pi*u),1.93-.29*sin(pi*u)) for u in np.linspace(0,1,28)]
        dock.tube(pts,.042,iron,7)
        dock.tube([(x,y-.247,z+.13) for x,y,z in pts],.021,iron,6)
    for x,y,z,a,w in [(29.,.319,1.733,-.31,5.51),(34.,.77,1.86,.44,4.73),(39.51,1.781,1.797,-.24,3.63),(40.22,.476,.72,.211,5.17)]:
        dock.box((x,y,z),(w,.211,.341),dark,r=(.1,.2,a))
        dock.box((x,y-.251,z+.31),(w*.97,.111,.191),iron,r=(.11,.27,a))
    for j in range(36):
        a=rng.uniform(-pi,pi);r=rng.uniform(.8,4.1)
        dock.box((cos(a)*r,-.43,sin(a)*r),(1.81,2.1,1.06),dark,r=(a,a*1.31,a*.37))
def seabed(s):
    # Concentrate tessellation around the tracked hero, then fan out to the spit.
    # Continuously widening sampling intervals keep near-field salt crystals and the horizon on a single grid.
    count=954
    v=np.linspace(-1,1,count+1,dtype='f')
    x=6.2*v+2.7*v**3+7.2*v**5+32*v**9+181*v**25
    z,x=np.meshgrid(x,x,indexing='ij');p=np.stack([x,x*0,z],-1)
    ix=grididx(count+1,count+1)[:,::-1].copy()
    s.group('05 | SALT • displaced flats',lambda t,c:M() if c.sky==1 and c.aux[0]<.261 else None).add(p,ix,mat('f9e9c5',9),[0,1,0])
    g=s.group('06 | SALT • halite',lambda t,c:M() if c.sky==1 and c.aux[0]<.363 else None)
    rng=random.Random(6294)
    salt=mat('c8b093',8,.61)
    for j in range(740):
        if j<468:
            a=rng.uniform(-pi,pi);r=rng.uniform(1.04,1.143+.046*cos(9.*a))
            x,z=cos(a)*r,sin(a)*r
        else:x,z=rng.uniform(-5,5),rng.uniform(-3,5)
        size=rng.uniform(.008,.065)
        for k in range(2):
            g.box((x+rng.uniform(-size,size),rng.uniform(-.019,.028),z+rng.uniform(-size,size)),(size*1.73,size,size*.9),salt,r=(rng.random(),rng.random(),rng.random()))
    for _ in range(1428):
        x,z=rng.uniform(-4.,1.7),rng.uniform(.78,4.32)
        scale=rng.uniform(.004,.021)
        g.box((x,.006+rng.uniform(-.009,.008),z),(scale*1.3,scale,scale*1.52),salt,r=(rng.random(),rng.random(),rng.random()))
def more(s):
    textures(s);buoy(s);moor(s);scaffolding(s);seabed(s)

def wreck(h):
    # Ribbed lower keel, rust-streaked plating, forecastle and gangways
    ma=mat('3c3732',11,.61,.7);band=mat('884025',11,.72,.4)
    sections=[(-.998,.44),(-.942,.82),(-.72,1),(.55,1),(.82,.85),(.98,.38),(1,.012)]
    for (x0,w0),(x1,w1) in zip(sections,sections[1:]):
        for side in [-1,1]:
            def pt(x,w,hg):
                return (x*(11+hg*.26),hg*3.5+.69*abs(x)**5-.17,side*(w*(1.6+.93*hg)+.013))
            h.face([pt(x0,w0,0),pt(x1,w1,0),pt(x1,w1,-.517),pt(x0,w0,-.517)],band)
            for y in [.017,.201,.434,.652,.806,.895]:
                h.rail(pt(x0,w0,y),pt(x1,w1,y),.036,ma)
            for k in range(round((x1-x0)*12)+1):
                u=k/max(1,round((x1-x0)*12))
                x=x0*(1-u)+x1*u;w=w0*(1-u)+w1*u
                for y in [.0,.44]:
                    h.rail(pt(x,w,y),pt(x,w,y+.442),.027,ma)
                if x0>=.55:
                    p=pt(x,w,1)
                    h.rail(p,np.add(p,(0,.51,0)),.031,iron)
                    if k>0:
                        for v in [.21,.5]:h.rail(np.add(p,(0,v,0)),np.add(l,(0,v,0)),.026,iron)
                    l=p
    rng=random.Random(68)
    for j in range(12):
        x=rng.uniform(-7.3,6.)
        h.box((x,3.98,-.51),(rng.uniform(.17,.61),rng.uniform(.31,1.24),rng.uniform(.28,1.46)),rng.choice([rust,iron,ma]))
    for j in range(8):
        x=rng.uniform(-7.5,-4.4)
        h.pole(x,6.46,rng.uniform(-1.9,1.9),.014,rng.uniform(.36,1.56),iron,6)
    for x in [.3,4.55]:
        for z in [-1.96,1.96]:
            h.pole(x,3.28,z,.111,2.16,iron,8)
            h.rail((x,4.61,z),(x,5.41,0),.061,iron)
        h.box((x,5.51,0),(.24,.19,4.3),ma)
    h.box((-6.7,6.81,0),(1.57,.62,1.89),ma)
    h.pole(-6.56,7.05,0,.041,1.88,iron,8)
    h.box((-6.58,8.89,0),(.11,.09,1.96),iron)
