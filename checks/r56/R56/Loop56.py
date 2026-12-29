"""Generate difference-constraints certificates and a clamped positive rational shell."""
from fractions import Fraction as Q
from pathlib import Path
import json
def constraints(d,r):
    # vertex zero fixed, others lie in [-4,4] relative to zero
    T=[]
    for i,(x,y) in enumerate(zip(d,r)):
        j=(i+1)%4
        T.extend([(i,j,x+y),(j,i,y-x),(0,i,4),(i,0,4)])
    return T
def solve(d,r):
    T=constraints(d,r);v=[Q(0)]*4;prev={}
    for _ in range(4):
        end=None
        for i,(a,b,w) in enumerate(T):
            if v[b]>v[a]+w:
                v[b]=v[a]+w;prev[b]=i;end=b
        if end is None:return dict(levels=[a-v[0] for a in v])
    for _ in range(4):end=T[prev[end]][0]
    x=end;C=[]
    while True:
        i=prev[x];C.append(i);x=T[i][0]
        if x==end:break
    return dict(negative=C[::-1])
def rotate(x,y,i):
    for _ in range(i):x,y=-y,x
    return x,y
def shell(lev):
    R=[]
    for i in range(4):
        p,q=lev[i],lev[(i+1)%4]
        m=[]
        for j,(a,b,w,z) in enumerate([(1,0,1,p),(1,2,3,2*p+q),(2,4,4,2*p+2*q),(0,2,2,2*q)]):
            # cubic elevation, numerators and denominator mass; W=[1,1,4/3,2]
            if j==1:a,b=3,2
            x,y=rotate(Q(a,3 if 0<j<3 else 1),Q(b,3 if 0<j<3 else 1),i)
            m.append((x,y,Q(z,3000 if 0<j<3 else 1000),Q(w,3 if 0<j<3 else 1)))
        R.append(m)
    return R
def make():
    ds=[1]*4;good=[1,1,1,-3]
    jobs=[(ds,[0]*4),(ds,[Q(999,1000)]*4),(ds,[1]*4),(ds,[0,0,0,4]),(good,[0]*4)]
    cases=[]
    for d,r in jobs:
        c=solve(d,r)
        if 'levels'in c:c['middle']=shell(c['levels'])
        cases.append(dict(d=d,r=r,proof=c))
    return dict(anchors='x0=0',cases=cases,
        loops={'lower':['bot+','seamLow+','mid-','seamLow-'],
               'upper':['mid+','seamUp+','top-','seamUp-'],
               'lid':['top+'],'floor':['bot-']})
if __name__=='__main__':
    Path(__file__).with_name('loops.json').write_text(json.dumps(make(),default=str,separators=(',',':')),encoding='ascii')
