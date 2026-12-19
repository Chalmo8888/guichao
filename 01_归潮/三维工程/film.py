from model import *
TITLE='TIDE_MARK'
BASE=[0,9,18,26,34,40,48,54.5,62,69,76,82,87,91,97,105,112,120,130]
CUTS=sorted(BASE+[22.5,57.5,72.5,94.25,101.5,108.25,116.25])
NOTES=['极夜 / 行星边缘的第一线日光','星环 / 保存一片海','港口 / 盐滩上的船','链条 / 被盐封住的锚链','禁令 / 最后一座红浮标','寂静 / 钟舌与锈斑','冰库 / 沿着星环穿行','闸门 / 冰库重启','解锁 / 保管期满','释放 / 海从闸门下坠','解体 / 穿越大气层','火雨 / 从天空归来的海','仰望 / 从锚地看火流星','追随 / 火光熄灭，冰晶融化','凝结 / 雨滴里倒悬的铜铃','第一滴 / 水冠与涟漪','降雨 / 雨水渗入盐缝和锚链','风暴 / 码头尽头的闪电','涨潮 / 港口苏醒','水下 / 气泡沿锚链浮起','风浪 / 离开沙床','静默 / 浪尖上的等待','铃响 / 第一束晨光','海港 / 盐原重回水面之下','归潮 / 蓝色行星']
white=mat('e3d4b4',1,.64,.13); rust=mat('8b3820',1,.62,.3); charcoal=mat('23252c',1,.48,.6)
steel=mat('5a666b',1,.35,.7);iron=mat('37393c',1,.48,.62);brass=mat('d39238',2,.26,.79)
red=mat('d72f12',1,.36,.3);redD=mat('831d0d',1,.54,.31)
light=mat('ffb141',3);glass=mat('a6efff',4,.12,.7)
from port import more,root,bellm,strikerm
import rain,ocean
from ocean import prepare
from rain import probe
from returning import returning,electric,dew
def coast(s):
    g=s.group('04 | PORT • beacon and pier',lambda t,c:M((-56.,-.07,-66.),(0,0,-.054)) if c.sky==1 else None)
    g.pole(0,-1,0,3,2.8,charcoal,15,r2=2.08)
    for i in range(5):
        r=1.53-i*.115
        g.pole(0,1.8+i*1.83,0,r,1.83,white if i%2==0 else redD,40,r2=r-.115)
        g.ring((0,1.86+i*1.83,0),r,.034,steel)
        g.box((.0,2.8+i*1.83,r-.05),(.31,.55,.044),charcoal)
    for y in [10.9,11.12,12.6]:g.pole(0,y,0,1.48,.16,iron,44)
    for a in np.linspace(0,2*pi,20,endpoint=False):
        g.pole(1.36*cos(a),11,1.36*sin(a),.026,1.02,iron,6)
        g.pole(.91*cos(a),11,.91*sin(a),.055,1.5,iron,8)
    for y in [11.57,12]:g.ring((0,y,0),1.36,.03,iron,44,6)
    g.pole(0,11.26,0,.89,1.34,light,30)
    g.pole(0,12.76,0,1.34,1.,redD,32,r2=.1)
    g.pole(0,13.7,0,.045,1.7,iron,8)
    for i in range(14):
        for z in [-1.6,1.6]:
            g.pole(1+i*1.83,-1,z,.21,2.5,rust,8,r2=.155)
        g.box((.4+i*1.83,1.097,0),(1.815,.24,3.34),iron)
    boat=Mesh()
    sections=[(-1,.45),(-.94,.83),(-.72,1),(.55,1),(.82,.85),(.98,.38),(1,.02)]
    for i in range(len(sections)-1):
        def point(j,h,side):
            x,z=sections[j];return x*11+h*x*.26,h*3.5+.69*abs(x)**5-.17,side*z*(1.6+.93*h)
        for side in [-1,1]:
            for a,b,ma in [(0,.45,rust),(.45,.9,charcoal),(.9,.986,white),(.986,1,iron)]:
                boat.face([point(i,a,side),point(i+1,a,side),point(i+1,b,side),point(i,b,side)],ma)
            boat.rail(point(i,1,side),point(i+1,1,side),.126,steel)
        boat.face([point(i,1,1),point(i+1,1,1),point(i+1,1,-1),point(i,1,-1)],iron)
    boat.box((-6.5,4.34,0),(4.7,2.16,4),white)
    boat.box((-5.9,5.84,0),(3.27,1.1,4.7),white)
    for k in range(7):
        for side in [-1,1]:boat.box((-7.13+k*.423,5.96,side*2.36),(.29,.45,.076),charcoal)
    boat.pole(-7.7,5,0,.58,2.82,rust);boat.pole(-7.7,7.25,0,.62,.63,charcoal)
    for x in [-4,5]:
        boat.pole(x,3.25,0,.129,6.5,steel,12,r2=.07)
        boat.cyl((x,4.04,0),(x+4.7,7.9,0),.113,iron,8)
        boat.tube([(x,9.67,0),(x+2.3,8.61,0),(x+4.7,7.9,0)],.021,charcoal,5)
        boat.rail((x,9.1,-1),(x,9.1,1),.069,iron)
    # Railings, portholes, welded hull bands, handrails, rigging and aft funnel
    for side in [-1,1]:
        for k in range(26):
            x=-7.22+.514*k
            boat.cyl((x,2.458,side*2.226),(x,2.458,side*2.34),.117,iron,12)
            boat.cyl((x,2.458,side*2.341),(x,2.458,side*2.349),.081,mat('0a131b'),12)
            boat.rail((x,3.34,side*2.49),(x,3.84,side*2.49),.027,steel)
        for y in [3.59,3.84]:boat.rail((-7.74,y,side*2.49),(6.2,y,side*2.49),.031,steel)
        for x in [-10,-8,7,8,9,10]:
            boat.rail((x,3.46,side*(2.32 if abs(x)<9 else 1.46)),(x,3.99,side*(2.32 if abs(x)<9 else 1.46)),.04,iron)
        for k in range(7):
            boat.box((-8.43+k*.61,4.59,side*2.017),(.35,.34,.068),iron)
        for k in range(4):
            boat.box((-4.23,4.36,-1.65+k*1.1),(.072,.69,.45),iron)
            boat.box((-4.23,5.93,-1.65+k*1.1),(.072,.395,.83),charcoal)
        boat.box((-6.07,6.472,0),(3.81,.155,5.08),iron)
        for k in range(8):
            boat.box((-7.55+.438*k,6.78,side*2.44),(.033,.54,.033),charcoal)
        boat.rail((-7.66,7.,side*2.45),(-4.42,7.,side*2.45),.042,iron)
        boat.tube([(x,9.61-.127*(5-x)-1.18*sin((x+4)*pi/9),side*.49) for x in np.linspace(-4,5,24)],.024,iron,6)
        for x in [-4,5]:
            boat.rail((x,9.3,0),(x-.66,3.48,side*2.46),.022,steel)
            boat.rail((x,7.82,0),(x+3.11,3.41,side*2.46),.022,steel)
            for n in range(9):
                boat.rail((x+.03,4+n*.51,0),(x+.03,4+n*.51,.28*side),.028,steel)
    for x in [-1.42,2.52]:
        boat.box((x,3.71,0),(3.34,.73,3.814),rust)
        for y in np.arange(-1.5,1.54,.26):boat.box((x,4.09,y),(3.31,.039,.067),iron)
    for i in range(28):
        a=i*2*pi/28
        g.rail((cos(a)*2.46,1.66,sin(a)*2.46),(cos(a)*2.46,2.46,sin(a)*2.46),.062,iron)
    for y in [2.02,2.42]:g.ring((0,y,0),2.46,.037,iron,56,6)
    from port import wreck
    wreck(boat)
    for j,p in enumerate([(40.8,-1.363,-73.)]):
        s.put('05 | HULL • '+str(j),boat,lambda t,c,j=j,p=p:M(p,(-.221,-1.013+j*.51,.241),2.03+j*.82) if c.sky==1 else None)
from vault import vault as orbital
def build(s):
    more(s);coast(s);orbital(s);rain.build(s);ocean.build(s);electric(s);dew(s)
def camera(t):
    j,a,b,u=cut(BASE,t);v=u*.53+ease(u)*.47
    sub,ta,tb,tu=cut(CUTS,t)
    su=.61*tu+.39*ease(tu)
    def L(x,y):return lerp(x,y,su)
    def line(x,y):return lerp(x,y,v)
    def cam(*args,**kw):return Cam(j,t,a,b,*args,**kw)
    if j==0:
        # Follow a tangent to the real sphere, then move through sunrise.
        radius=line(1.264,1.106)
        polar=line(.115,.297)
        radial=V(.0,sin(polar),cos(polar))
        north=V(.0,cos(polar),-sin(polar))
        east=V(1,0,0)
        pos=radial*radius
        tangent=-radial*sqrt(1.-1./radius**2)+north/radius
        rim=unit(pos+tangent*sqrt(radius*radius-1))
        aim=unit(tangent+rim*line(.141,-.052)+east*line(.063,-.061))
        az=line(-.153,-.126)
        sun=unit(-radial*sqrt(1.-1./radius**2)+(north*cos(az)+east*sin(az))/radius+rim*line(-.106,.081))
        return cam(pos,pos+aim,line(1.63,1.17),line(.246,.052),near=.001,sun=sun,bloom=.181,expose=.834)
    if j==1:
        return cam([line(-1.31,.48),line(.48,1.24),line(3.13,4.82)],line([.011,.132,0],[-.068,.013,0]),line(1.272,1.354),line(.35,.171),sky=0,near=.002,sun=(-.83,.373,-.141),bloom=.161,expose=.84)
    if j==8:
        return cam([line(-1.149,.37),line(1.34,.434),line(3.11,1.476)],line([.08,.13,0],[.21,.143,0]),line(1.24,.88),line(.193,.661),sky=0,near=.002,sun=(-.83,.41,-.397),bloom=.21,expose=.81)
    if j==17:
        return cam([line(-.74,.24),line(.364,1.24),line(1.807,5.79)],line([.094,.23,0],[0,.0,0]),1.453,line(-.16,.038),sky=0,near=.002,sun=(-.86,.331,.157),bloom=.213,expose=.931)
    if j in (5,6,7):
        eye,g,l,r={
            5:(line([-21.42,2.034,11.02],[-12.33,.084,5.61]),line([-15.61,1.341,1.6],[-2.19,.382,-.15]),1.052,-.246+.319*v),
            6:(line([-3.452,4.26,19.72],[-.971,1.37,10.11]),[0,0,0],1.264,-.216+.3*v),
            7:(line([1.4,2.75,4],[.25,2.58,4.9]),line([.17,2.,0],[.3,3.,0]),1.42,.22-.41*u)
        }[j]
        ap=.107
        if j==5:ap=.31
        if j==7:
            if t<57.5:
                k=step(55.17,57.795,t)
                eye=L([1.127,2.321,2.19],[.183,4.368,2.227])
                g=[.397,2.761+k*1.637,.44]
                l=1.74;ap=.81;r=-.23+.185*su
            else:
                eye=L([-.478,.946,6.323],[.064,.144,-2.09])
                g=[0.,-6.32*step(59.18,62.88,t)**2,-.84-11.45*step(57.,63.,t)**2]
                l=.979+.231*su;ap=.157;r=-.035+.37*su
        return cam(eye,g,l,r,sky=2,sun=(-.823,.362,.151),span=8.4,bloom=.229,aperture=ap,expose=.82)
    if j==10:
        return cam(line([-1.05,1.16,5.64],[-.91,.29,1.516]),[.397*(1.-u),.0,0],1.267,-.527+.4*v,sky=3,bloom=.216-.187*step(80.93,81.92,t),expose=.797,sun=(-1,.382,.41))
    level=-.4+step(87,91,t)*.436+step(96,105,t)*1.59
    storm=(.34+.51*step(69,75,t) if j==9 else step(68,91,t)*(1-step(102,116,t)))
    rainfall=step(90.3,94,t)*(1-step(103,111,t))
    lightup=step(102,115,t)
    f=.09*sin(t*2.35)*step(98,105,t)
    if j>=13:
        level=.0015+step(90.9,95.7,t)*.056+step(94.25,97.34,t)*.239+step(96.3,104.31,t)*1.33
        aux=(level,storm,rainfall,lightup)
        sun=unit(lerp([-.58,.117,-.845],[-.427,.142,-.876],lightup))
        return returning(sub,t,su,cam,L,aux,sun)
    eye,g,l,r,ap={
        2:(line([-2.11,1.406,10.6],[-1.51,.884,6.21]),line([-1.9,2.39,0],[-1.52,1.694,0]),1.33,-.008,.033),
        3:(line([-1.29,1.128,5.617],[.042,1.212,5.326]),line([-1.297,1.487,0],[-.721,1.617,0]),1.212,-.008,.058),
        4:(line([-.103,1.875,1.78],[.183,2.083,1.325]),[.044,2.118,0],1.428,.047,1.26),
        9:(line([1.75,.26,5.27],[2.2,.38,4.3]),line([-1.2,3.01,-.55],[-1.1,6.08,-.53]),.94,-.07+u*.15,.06),
        11:(line([.45,2.01,1.97],[.31,1.25,1.87]),line([.12,1.97,.918],[.11,.914,.918]),2.48,-.05,.9),
        12:(line([.2,1.17,1.74],[.33,1.38,1.89]),[.104,.795,.919],2.21,.031,.47),
        13:(line([-1.53,.69,2.68],[-3.91,.46,6.2]),[.05,1.53,-.3],1.07,-.02,.07),
        14:(line([-8.,2.31,9.8],[-1.4,4.96,11.5]),[1.4,2.21,-2.24],1.44,.04-.063*u,.025),
        15:(line([2.3,2.11,4.1],[-.58,2.29,4.29])+[0,.115*sin(t*1.6),0],[.14,2.78+f,0],1.1,.037*sin(t*1.7),.09),
        16:(line([.38,3.06,2.62],[.86,3.48,3.48])+step(115,121,t)*V(-3.,.39,6.3),[-.13,3.02+f-.14*v,0],1.6-.2*u,-.03,.49)
    }[j]
    sun=unit(lerp([-.541,.109,-.884],[-.396,.173,-.854],lightup))
    focus=None
    if j==4:
        pose=Cam(j,t,a,b,eye,g,l,sky=1,aux=(level,storm,rainfall,lightup))
        etching=tr(bellm(t,pose),[0,-.313,.176])
        inside=tr(strikerm(t,pose),[0,-.57,.052])
        focus=np.dot(unit(g-eye),lerp(inside,etching,step(34.29,36.17,t))-eye)
    if j in (11,12):
        eye,g,l,r,ap,focus=rain.view(t,j,v)
        return cam(eye,g,l,r,focus=focus,sky=1,near=.00052,sun=unit([-.59,.231,-.835]),span=2.36,sunlook=(0,1.6,0),aux=(-.207,.713+.071*v,.0,.0),aperture=ap,bloom=.041+.107*step(82.02,82.91,t),far=295.,expose=1.262,grade=(.931,1.043,1.107))
    if j==9:
        if t<72.5:
            eye=L([-1.636,.546,9.75],[.43,.334,6.11]);g=L([-1.268,3.34,0],[-.391,3.24,0]);l=1.012;r=-.04+.063*su
        else:
            eye=L([1.119,.261,1.691],[1.173,.237,1.182]);g=L([-.951,3.89,0],[-.396,6.32,.0]);l=.969;r=.17+.274*su;ap=.0
            meteor=lerp([4.1,47.,-7.6],[-19.1,29.1,-3.6],step(72.25,76.24,t))
            g=eye+5.792*unit(lerp(unit(g-eye),unit(meteor-eye),.729*step(73.04,76.13,t)))
            shake=.00215*step(73.81,75.86,t)
            r+=shake*(sin(t*21.4)+.41*sin(t*52.4))
            g+=shake*V(sin(t*28.3)*3.1,sin(t*17.1)*2.3,cos(t*31.9)*2.36)
    if j==2 and t<22.5:
        eye=L([-19.92,8.4,22.55],[-6.,5.3,17.9]);g=L([-2.,2.76,-23.],[4.,2.31,-17.]);l=1.44;r=L(-.066,-.016);ap=.046
    elif j==2:
        eye=L([-2.94,.181,3.988],[-1.659,.273,3.04]);g=L([-2.63,.087,2.63],[-.732,.47,1.08]);l=1.69;r=L(.041,-.012);ap=.731;focus=.976+1.204*step(22.72,25.875,t)
    return cam(eye,g,l,r,focus=focus,sky=1,sun=sun,span=15 if j in [9,14,15] or (j==2 and t<22.5) else 4.65,sunlook=(0,1,0),aux=(level,storm,rainfall,lightup),aperture=ap,bloom=.199 if j==9 else .137+.027*lightup,far=950.,expose=(.704 if j==9 else 1.06-.17*lightup),grade=(1.06,.973,1.007))
def envelope(t):
    return step(123.94,124.87,t)*(1-step(128.17,129.86,t)),step(0,1.8,t)*(1-step(123.23,125.58,t)*.878)*(1-step(126.12,129.82,t)),(1,.944,.847)

HERO=26.5
def uniforms(t,c,s):
    if c.sky==1:
        m=root(t,c)
        uniforms={'FLOATER':m,'BOBBASE':tr(strikerm(t,c),[0.,-.57,0.])}
        if c.shot==14 and t>=101.5:
            def vents(z,cam):
                return np.stack([s.model('03 | CHAIN • %02d'%j,z,cam)@np.array([.077*(-1)**j,.079,.0,1.],'f') for j in (0,1,3,4)],axis=1)
            uniforms['BUBOLD']=vents(t-.913,camera(t-.913))
            uniforms['BUBNOW']=vents(t,c)
        return uniforms
    return {'FLOATER':M()}

def particle_count(c):
    return {2:15120,3:12600,4:4608,5:21622,6:21040,7:32882,8:59200,9:1756,10:4792,11:320,12:628,13:33960,14:43640,15:23980,16:1578}.get(c.shot,0)
