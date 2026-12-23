"""Additional post-freeze lower certificate. Each path gets two complete sources.
Only the finite candidates are used for the adversary, never for signing safety."""
from Generate34 import cases
from Choose34 import *
from Lab34 import reach
from collections import defaultdict
from time import perf_counter
def examine(d,N=20):
    assert d['contract']=='hard'
    pr=domain(d); e=d['noise_um']/d['step_um']
    M=table(d); R=list(dict.fromkeys(M.values()))
    points=[next(p for p in M if M[p]==a) for a in R]
    K=[defaultdict(lambda:[0,0]) for a in R]
    P=[]
    for i,j in product(range(-N,N+1),repeat=2):
        u,v=F(i,N),F(j,N)
        if legal(pr,u,v):P.append([u,v])
    P+=verts(pr)
    # Post-freeze refinement. Add both edges of the strip on a finer rational library.
    assert pr[0]==1
    for k in range(-240,241):
        v=F(k,240);w=pr[1]
        P.extend([(max(-O,v-w),v),(min(O,v+w),v)])
    P=list(dict.fromkeys(map(tuple,P)))
    for j,s in enumerate([H-d['gamma'],H+d['gamma']]):
        for i,(u,v) in enumerate(P):
            for a,r in enumerate(R):
                l,h=reach(r,e,(s,u,v))
                for k in range(l,h+1): K[a][k][j]|=1<<i
    moves=[{k:(l,h)for k,(l,h) in Y.items() if l and h} for Y in K]
    paths=[];gaps=[]
    for i,Q in enumerate(moves):
        failures=[]
        for r,(a,b) in sorted(Q.items(),key=lambda t:-min(x.bit_count() for x in t[1])):
            branch=[]
            for j,D in sorted(enumerate(moves),key=lambda p:len(p[1])):
                test=next(((k,(a&x).bit_length()-1,(b&y).bit_length()-1) for k,(x,y) in D.items() if a&x and b&y),None)
                if test is None:
                    failures.append([r,points[j]]);break
                branch.append([j,*test])
            else:
                paths.append([i,r,branch]);break
        else:gaps.append([points[i],failures])
    return dict(library=P,points=points,branches=paths,unproved=gaps)
if __name__=='__main__':
    d=cases()['wide']
    check=examine(d)
    print(len(check['branches']),len(check['points']),len(check['library']))
    assert not check['unproved']
    put('Paths34.json',check)
