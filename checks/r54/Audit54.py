"""Independent interpolation proof for all supplied rational bands. No finder import."""
from fractions import Fraction as Q
from math import comb
import json
from pathlib import Path
def evaluate(P,t):
    t=Q(t);n=len(P)-1
    return tuple(sum(Q(r)*comb(n,j)*t**j*(1-t)**(n-j) for j,r in enumerate(row)) for row in zip(*P))
def val(H,t):
    x,y,z,w=evaluate(H,t)
    assert w>0
    return x/w,y/w,z/w
def b(a,t):return evaluate([[x] for x in a],t)[0]
def square(u,v):return sum((x-y)**2 for x,y in zip(u,v))
def unit(i,t,z):
    x,y=(1-t*t)/(1+t*t),2*t/(1+t*t)
    for _ in range(i):x,y=-y,x
    return x,y,z
def verify_input(N):
    assert N['unit']=='mm' and N['period']==4 and N['axis_breaks']==list(range(5))
    assert len(N['bands'])==2 and len(N['edges'])==4
    for g,j in zip(N['bands'],[1,-1]):
        assert g['outer_ring']==[[0,0],[4,0],[4,1],[0,1]]
        assert g['sense']==j and g['seam_u']==[4,0] and g['low_v']==0 and g['high_v']==1
        assert len(g['surfaces'])==4
        for i,H in enumerate(g['surfaces']):
            assert len(H)==4 and all(len(r)==2 for r in H)
            assert all(len(p)==4 and Q(p[3])>0 for r in H for p in r)
            assert H[-1]==g['surfaces'][(i+1)%4][0]
            # After clearing denominators degrees at most (5,2).
            for a in range(6):
                for c in range(3):
                    t=Q(a,5);v=Q(c,2)
                    assert val([evaluate(r,v) for r in H],t)==unit(i,t,j*v)
def audit(D):
    for row in D:
        N=row['net'];verify_input(N);R=row['result']
        assert len(R)==4
        for i,(e,p) in enumerate(zip(N['edges'],R)):
            H=e['space']
            assert len(H)==3 and all(Q(x[3])>0 for x in H)
            P=e['uses'];assert len(P)==2 and all(y['across']==0 for y in P)
            r=p['status']
            if r=='incidence':
                assert [z['sign'] for z in P]!=[1,-1]
                continue
            assert [z['sign'] for z in P]==[1,-1]
            if r=='fixed-wall-obstruction':
                assert min(Q(y[2])/Q(y[3]) for y in H)==Q(p['lower'])>0
                continue
            assert all(val(H,Q(a,4))==unit(i,Q(a,4),0) for a in range(5))
            X=[list(map(Q,z['along'])) for z in P]
            if r=='keep':assert all(x==[0,1] for x in X)
            elif r=='common-map':
                assert X[0]==X[1]==list(map(Q,p['alpha']))
                x=X[0]
                assert x[0]==0 and x[-1]==1 and all(a<=t for a,t in zip(x,x[1:]))
                assert p['zero_speed']==(x[0]==x[1] or x[-1]==x[-2])
            else:
                assert all(list(map(Q,v))==[0,1] for v in p['replacement'])
                if r=='outside-replace':
                    assert any(not (0<=b(x,Q(p['witness']))<=1) for x in X)
                    continue
                assert r=='incompatible-replace'
                z=Q(p['same_time']);A,B,j,k=p['order_pair'];A=Q(A);B=Q(B)
                assert 0<=z<=1 and 0<=A<=B<=1
                def image(j,t):
                    x=b(X[j],t);assert 0<=x<=1
                    return val(H,x)
                t0,t1=val(H,0),val(H,1)
                q=sum((l-r)*(y-x) for l,r,x,y in zip(image(j,A),image(k,B),t0,t1))
                assert q>0
                lower=max(q*q/(4*square(t0,t1)),square(image(0,z),image(1,z))/4)
                assert lower==Q(p['common_floor_sq'])>0
                print('common obstruction um above',int(float(lower)**.5*1000))
                assert lower*1000**2>int(float(lower)**.5*1000)**2
                if any(len(x)==4 for x in X):
                    # one-sided obstruction, even when the other side may be remapped separately
                    x=next(x for x in X if len(x)==4)
                    assert b(x,Q(1,3))>b(x,Q(2,3))>0
                    assert min(b(x,Q(1,2)),1-b(x,Q(1,2)))>0
    print('band inputs and certified actions PASS',len(D))
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    audit(json.loads((Path(__file__).resolve().parent/'evidence'/'cylinders.json').read_bytes()))
