"""Replay two full, same-true-weight nets through the 11-bit receiver.
Also check the hard endpoint and a dyadic collision for the continuous contract."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,gzip
from CheckVector43 import A,basis,dot,matrix,read,eligible
from Ask43 import ask
from Search43 import rows,quarter,tensor
if not __debug__:raise RuntimeError
def run():
    p=read('Traces');V=json.loads(gzip.decompress(Path('Continuous43.json.gz').read_bytes()))
    q=read('VectorInput')
    n,t=map(lambda r:list(map(F,r)),q['frame'])
    out=[]
    for s in p['matched']:
        g=s['library'];a=list(map(F,s['coefficients']));w=F(s['w']);P=V['library'][g]
        assert w==F(63,64)and P[1]==4032 and a==[F(x,5120)for x in P[0]]
        H=[tuple(map(F,x))for x in s['net']]
        assert min(x[3]for x in H)>0
        for x,y in product([F(i,3)for i in range(4)],repeat=2):
            u,v=basis(x),basis(y);j=[a*b for a in u for b in v]
            b,c,d=A(a,w,u,v);Y=matrix(n,t,b,c,d)
            h=tuple(dot(j,T)for T in zip(*H))
            assert h==(4*x*d+Y[0]/1000,2*y*d+Y[1]/1000,F(2,25)*x*y*d+Y[2]/1000,d)
        r='';codes=['']*4
        for e in s['answer']:
            z=ask('vector',r);assert z['state']=='ask'
            i=int(z['field'][-1]);v=(a[i]+2)*2**(len(codes[i])+1)/16
            assert v//1%2==int(e)
            codes[i]+=e;r+=e
        state=ask('vector',r)['state']
        if state=='accept':
            assert P[3]<0;R=F(0)
            for tag in P[4]:
                B=tensor(P[0],P[1])
                for y in tag:B=list(zip(*(quarter(C)for C in B)))[int(y)]
                R=max([R]+[F((p+3*d)**2+q*q,d**2)for p,q,d in rows(B)])
            assert R<F(81,4)
        else:
            assert state=='reject' and P[3]>0
            i,j,z=P[4];x=F(i,z);y=F(j,z);assert eligible(x,y)
            b,c,d=A(a,w,basis(x),basis(y));R=(b*b+c*c)/d**2
            assert R>F(121,4)
        out.append([state,s['answer'],codes,str(R)])
    assert out[0][1][:-1]==out[1][1][:-1]and out[0][0]!=out[1][0]
    # Hard-contract continuous cases with actual rather than limiting weights.
    W=F(125,128);v=2*(9+7*W)/9
    assert 0<v<F(22,5) and (v+2).denominator%3==0
    for depth in [1,2,3,4,16,64,120]:
        h=F(16,2**depth);r=(v+2)//h;other=v+min(((r+1)*h-v-2)/2,(4-v)/2)
        assert (other+2)//h==r and v<other<4
        assert 3+9*v/(9+7*W)==5<3+9*other/(9+7*W)
    print('two same-weight paths',out)
    print('non-dyadic threshold',v)
    Path('Matched43.json').write_text(json.dumps(out,indent=1),encoding='utf8')
if __name__=='__main__':run()
