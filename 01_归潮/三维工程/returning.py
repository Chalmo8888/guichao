"""Camera blocking after the first drop."""
from model import *
from port import root,bellm,strikerm
def returning(sub,t,u,cam,L,aux,sun):
    level,storm,downpour,lightup=aux
    dummy=Cam(13,t,t-.01,t+.01,(0,0,3),(0,0,0),1,sky=1,aux=aux)
    floater=root(t,dummy)
    pivot=tr(floater,[0,1.41,0])
    bell=tr(bellm(t,dummy),[0,-.39,0])
    g=pivot
    d=level
    r=0;ap=.06;ex=1.06-.137*lightup;bloom=.157
    focus=None
    span=5.4;target=(0,1.7,0)
    if sub==16:
        eye=L([-2.41,.258,3.23],[-1.476,.37,2.76])
        g=L([-1.921,.036,2.411],[-.53,.38,.963])
        ap=.826;l=1.732;focus=.937+.934*step(91.04,94.116,t);r=L(.037,-.031)
    if sub==17:
        eye=L([-32.1,1.8,-35.177],[-37.13,.837,-44.02])
        g=L([-46.51,7.31,-66.],[-49.43,6.74,-66.])
        ap=.039;l=1.231;r=L(-.049,.028)
        span=26.14;target=(-52,5,-65)
        bloom=.209
    if sub==18:
        eye=L([-6.27,4.17,7.93],[-2.318,1.83,3.379])
        g=L([.561,1.33,-1.151],[-.323,1.724,.31])
        eye+=V(0,.061*sin(t*3.33),0)
        l=L(1.411,1.17);r=L(.079,-.016)+.023*sin(t*2.61);ap=.072
    if sub==19:
        eye=L([-1.932,.286,2.33],[-.337,.26,2.138])
        g=L([-.295,1.616,.584],[-.544,1.471,.457])
        l=1.116;r=L(-.103,.157);ap=.089;ex=1.19
    if sub==20:
        eye=L([1.521,d+.43,4.963],[-.241,d+.766,4.39])
        eye+=V(.16*sin(t*1.99),.144*sin(t*3.1),0)
        g=L([-.443,d+1.411,0.],[-.371,d+1.12,0.])
        l=1.133;r=.051*sin(t*2.114);ap=.11
    if sub==21:
        eye=L([-.881,2.755,3.198],[-.249,3.14,2.064])
        g=L([-.74,3.09,.25],[-.279,3.045,.026])
        g=lerp(g,bell+V(-.116,-.117,0),.36+.513*u)
        l=1.722+.167*u;r=L(.034,.001);ap=.78
        focus=np.linalg.norm(bell-eye)
    if sub==22:
        eye=L([.073,2.369,.967],[.378,3.21,1.762])+V(.017,.084*sin(t*1.539),0)
        g=bell*.87+V(-.19,3.156,0)*.13+V(-.031,-.138,.012)*(1.-step(112.45,113.96,t))
        l=L(1.384,1.527);r=L(-.036,.027);ap=1.086
        focus=np.linalg.norm(bell-eye)-.119
    if sub==23:
        eye=L([-.76,2.187,5.26],[-1.6,3.421,9.73])
        g=L([-1.37,2.8,.0],[-1.86,2.99,0])
        l=L(1.29,1.27);r=L(-.017,.006);ap=.076
    if sub in [21,22]:
        clapper=tr(strikerm(t,dummy),[0.,-.57,.072])
        hallmark=tr(bellm(t,dummy),[0.,-.313,.176])
        aim=lerp(clapper,hallmark,step(112.675,114.229,t))
        focus=np.dot(unit(g-eye),aim-eye)
    return cam(eye,g,l,r,focus=focus,sky=1,near=.008,sun=sun,span=span,sunlook=target,aux=aux,aperture=ap,bloom=bloom,far=460.,expose=ex,grade=(1.013,.997,1.018))


def electric(st):
    rng=random.Random(4152)
    light=st.group('FX | SKY • forked discharge',lambda t,c:M() if c.shot==13 and 94.25<t<95.231 else None,False)
    def arc(a,b,r,depth):
        pts=[a,b]
        for i in range(8 if depth==3 else (6 if depth==2 else 5)):
            ps=[a]
            for x,y in zip(pts,pts[1:]):
                sc=.183*np.linalg.norm(y-x)
                ps.append((x+y)*.5+V(rng.gauss(0,sc),rng.gauss(0,.59*sc),rng.gauss(0,.77*sc)))
                ps.append(y)
            pts=ps
        light.tube(pts,r,mat('8cbeff',32,depth/3.,rng.uniform(.12,.61)),6)
        if depth>0:
            for i in range([0,2,3,6][depth]):
                idx=rng.randrange(1,len(pts)-2)
                x=pts[idx]
                length=(x[1]-b[1])*.56
                dest=x+length*V(rng.choice([-1,1])*rng.uniform(.24,1.6),-rng.uniform(.19,1.04),.83*rng.gauss(.0,.84))
                arc(x,dest,r*rng.uniform(.366,.628),depth-1)
    arc(V(-34.,79,-174),V(-42.,.311,-154.),.134,3)


    # Weathering revealed on the return to the beacon. Visible from ground level.
    galvanized=mat('6c5e4f',1,.56,.63);chain=mat('393b37',1,.59,.71)
    brick=mat('a84e36',1,.58,.61);rope=mat('8f755f',1,.69,.141)
    life=mat('c79c73',1,.64,.3)
    head=st.group('04 | PORT • lantern gallery',lambda t,c:M((-56.,-.07,-66.),(0,0,-.054)) if c.sky==1 else None)
    for j in range(26):
        a=2*pi*j/26
        m=M(r=(0,a,0))
        head.cyl((.0,10.975,1.647),(.0,11.846,1.647),.021,galvanized,8,m=m)
        head.rail((0,9.677,1.117),(0,10.986,1.667),.073,galvanized,m)
        if j%2==0:head.rail((0,10.946,1.63),(.367,11.754,1.63),.021,brick,m)
    for y in [10.8,11.,11.39,11.827]:head.ring((0,y,0),1.648,.041 if y>11 else .081,galvanized,64,7)
    head.ring((0,12.73,0),1.533,.119,galvanized,64,8)
    head.pole(0,13.56,0,.134,.313,galvanized,8)
    head.rail((-.73,14.443,.0),(.73,14.443,.0),.048,galvanized)
    for a in [-1.64,.04,1.338]:
        head.tube([(cos(a)*1.62*s,14.464-2.836*s-.34*sin(pi*s),sin(a)*1.62*s) for s in np.linspace(0.,1.,13)],.013,galvanized,6)
    for k in range(40):
        a=k*.145-.38
        rr=2.014-k*.0153
        y=1.887+.225*k
        matx=M(r=(0,a,0))
        head.box((0,y,rr),(.362,.071,.97),galvanized,m=matx)
        head.rail((0,y,rr+.421),(0,y+1.047,rr+.421),.026,galvanized,matx)
        for h in [0.,.547,1.04]:
            head.rail((0,y+h,rr+.421),((rr+.414)*sin(.145),y+h+.225,(rr+.409)*cos(.145)),.022 if h else .065,chain,matx)
    head.box((0,3.014,1.436),(1.181,2.24,.346),brick)
    head.box((0,3.06,1.557),(.978,2.011,.311),chain)
    for k in range(7):
        a=.08+k*.37
        head.ring((0.,3.73+k*.964,0.),1.413-.062*k,.044,brick,64,7)
    dock=st.group('04 | PORT • gangway / hawser',lambda t,c:M((-58,0,-66)) if c.sky==1 else None)
    for k in range(9):
        x=k*2.6
        for z in [-1.95,2.067]:
            dock.rail((x,2.1,z),(x+2.71,2.1,z),(.26,.141),chain)
            dock.rail((x,1.771,z),(x+2.71,1.771,z),.091,brick)
            for s1 in [-1,1]:
                dock.rail((x+1.27,1.913,z),(x+1.26+s1*1.041,.616,z),.081,galvanized)
            dock.pole(x,2.188,z,.051,1.116,galvanized,7)
            dock.pole(x+.01,1.61,z,.217,.11,brick,9)
            dock.tube([(x+t,3.273-.334*sin(pi*t/2.6),z) for t in np.linspace(.0,2.6,17)],.019,rope,6)
            dock.tube([(x+t,2.866-.34*sin(pi*t/2.6),z) for t in np.linspace(.0,2.6,17)],.016,rope,6)
            if k%3==1:
                dock.ring((x+.577,2.72,z+.076),.317,.09,brick,36,8,rot=(pi/2,0,0))
                dock.rail((x+.577,2.41,z+.176),(x+.577,2.963,z+.176),.027,life)
    for k in [0,3,6,9]:
        x=2.58*k
        z=1.77
        dock.pole(x,2.19,z,.073,2.573,chain,9)
        dock.box((x,4.797,z),(.319,.493,.31),mat('e48e36',3,.24,.8))
        for y in [4.551,5.049]:
            dock.box((x,y,z),(.47,.067,.47),chain)
        if k<9:
            dock.tube([(x+t*7.74,4.45-.82*sin(pi*t),z) for t in np.linspace(0,1,31)],.026,chain,7)
    for k in range(14):
        x=23.2+rng.uniform(.09,7.1)
        yy=rng.uniform(.1,1.36)
        dock.box((x,yy,2.12+rng.uniform(-.6,.84)),(rng.uniform(.74,5.11),rng.uniform(.091,.36),.226),rng.choice([chain,galvanized,brick]),r=(rng.uniform(-.41,.84),rng.uniform(-.41,.64),rng.uniform(-1.31,.64)))


def dew(st):
    # Beads lying on the curved casting. Movie scale is one metre per unit.
    from port import STRIKES
    rng=random.Random(19183)
    surface=mat('bdd8ed',33,.05,.2)
    m=st.group('FX | AFTERGLOW • beads on the bell',lambda t,c:bellm(t,c) if c.sky==1 and t>105. else None,False)
    h=[.141,.156,.162,.166,.176,.187,.201,.219,.248,.287,.299,.294]
    profile=[.117,.148,.184,.219,.31,.392,.443,.478,.513,.548,.57,.591]
    def bead(a,d,s,y=1.38):
        r=np.interp(d,profile,h)+.21*s
        m.ball((sin(a)*r,-d,cos(a)*r),(s,s*y,s),surface,10)
    for i in range(196):
        a=rng.uniform(-2.26,2.26)
        h0=rng.uniform(.174,.587)
        if abs(a)<.337 and .24<h0<.39:continue
        size=rng.uniform(.00074,.00311)
        bead(a,h0,size,rng.uniform(1.,1.67))
        if i<16:
            for j in range(rng.randint(4,16)):
                bead(a+rng.uniform(-.005,.005),h0-.00294*j,.0011+rng.random()*.00061,1.26)
    for j in range(55):
        a=rng.uniform(-pi,pi)
        r=rng.uniform(.001,.0048)
        m.ball((sin(a)*.286,-.596,cos(a)*.286),(r,r*rng.uniform(1.26,2.17),r),surface,10)
    tiny=Mesh()
    tiny.ball((0.,0.,0.),1.,surface,18)
    for j in range(103):
        a=rng.uniform(-pi,pi)
        off=rng.uniform(-.071,.086)
        r=rng.uniform(.0013,.0048)
        pos=V(.283*sin(a),-.597,.283*cos(a))
        if j==0:
            pos=V(-.073,-.597,.274);birth=110.96;r=.0084
        elif j<49:
            birth=STRIKES[0]+rng.uniform(.0,.064)
        elif j<78:
            birth=STRIKES[1]+rng.uniform(.0,.048)
        else:birth=STRIKES[2]+rng.uniform(.0,.063)
        v=V(rng.uniform(-1.294,1.261),rng.uniform(-.031,1.36),rng.uniform(-.233,.684))
        if j==0:v=V(.011,.0,.015)
        def fly(t,c,p=pos,r=r,b=birth,v=v,j=j):
            z=t-b
            if c.sky!=1 or t<105. or z>.786:return
            if z<0:
                w=step(-1.317,.0,z)
                sc=r*(.17+.83*w)
                height=1.173+1.44*step(-.319,.0,z)
                pt=tr(bellm(t,c),p)
                pt[1]-=sc*height*.66
                if sc<.00038:return
                return M(pt,s=(sc,sc*height,sc))
            u=tr(bellm(b,c),p)+v*z+V(.0,-4.33*z*z-r*1.61,.0)
            if u[1]<c.aux[0]+.441:return
            return M(u,s=(r,r*(1.986-.94*step(.0,.086,z)),r))
        st.put('FX | AFTERGLOW • %02d'%j,tiny,fly,False)
