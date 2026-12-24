"""Independent dynamic program and rational closed-vertex test for the continuous example."""
from functools import lru_cache
from itertools import combinations
from fractions import Fraction as F
import json,pathlib
def need(t):return (4*t/(1+t)-1)
def check(file):
    o=json.loads(pathlib.Path(file).read_bytes());names=o['menu']
    rates=o['bill']
    S={k:(need(F(t)),F(d))for k,t,d in o['map']}
    assert S=={'mid':(0,F(1,2)),**{f'r{i}':(F(i,4)-1,2)for i in range(9)}}
    assert len(names)==30 and set(names)==set(S)|{f'z{i+1}'for i in range(20)}
    assert all(rates[k]==(2 if k in ('r0','r8')else 1)for k in names)
    words=[];y=[]
    for x,v,z in o['rows']:
        x=F(x);v=F(v);z=list(map(F,z));assert max(abs(x),abs(v))<=F(3,4)and max(map(abs,z))<=1
        # chart check at all menu addresses including clamped endpoints
        word={}
        for k in names:
            a,d=S.get(k,(F(0),F(1)));t=(1+a)/2
            u=t/(2-t);assert need(u)==a
            b=z[int(k[1:])-1]if k.startswith('z')else F(0)
            f=F(5)+x+a*v+(1-a*a)*(b-2)/4
            word[k]=round(f/d)
        words.append(word)
        y.append('pass' if x+abs(v)<=0 else 'reject')
    @lru_cache(None)
    def optimum(I):
        if len(set(y[i] for i in I))==1:return 0
        v=100
        for n in names:
            branches={words[i][n] for i in I}
            if len(branches)>1:v=min(v,rates[n]+max(optimum(tuple(i for i in I if words[i][n]==b))for b in branches))
        return v
    def consistent(path,wrong):
        # Only the first ten sensors are used by the proposed trees.
        # Relax all strict signs; an open row is satisfiable iff some
        # vertex is strict on it. Their barycentre satisfies them jointly.
        T=[(i,j,F(3,4),False)for i,j in ((1,0),(-1,0),(0,1),(0,-1))]
        for n,r in path:
            a,d=S[n];base=(9+a*a)/2
            T.extend([(1,a,d*(r+F(1,2))-base,r%2),(-1,-a,base-d*(r-F(1,2)),r%2)])
        T+=wrong
        pts=[]
        for (a,b,c,_),(e,f,g,_)in combinations(T,2):
            h=a*f-b*e
            if h:
                x=F(c*f-b*g,h);z=F(a*g-c*e,h)
                if all(i*x+j*z<=k for i,j,k,t in T):pts.append((x,z))
        return bool(pts)and all(not t or any(i*x+j*z<k for x,z in pts)for i,j,k,t in T)
    def leaves(T,path=[],missing=False):
        if isinstance(T,str):
            yield path,T,missing
        else:
            n,J=T;M=dict(J);assert n not in dict(path)and n in S
            for w in (range(8,11)if n=='mid'else [2,3]):
                yield from leaves(M.get(w,'pass'),path+[[n,w]],missing or w not in M)
    for t in o['log']:
        n=t['n'];L=list(leaves(t['tree']))
        assert max(sum(rates[k]for k,r in path)for path,_,_ in L)==t['value']==optimum(tuple(range(n)))
        for i in range(n):
            match=[a for p,a,missing in L if all(words[i][k]==w for k,w in p)]
            assert match==[y[i]]
        if n<len(y):
            assert t['source']==o['rows'][n] and t['label']==y[n]
            assert any(p==t['path']and m==t['unseen']and a!=y[n]and all(words[n][k]==w for k,w in p)for p,a,m in L)
        else:
            assert t['value']==4
            for path,a,_ in L:
                opposite=[[(1,-1,0,0),(1,1,0,0)]]if a=='reject'else [[(-1,j,0,1)]for j in (-1,1)]
                assert all(not consistent(path,d)for d in opposite)
    print(file,len(words),'rows. DP, all replies and exact closed-vertex test passed.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    check('Lazy39.json');check('Ordered39.json')
