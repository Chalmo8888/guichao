"""Slow motion hydrodynamic insert. Coordinate origin is the upper hatch of the float."""
from model import *
from port import root
ORIGIN=V(.071,1.134,.277)
HIT=87.79
def local(t):
    if t<87:
        u=sat((t-82)/5)
        return V(.004*(1-u)*sin(3.77*t),.054+.976*(1.-u**1.71),.53*(1-u**1.26))
    else:return V(.0,.0064+.0476*(1.-sat((t-87)/.79)**1.33),.0)
def position(t,c):
    return root(t,c)@M(ORIGIN)
def probe(t,c):
    loc=local(t);loc[1]=max(loc[1],.012)
    return tr(position(t,c),loc)
def droplet(t,c):
    if c.shot not in (11,12) or t>HIT+.093:return
    amp=1.+.036*sin(11*t)
    g=.0064*(.654+.346*step(82.1,83.27,t))
    e=1.08*amp-.972*step(HIT-.006,HIT+.109,t)
    d=local(t);d[1]-=.0056*step(HIT-.01,HIT+.085,t)
    return position(t,c)@M(d,(0,0,.036*sin(6*t)),(g/sqrt(e),g*e,g/sqrt(e)))
def view(t,j,u):
    stub=Cam(j,t,t-1,t+1,(0,0,2),(0,0,0),1.,sky=1,aux=(-.1,0,0,0))
    m=position(t,stub)
    if j==11:
        focus=tr(m,local(t))
        aim=focus+V(.00194*step(81.99,82.79,t)+u*.0015,.0016*(u-.4)*step(82.01,82.91,t),0.)
        eye=focus+lerp([.022,.0012,.074],[.006,.012,.042],u)
        return eye,aim,1.32,-.085+.166*u,1.438,np.linalg.norm(focus-eye)
    target=V(0,.011,.0)
    eye=tr(m,lerp([.036,.037,.13],[-.047,.068,.143],u))
    aim=tr(m,target+V(.0,.021*step(87.689,87.0,t)+.004*step(87.6,88.14,t)-.008*step(88.37,90.97,t),0))
    return eye,aim,1.693+.176*sin(pi*u),-.035+.085*u,1.23,np.linalg.norm(eye-aim)
def build(s):
    drop=Mesh();drop.ball((0,0,0),1.,mat('71c6d6',24,.05),92)
    s.put('FX | DROPLET • first rain',drop,droplet,False)
    def disc(name,k,n,m):
        a=np.linspace(0,2*pi,n+1)
        u=np.linspace(.00001,1.,m+1)
        angle,rad=np.meshgrid(a,u)
        p=np.stack([np.cos(angle),rad,np.sin(angle)],-1)
        return s.group(name,lambda t,c:position(t,c) if c.shot==12 and t>HIT else None,False).add(p,grididx(m+1,n+1),mat('acd5da',k),[0,1,0])
    disc('FX | DROPLET • lamella',25,208,136)
    disc('FX | DROPLET • crown',26,360,71)
    disc('FX | DROPLET • heavy rim',30,424,26)
    disc('FX | DROPLET • rebound',27,103,67)
    speck=Mesh();speck.ball((0,0,0),1.,mat('71c6d6',28,.05),14)
    rng=random.Random(927)
    for j in range(67):
        a=2*pi*j/67.+rng.uniform(-.08,.08)
        birth=HIT+rng.uniform(.135,.37)
        vel=rng.uniform(.032,.082)
        width=.00014+.00106*rng.random()**1.78
        growth=rng.uniform(.019,.064)
        def move(t,c,a=a,birth=birth,vel=vel,width=width,growth=growth):
            if c.shot!=12 or t<birth:return
            z=t-birth
            h=.0075+vel*z-.109*z*z
            if h<.0005:return
            r=.0134+growth*z
            scale=width*step(.0,.061,z)*step(0.,.0031,h)
            return position(t,c)@M((r*cos(a),h,r*sin(a)),(a*.4,0,-a),[scale,scale*1.26,scale]) if scale>.00001 else None
        s.put('FX | SPRAY • %02d'%j,speck,move,False)
    def rebound(t,c):
        z=t-HIT-.87
        if c.shot!=12 or z<0 or z>.923:return
        r=.00196*step(.0,.098,z)*step(.923,.857,z)
        if r<.00001:return
        return position(t,c)@M((.00263+.0077*z,.018+.063*z-.094*z*z,.0018-.0069*z),s=(r,r*1.19,r))
    s.put('FX | DROPLET • second release',speck,rebound,False)
    for k in range(16):
        start=82.22+rng.uniform(.0,2.86)
        end=start+rng.uniform(.69,1.31)
        a=rng.uniform(0,pi*2)
        v=rng.uniform(.00039,.00124)
        def drift(t,c,start=start,end=end,a=a,v=v):
            if c.shot!=11 or t<start or t>end:return
            u=sat((t-start)/(end-start));r=.008+.073*(1-u)**1.51
            d=V(r*cos(a),r*sin(a),r*.146*cos(t+a))
            return position(t,c)@M(local(t)+d,s=max(.00001,v*step(.0,.044,u)*step(1.,.877,u)))
        s.put('FX | CONDENSATION • %02d'%k,speck,drift,False)


    # The first tributary droplets are lost in the still spreading film.
    for k,(x,y,dt,w) in enumerate([(-.023,.018,2.36,.0028),(.023,-.016,2.883,.00248)]):
        def fly(t,c,x=x,y=y,dt=dt,w=w):
            z=t-HIT-dt
            if c.shot!=12 or z<-.64 or z>.055:return
            r=w*step(.055,.016,z)
            if r<.00001:return
            return position(t,c)@M((x+.018*z,max(.00017,.0017-z*.178),y+.006*z),(.0,.0,.083),(r,r*1.34,r))
        s.put('FX | RAIN • %02d'%k,speck,fly,False)
        for j in range(10):
            a=rng.uniform(0,2*pi);v=rng.uniform(.013,.071);speed=rng.uniform(.014,.056)
            def bounce(t,c,x=x,y=y,dt=dt,w=w,a=a,v=v,speed=speed):
                z=t-HIT-dt
                h=.0008+z*v-.167*z*z
                if c.shot!=12 or z<0 or h<.00034:return
                r=w*.176*step(.0,.026,z)*step(.00034,.00166,h)
                if r<.00001:return
                return position(t,c)@M((x+speed*z*cos(a),h,y+speed*z*sin(a)),s=r)
            s.put('FX | RAIN • %02d_%02d'%(k,j),speck,bounce,False)
