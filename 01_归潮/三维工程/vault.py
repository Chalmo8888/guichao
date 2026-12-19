"""Orbital tide vault. Local down is -Z, toward the ring's primary."""
from model import *
from scipy.spatial import ConvexHull
steel=mat('414d5e',20,.341,.723)
alloy=mat('778088',20,.368,.749)
tile=mat('b4b4ad',21,.486,.356)
dark=mat('151c2a',20,.353,.664)
clay=mat('ac4621',21,.42,.532)
gold=mat('da8d30',20,.273,.86)
beacon=mat('ff7134',22,.21,.05)
cold=mat('8ce5ff',22,.191,.088)
glyph=mat('bec3be',23,.418,.572)
rotZ=lambda a:M(r=(0,0,a))
visible=lambda t,c:M() if c.sky==2 else None
def collar(o,r,z,w,d,ma,n=130,arc=(0,2*pi)):
    f=.021
    o.lathe([(r-w,z-d),(r+w-f,z-d),(r+w,z-d+f),(r+w,z+d-f),(r+w-f,z+d),(r-w+f,z+d),(r-w,z+d-f),(r-w,z-d),(r+w,z-d)],ma,n,M(r=(pi/2,0,0)),arc=arc,hard=True)
def vault(s):
    rng=random.Random(511)
    frame=s.group('07 | VAULT • induction toroid',visible)
    collar(frame,3.614,-.419,.664,.196,dark)
    collar(frame,3.67,-.216,.413,.073,steel)
    collar(frame,3.01,-.31,.119,.601,alloy)
    collar(frame,4.401,-.27,.083,.498,alloy)
    for radius,height,w,ma in [(2.934,.312,.032,gold),(2.937,-.7,.061,steel),(2.99,.311,.031,beacon),(3.116,.29,.036,steel),(3.182,.167,.021,cold),(4.41,.234,.034,dark),(4.551,.161,.047,steel),(4.47,-.611,.056,dark),(4.73,-.15,.041,alloy)]:
        frame.ring((0,0,height),radius,w,ma,142,8,rot=(pi/2,0,0))
    # Deliberately asymmetric access panels, fasteners and cooling bridges
    for j in range(96):
        a=j*2*pi/96
        m=rotZ(a)
        ma=rng.choice([steel,alloy,dark,steel])
        h=rng.uniform(.13,.37)
        frame.box((0,4.061,.009),(.228,.617,.54),ma,m=m)
        frame.box((0,4.57,-.16),(.134,.427,.401),dark,m=m)
        frame.box((0,4.181,.221),(.202,.286,h),steel,m=m)
        if j%3:
            frame.box((0,4.182,.294+h*.5),(.17,.158,.032),ma,m=m)
        if j%4!=0:
            frame.box((0,4.32,.349),(.115,.034,.033),beacon if j%2==0 else cold,m=m)
        frame.box((0,3.148,.085),(.171,.132,.172),ma,m=m)
        for k in [-1,1]:
            frame.rail((0,4.35,.182),(k*.071,4.76,-.12),.042,alloy,m)
            frame.box((k*.064,4.106,.324+h*.5),(.032,.154,.051),dark,m=m)
        if j%8!=0:
            frame.box((0,3.616,.067),(.213,.763,.421),dark,m=m)
            for k in range(5):
                frame.box((0,3.334+.097*k,.29),(.174,.036,.142),ma,m=m)
    # Radial magnetic tracks
    spar=Mesh()
    spar.box((0,6.,-.22),(.47,4.12,.492),dark)
    for side in [-1,1]:
        spar.rail((side*.822,4.09,-.18),(side*.151,8.431,-.11),.081,steel)
        spar.rail((side*.728,4.1,-.36),(side*.109,8.051,-.47),.049,alloy)
        spar.rail((side*.84,4.2,.037),(side*.132,8.417,.277),.041,alloy)
        spar.box((side*.424,5.84,-.22),(.248,3.16,.397),steel)
        spar.box((side*.464,5.04,.018),(.201,.81,.102),clay)
        spar.cyl((side*.126,7.04,-.091),(side*.173,10.3,-.606),.022,alloy,8)
        for i in range(14):
            h=4.62+i*.214
            spar.rail((side*.581,h,-.042),(.24*side,h+.194,-.016),.039,alloy)
            spar.box((side*.458,h,.114),(.22,.066,.051),dark)
    for k in range(7):
        y=4.44+.431*k
        spar.box((0,y,.076),(.342,.39,.121),tile if k in [0,4] else steel)
        spar.box((0,y+.14,.157),(.284,.034,.027),dark)
        for x in [-.19,.19]:spar.box((x,y,.136),(.031,.213,.018),beacon if k==4 else alloy)
    spar.box((0,7.96,.137),(.311,.352,.322),dark)
    spar.pole(0,7.92,.14,.113,.704,steel,12,r2=.042)
    spar.pole(0,8.6,.14,.041,1.18,alloy,7,r2=.021)
    spar.ball((0,9.799,.14),.056,cold,10)
    for k in range(8):s.put('07 | VAULT • radiator %02d'%k,spar,lambda t,c,k=k:rotZ(k*pi/4+.18) if c.sky==2 else None)
    rotor=s.group('07 | VAULT • counter bearing',lambda t,c:rotZ(.25*step(49,59,t)) if c.sky==2 else None)
    for j in range(28):
        a=j*2*pi/28
        ma=tile if j%7 else clay
        m=rotZ(a)
        rotor.box((0,4.87,-.177),(.776,.24,.252),dark,m=m)
        rotor.box((0,4.877,-.032),(.635,.19,.102),ma,m=m)
        rotor.box((-.356,4.873,-.022),(.032,.206,.061),alloy,m=m)
        rotor.box((.07,4.831,.029),(.41,.031,.042),dark,m=m)
        if j%2:rotor.box((.079,4.87,.042),(.331,.034,.055),cold,m=m)
    collar(rotor,4.821,-.337,.073,.071,steel)
    # Gripping arms with engraved registration mark
    arm=Mesh()
    arm.box((0,2.562,.026),(.827,1.69,.484),dark)
    arm.box((0,2.74,.346),(.776,1.127,.231),steel)
    arm.box((0,2.731,.49),(.664,.978,.057),tile)
    arm.box((0,2.884,.525),(.572,.544,.027),glyph)
    arm.box((0,2.432,.54),(.527,.221,.042),dark)
    for j in range(5):arm.box((0,2.357+j*.037,.57),(.496,.018,.019),steel)
    for x in [-.32,.32]:
        for y in [2.312,2.597,2.957,3.131]:
            arm.cyl((x,y,.497),(x,y,.548),.022,dark,6)
        arm.rail((x,3.15,.64),(x,3.15,.507),.022,dark)
    # Recessed dial, guide plates and calibrated adjustment slots.
    for side in [-1,1]:
        x=side*.272
        arm.rail((x,2.633,.537),(x,3.138,.537),(.0036,.0056),steel)
        arm.rail((-.272,2.884+side*.251,.538),(.271,2.884+side*.251,.538),.0041,steel)
        for y in [2.657,3.111]:
            arm.cyl((side*.248,y,.535),(side*.248,y,.544),.0101,steel,22,bevel=.0017)
            arm.cyl((side*.248,y,.543),(side*.248,y,.545),.00561,dark,6)
        arm.rail((.321*side,2.279,.512),(.321*side,3.173,.512),(.016,.043),alloy)
        for y in [2.312,2.597,2.957,3.131]:
            arm.cyl((side*.32,y,.519),(side*.32,y,.532),.0331,steel,28,bevel=.0031)
            arm.cyl((side*.32,y,.527),(side*.32,y,.55),.0213,alloy,6,bevel=.0027)
            arm.cyl((side*.32,y,.55),(side*.32,y,.552),.011,dark,6)
        for j in range(17):
            y=2.781+j*.0109
            wide=.0193 if j%4==0 else .0081
            arm.box((side*(.264-wide*.5),y,.5385),(wide,.0023,.0011),dark)
        for j in range(9):
            x1=side*(.147+j*.0121)
            arm.box((x1,2.574,.52),(.005,.035,.007),steel if j>1 else clay)
    for x in [-.421,.421]:
        arm.pole(x,1.233,0,.086,2.54,alloy,18)
        arm.pole(x,1.442,0,.119,.411,clay,18)
        arm.pole(x,1.796,0,.141,.233,tile,18)
        arm.pole(x,1.923,0,.146,.033,dark,18)
        arm.pole(x,2.17,0,.142,1.036,dark,18)
        arm.pole(x,2.447,0,.154,.633,steel,18)
        for j in range(5):
            arm.pole(x,3.177+j*.076,0,.128,.042,steel,14)
        arm.pole(x*.961,1.664,.21,.028,1.74,gold,12)
        arm.pole(x*.986,1.748,.264,.023,1.44,dark,12)
        arm.tube([(x*.86,2.064,.412),(x,1.97,.381),(x,1.432,.413),(x*.716,1.28,.227)],.027,alloy)
    arm.box((0,1.42,0),(.76,.34,.552),steel)
    arm.box((0,1.364,.316),(.74,.399,.13),clay)
    arm.box((0,1.243,.406),(.756,.071,.055),dark)
    for j in range(11):
        arm.box(((j-5)*.056,1.426,.389),(.026,.163,.031),beacon)
    for j in range(5):
        arm.box(((j-2)*.126,1.216,-.031),(.072,.15,.49),dark)
    for j in range(12):
        s.put('08 | RELEASE • arm %02d'%j,arm,lambda t,c,j=j:rotZ(j*pi/6-.021-.11*step(48,54,t))@M((0,1.687*step(55.17+j*.131,57.795+j*.168,t),0)) if c.sky==2 else None)
    for k in range(7):
        m=M((-20.-k*19.,-1.413*k,-9.-12*k),(.05,.07*k,-.069*k))
        s.put('07 | REMOTE • vault %02d'%k,frame,lambda t,c,m=m:m if c.sky==2 else None,False)
    field(s)
    fragments(s)

def centre(t):
    return V(0,-7.34*step(59.18,62.88,t)**2,-.13-12.4*step(57.,63.,t)**2)
def fragments(s):
    # A few real shards tumble independently off the central ice as the retaining jaws open.
    rng=random.Random(123917)
    meshes=[rock(740+j*77,18+j) for j in range(8)]
    for j in range(92):
        a=rng.uniform(.0,2*pi);u=rng.uniform(-.77,.65);r=sqrt(1-u*u)
        normal=V(r*sin(a),r*cos(a),u)
        birth=rng.uniform(57.457,59.172)
        speed=rng.uniform(.227,1.437)
        size=rng.uniform(.008,.0415)
        axis=V(rng.uniform(-2.,2.),rng.uniform(-2.,2.),rng.uniform(-2.,2.))
        def drift(t,c,normal=normal,birth=birth,size=size,speed=speed,j=j,axis=axis):
            age=t-birth
            if c.shot!=7 or age<.0:return
            rad=.63+speed*age
            center=lerp(centre(t),centre(birth),.211+.673*step(.0,3.97,age))
            pp=center+normal*rad
            scale=size*step(.0,.226,age)
            if scale<.00013 or np.linalg.norm(pp-c.eye)<.145:return None
            return M(pp,axis*age,(scale,.56*scale,scale*1.81))
        s.put('10 | FROST • shard %02d'%j,meshes[j%8],drift)
def rock(seed,n):
    rng=np.random.default_rng(seed)
    hullpts=unit(rng.normal(size=(n,3)))*rng.uniform(.64,1.18,size=(n,1))
    obj=Mesh()
    hull=ConvexHull(hullpts)
    p=hullpts[hull.simplices]
    for j in range(3 if n>70 else 1):
        x,y,z=p.transpose(1,0,2)
        a=(x+y)*.5;b=(y+z)*.5;c=(x+z)*.5
        p=np.concatenate([np.stack(v,axis=1) for v in [(x,a,c),(a,y,b),(b,z,c),(a,b,c)]])
    p=p.reshape(-1,3)
    phases=rng.uniform(-2,2,(6,))
    steps=p@rng.uniform(-1,1,(3,6))
    freq=np.array([4.2,6.1,9.66,14.1,18.7,27.38])
    fold=np.sum(np.abs(np.cos(steps*freq+phases))*[.171,.166,.08,.062,.047,.024],axis=1)
    x,y,z=p.T
    fault=np.abs(x+.26*y+.372*z+.26)
    dip=np.exp(-fault*7.)*.151
    shift=1.263-fold-dip
    if n<70:shift=(shift-.88)*.66+.846
    p=p*shift[:,None]
    tri=p.reshape(-1,3,3)
    f=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    f*=np.sign((f*tri[:,0]).sum(1))[:,None]
    normals=unit(.74*np.repeat(f,3,axis=0)+.26*unit(p))
    obj.add(p,np.arange(len(p)),mat('64a9e3',4,.13,.5),normals)
    return obj
def field(s):
    rand=np.random.default_rng(361)
    pieces=[rock(113+i,rand.integers(15,48)) for i in range(19)]
    dust=s.group('09 | SHELF • floating bergs',lambda t,c:M((-.121*(t-50.),.115*sin(t*.19),.137*(t-50.))) if c.sky==2 else None,False)
    for k in range(2381):
        x,z=rand.uniform(-84,56),rand.uniform(-72,8)
        y=rand.normal(0,2.36)
        # A far sheet with a clear cylindrical channel around the lock
        if z>-9 and x>-27:continue
        if z>-14 and abs(x)<7:continue
        radius=.017+1.486*rand.random()**5
        r=radius*np.array([1.,rand.uniform(.326,1.13),rand.uniform(.72,1.92)])
        dust.merge(pieces[k%19],M((x,y,z),rand.uniform(0,2*pi,size=3),r))
    near=s.group('09 | SHELF • drifting slabs',lambda t,c:M((.136*(t-50),0.,-.281*(t-50))) if c.sky==2 else None)
    for k in range(234):
        x,z=rand.uniform(-27,24),rand.uniform(-8,11)
        y=rand.uniform(-6,5)
        if x*x+y*y<36 or (x<-5 and z>-3.2 and abs(y)<3.2):continue
        r=rand.uniform(.09,.71)**2
        near.merge(pieces[k%19],M((x,y,z),rand.uniform(0,2*pi,size=3),[r,r*1.37,r*.727]))
    chips=rock(371,143)
    s.put('10 | ICE • first water',chips,lambda t,c:M(centre(t),(.15*t,-.129*t,.016*t),(.95,1.026,1.062)) if c.sky==2 else M((0,0,0),(t*.481,t*.642,t*.36),(1.021-.926*c.u)) if c.shot==10 else None)
    for j,p in enumerate([(-18.6,2.43,6.47),(-15.77,2.363,3.63),(-9.3,-1.896,3.),(-11.31,2.917,.87),(-8.17,.52,-7.18),(-6.1,-.861,3.66),(-4.6,2.62,4.6),(-7.88,-1.741,5.84)]):
        k=.992 if j<4 else .896
        s.put('10 | ICE • fragment %02d'%j,rock(j*397+1,87),lambda t,c,j=j,p=p,k=k:M(p,(t*.146+j*.1,t*.085,t*-.021),(k*(.76+.227*sin(j*3.)),k*.67,k*1.14)) if c.sky==2 else None)
