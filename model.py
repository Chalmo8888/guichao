"""Parametric modelling. Coordinates in metres, +Y up, front +Z. Mesh data is kept in linear RGB."""
import math, sys, random
from math import pi,sin,cos,sqrt,atan2,radians
import numpy as np
from pathlib import Path
from collections import defaultdict
V=lambda *a:np.array(a,dtype='f')
def unit(d):
    d=np.array(d,dtype='f')
    return d/np.maximum(np.linalg.norm(d,axis=-1,keepdims=True),1.e-10)
def lerp(a,b,t):return np.asarray(a)*(1-t)+np.asarray(b)*t
def sat(x):return min(1.,max(0.,x))
def ease(x):
    x=sat(x);return x*x*(3-2*x)
def step(a,b,t):return ease((t-a)/(b-a))
def M(pos=(0,0,0),r=(0,0,0),s=1.):
    x,y,z=r;a,b,c=cos(x),cos(y),cos(z);d,e,f=sin(x),sin(y),sin(z)
    m=np.eye(4,dtype='f')
    m[:3,:3]=np.array([[b*c,d*e*c-a*f,a*e*c+d*f],[b*f,d*e*f+a*c,a*e*f-d*c],[-e,d*b,a*b]])*np.asarray(s)
    m[:3,3]=pos;return m
def basis(direction):
    y=unit(direction); x=unit(np.cross(y,(0,0,1) if abs(y[2])<.97 else (1,0,0)))
    return np.array([x,y,np.cross(x,y)],dtype='f').T
def between(a,b):
    m=M(lerp(a,b,.5));m[:3,:3]=basis(np.subtract(b,a));return m
def rgb(c):
    if isinstance(c,str):return np.power(np.array(list(bytes.fromhex(c.strip('#'))))/255,2.2)
    return np.array(c)
def mat(c,k=0,rough=.48,metal=0):
    return tuple(rgb(c))+(float(k),rough,metal)
def tr(m,p):return np.asarray(p)@m[:3,:3].T+m[:3,3]
def cammatrix(pos,at,roll=0):
    w=unit(np.subtract(pos,at));u=unit(np.cross([0.,1.,0.] if abs(w[1])<.99999 else [0,0,-1],w));v=np.cross(w,u)
    return np.stack([u*cos(roll)+v*sin(roll),v*cos(roll)-u*sin(roll),w],axis=1)
def grididx(n,m):
    a=(np.arange(n-1)[:,None]*m+np.arange(m-1)[None,:]).reshape(-1,1)
    return (a+np.array([[0,1,m,1,m+1,m]])).astype('i').reshape(-1,3)
def normals(p,ix):
    tri=p[ix];f=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    n=np.zeros_like(p,dtype='f')
    for i in range(3):np.add.at(n,ix[:,i],f)
    return unit(n)
class Mesh:
    def __init__(self):
        self.v=[];self.i=[];self.num=0
    def add(self,p,idx,material,n=None,m=None):
        p=np.asarray(p,'f').reshape(-1,3); idx=np.asarray(idx,'i').reshape(-1,3)
        if n is None:n=normals(p,idx)
        else:n=np.asarray(n,'f').reshape(-1,3)
        if m is not None:
            p=tr(m,p);n=unit(n@np.linalg.inv(m[:3,:3]))
        a=np.empty((len(p),12),'f');a[:,:3]=p;a[:,3:6]=n;a[:,6:]=material
        self.v.append(a);self.i.append(idx+self.num);self.num+=len(p)
        return self
    def merge(self,other,m=None):
        v,i=other.arrays()
        self.add(v[:,:3],i,v[:,6:],v[:,3:6],m);return self
    def arrays(self):
        if len(self.v)>1:self.v=[np.concatenate(self.v)];self.i=[np.concatenate(self.i)]
        return self.v[0],self.i[0]
    def face(self,points,ma,m=None):
        n=unit(np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0])))
        self.add(points,[(0,i-1,i) for i in range(2,len(points))],ma,n,m)
    def box(self,p,d,ma,r=None,m=None):
        global _box
        if _box is None:
            _box=Mesh()
            for axis in range(3):
                for s in [1,-1]:
                    _box.face(np.roll(np.array([[-1,-1,s],[1,-1,s],[1,1,s],[-1,1,s]])[::s]*.5,axis,axis=1),mat('ffffff'))
        mm=M(p,(0,0,0) if r is None else r,d)
        if m is not None:mm=m@mm
        v,i=_box.arrays()
        return self.add(v[:,:3],i,ma,v[:,3:6],mm)
    def rail(self,a,b,d,ma,m=None):
        l=np.linalg.norm(np.subtract(b,a))
        mm=between(a,b)
        return self.box((0,0,0),(d,l,d) if np.isscalar(d) else (d[0],l,d[1]),ma,m=mm if m is None else m@mm)
    def lathe(self,profile,ma,N=44,m=None,arc=(0,2*pi),hard=False):
        # Profile ordered from bottom centre up the outside, then back along the inside
        a=np.linspace(*arc,N+1);x,z=np.cos(a),-np.sin(a)
        data=np.array(profile);r=data[:,0,None];h=data[:,1,None]
        p=np.stack([r*x,h+np.zeros_like(x),r*z],-1)
        if hard:
            for j in range(len(profile)-1):
                dr=r[j+1]-r[j];dh=h[j+1]-h[j]
                n=unit(np.stack([dh*x,-dr+np.zeros_like(x),dh*z],-1))
                self.add(p[j:j+2],grididx(2,N+1),ma,np.tile(n,(2,1)),m)
        else:
            dh=np.gradient(h,axis=0);dr=np.gradient(r,axis=0)
            n=unit(np.stack([dh*x,-dr+np.zeros_like(x),dh*z],-1))
            self.add(p,grididx(len(profile),N+1),ma,n,m)
        return self
    def cyl(self,a,b,r,ma,N=24,r2=None,m=None,bevel=0):
        h=np.linalg.norm(np.subtract(b,a))*.5;mm=between(a,b)
        if r2 is None:r2=r
        v=min(bevel,h*.8,r*.9,r2*.9)
        pr=[(0,-h),(r,-h),(r2,h),(0,h)] if v<=0 else [(0,-h),(r-v,-h),(r,-h+v),(r2,h-v),(r2-v,h),(0,h)]
        return self.lathe(pr,ma,N,mm if m is None else m@mm,hard=True)
    def pole(self,x,y,z,r,h,ma,N=32,**kw):
        return self.cyl((x,y,z),(x,y+h,z),r,ma,N,**kw)
    def ball(self,p,r,ma,N=26,m=None):
        t=np.linspace(-pi*.5,pi*.5,N//2+1)
        mm=M(p,s=r);return self.lathe(list(zip(np.cos(t),np.sin(t))),ma,N,mm if m is None else m@mm)
    def ring(self,p,r,b,ma,N=48,K=10,m=None,rot=(0,0,0),arc=(0,2*pi)):
        mm=M(p,rot)
        return self.lathe([(r+b*cos(j),b*sin(j)) for j in np.linspace(0,2*pi,K+1)],ma,N,mm if m is None else m@mm,arc)
    def tube(self,points,r,ma,N=8,m=None):
        pts=np.asarray(points,'f');d=unit(np.gradient(pts,axis=0));b=basis(d[0])[:,0]
        out=[]
        for di in d:
            b=unit(b-di*np.dot(di,b));out.append(b)
        out=np.array(out);v=np.cross(d,out)
        t=np.linspace(0,2*pi,N+1)[None,:,None]
        n=out[:,None]*np.cos(t)+v[:,None]*np.sin(t)
        p=pts[:,None]+np.asarray(r).reshape(-1,1,1)*n
        return self.add(p,grididx(len(pts),N+1),ma,n,m)
_box=None
class Stage:
    def __init__(self,folder):
        self.folder=folder; self.objects={};self.cues={};self.extras={};self.exports={}
    def put(self,name,mesh,tf=None,shadow=True):
        self.objects[name]=(mesh,tf,shadow)
        return mesh
    def group(self,name,tf=None,shadow=True):
        return self.put(name,Mesh(),tf,shadow)
    def model(self,name,t,cam):
        a=self.objects[name][1]
        return M() if a is None else (a(t,cam) if callable(a) else a)
class Cam:
    def __init__(self,shot,t,a,b,eye,target,lens,roll=0,focus=None,aperture=0,expose=1,sun=(.7,.5,.3),sunlook=(0,0,0),span=30,sky=0,aux=(0,0,0,0),bloom=.13,grade=(1,1,1),near=.035,far=10000):
        self.shot=shot;self.t=t;self.z=t-a; self.duration=b-a;self.u=sat(self.z/self.duration);self.eye=np.array(eye,'f');self.target=np.array(target,'f');self.lens=lens;self.roll=roll
        self.focus=np.linalg.norm(self.eye-self.target) if focus is None else focus
        self.aperture=aperture;self.expose=expose;self.bloom=bloom;self.grade=grade
        self.sun=unit(sun);self.sunlook=sunlook;self.span=span;self.sky=sky;self.aux=aux
        self.near=near;self.far=far
def cut(cuts,t):
    j=min(len(cuts)-2,max(0,np.searchsorted(cuts,t,side='right')-1))
    a,b=cuts[j:j+2]; u=sat((t-a)/(b-a))
    return int(j),a,b,u
