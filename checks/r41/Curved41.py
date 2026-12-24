"""Whole-domain scalar meter certificate over a continuous family of curved trims.
Units mm on the reference surface. No CAD evaluation data."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
from math import isqrt
import json,gzip,csv
if not __debug__:raise RuntimeError
a=F(1,16);b=F(19,256);t0=F(9,8);eta=guard=F(1,256)
def box(x,y,h):return (x-h,x+h,y-h,y+h)
disks=[(F(121,128),t0,a),(F(17,8),F(-5,8),a)]
@lru_cache(None)
def center(x):return (x+1)//2
@lru_cache(None)
def circle(x):
    k=center(x);t=x-2*k;f=-1 if k%2 else 1
    return (f*(1-t*t)/(1+t*t),f*2*t/(1+t*t))
def gap(x,l,h):return max(0,x-h,l-x)
def qualify(x,y,s=eta+guard,half=b):
    l,r,t,v=box(x,y,s)
    if t<=-1 or v>=F(3,2):return False
    for k in [-4,0,4]:
        if l<=k+F(7,8) and r>=k-F(3,8) and t<=t0+half and v>=t0-half:return False
        if any(gap(x0+k,l,r)**2+gap(y0,t,v)**2<=z*z for x0,y0,z in disks):return False
    return True
def outside(B):
    l,r,t,v=B
    for k in [-4,0,4]:
        if k-F(3,8)<l<=r<k+F(7,8) and t0-a<t<=v<t0+a:return True
        if any(max((x0+k-i)**2 for i in (l,r))+max((y0-j)**2 for j in (t,v))<z*z for x0,y0,z in disks):return True
    return False
@lru_cache(None)
def chord(x,y):
    X=circle(x);Y=circle(y)
    return sum((p-q)**2 for p,q in zip(X,Y))
@lru_cache(None)
def trig(l,r,u,v):
    if max(abs(l-v),abs(r-u))>=2:return F(4)
    return max(chord(l,v),chord(r,u))
@lru_cache(None)
def rad(t,v):
    if t<=0<=v:return F(5)
    return 4+max(circle(t)[0],circle(v)[0])
def upper(P,x,y):
    l,r,t,v=P
    A=trig(l,r,x-eta,x+eta);B=trig(t,v,y-eta,y+eta)
    p=max(abs(l-x),abs(r-x))+eta;q=max(abs(t-y),abs(v-y))+eta
    return (100*(p*p+q*q),100*p*p+4*q*q,rad(t,v)*rad(y-eta,y+eta)*A+B)
def fixed(depth,cap=0):
    n=2**depth;h=F(4,n);boxes=[];peaks=[F(0)]*3;where=[];charged=set();cuts=0;out=0
    for i in range(n):
        x=i*h;J=[j for j in range(n+1)if qualify(x,j*h-1)]
        ys=[j*h-1 for j in J];edges=[F(-1)]+[(l+r)/2 for l,r in zip(ys,ys[1:])]+[F(3,2)]
        for j,(y,t,v)in enumerate(zip(ys,edges,edges[1:])):
            region=(x-h/2,x+h/2,t,v);stack=[(region,'')]
            while stack:
                B,key=stack.pop()
                if outside(B):
                    boxes.append([i,J[j],key,'out']);out+=1;continue
                D=upper(B,x,y)
                if D[-1]>=F(4,25) and len(key)<cap:
                    k=len(key)%2
                    for d in range(2):
                        V=list(B);V[2*k+1-d]=(B[2*k]+B[2*k+1])/2
                        stack.append((tuple(V),key+str(d)))
                    cuts+=1;continue
                if D[2]>peaks[2]:where=[i,J[j],list(map(str,B))]
                peaks=[max(v,t) for v,t in zip(peaks,D)]
                charged.add((i,J[j]));boxes.append([i,J[j],key,'hit'])
    return dict(b=depth,probes=len(charged),cuts=cuts,dropped=out,upper_sq=list(map(str,peaks)),
        upper_nm=[isqrt(z*10**12//1)+1 for z in peaks],where=where,boxes=boxes)
def build():
    R=[]
    for d,cap in ((5,0),(6,0),(6,6),(7,0)):
        z=fixed(d,cap);z['max_depth']=cap;R.append(z)
        print(d,cap,z['probes'],z['upper_nm'],z['cuts'],z['where'],flush=True)
    Path('Curved41.json.gz').write_bytes(gzip.compress(json.dumps(R,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':build()
