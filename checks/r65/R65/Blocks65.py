"""Generate or check a rational split proof. Floating quotients only propose multipliers."""
from Core65 import initial,root,shape,ds,den,scale
from math import comb
import numpy as np
import sys,json,time
plan=root/'blocks.json'
def splitM(n):
    A=[[comb(i,j)<<(n-i) for j in range(n+1)] for i in range(n+1)]
    return np.array([*A,*[r[::-1] for r in A[::-1]]],dtype=np.int64)
mats=[splitM(n) for n in ds]
def split(C,j):
    A=np.moveaxis(C,j,0)
    B=(mats[j]@A.reshape(A.shape[0],-1))>>ds[j]
    return np.moveaxis(B.reshape((2,)+A.shape),1,j+1)
def verify(C,k):
    if k==-1:return C[...,1].min()>0
    if k==0:return C[...,0].min()>=0
    assert 0<k<=32*den
    y=C[...,1]
    s=C[...,0]+k*(y>>24)+((k*(y&(den-1)))>>24)
    return s.min()>=0
def candidate(C):
    if verify(C,0):return 0
    if verify(C,-1):return -1
    b=C[...,1];a=C[...,0]
    i=b>0;j=b<0
    if not i.any():return
    U=max(0,float(np.max(-a[i]/b[i])))
    V=min(32.,float(np.min(-a[j]/b[j]))) if j.any() else 32.
    if U>V:return
    k=round(den*((U+V)*.5))
    if verify(C,k):return k
def run(generate=False,limit=24000):
    assert den==2**24 and 4*33*(1<<51)<2**63
    a,b=initial()
    A=np.stack([np.array(a,dtype=np.int64),-np.array(b,dtype=np.int64)],axis=1).reshape(shape+(2,))
    # signs favor smaller entries for both columns. All descendants stay in [-2^51,2^51].
    out=[];stats=[0]*4;depth=0
    if not generate:
        rec=json.loads(plan.read_bytes())
        records=iter(rec)
    def visit(C,a,b,d):
        nonlocal depth
        depth=max(d,depth);assert len(out)<limit
        inner=all(abs(z)*1024<=1000*(1<<d) for z in a+b)
        if generate:
            k=-2 if inner else candidate(C)
            if k is None:
                if d>=99:
                    print([z/(1000*(1<<d)) for z in a]);raise ValueError('deeper subdivision or new potential needed')
                j=max(range(5),key=lambda i:(b[i]-a[i])*[5,8,10,8,5][i]);k=-3-j
        else:k=next(records)
        assert type(k)==int
        out.append(k)
        if k>=-1:
            assert verify(C,k)
            stats[(k>0)+2*(k==-1)]+=1;return
        if k==-2:
            assert inner;stats[3]+=1;return
        j=-k-3;assert 0<=j<5
        M=a[j]+b[j]
        x=[2*t for t in a];y=[2*t for t in b]
        w=x.copy();v=y.copy();w[j]=M;v[j]=M
        L,R=split(C,j)
        visit(L,x,v,d+1);visit(R,w,y,d+1)
    visit(A,[-1276]*5,[209]*5,0)
    if generate:plan.write_text(json.dumps(out,separators=(',',':')),encoding='ascii')
    else:assert out==rec and depth==61 and len(out)==6813 and stats==[459,2870,61,17]
    print('PASS exact joint six-root bound, nodes',len(out),'depth',depth,'leaf types',stats,'max multiplier numerator',max(out))
if __name__=='__main__':run('--generate' in sys.argv)
