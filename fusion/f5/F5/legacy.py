"""Read-only amended F4 CLI replay and a bounded enumeration fallback for this one synthetic case."""
from fractions import Fraction as Q
from pathlib import Path
import tempfile,subprocess,json,sys
here=Path(__file__).resolve().parent/'old'
def run():
    req=json.loads((here/'stress-input.json').read_bytes())
    p=dict(req,N=64,extra=['23/65','5/8','54/65'])
    a=dict(layout='atlas',budget=16,degree=[6,6],tau=0,boundary='transport',interior='G1')
    with tempfile.TemporaryDirectory()as tmp:
        for i,t in enumerate([p,a,req]):
            output=Path(tmp)/('o%d.json'%i)
            r=subprocess.run([sys.executable,'-B','-E','-X','utf8',str(here/'build.py'),str(here/'source.json'),'pair',str(output)],
                input=json.dumps(t).encode(),capture_output=True,cwd=tmp)
            assert r.returncode==0,r.stderr
            out=json.loads(output.read_bytes())
            assert out['status']==['pass','pass','unknown'][i]
            print('F4 corrected CLI',i,out['status'],out['why'])
        assert out['stats']['repeated']==14 and out['stats']['candidates']==21
    T=sorted(set([Q(i,8)for i in range(9)]+list(map(Q,req['extra']))))
    def xs(t):return {(3-t-t*t)/4,(1+t+t*t)/4}
    def score(a,b):
        p,r=(3-a-a*a)/4,(3-b-b*b)/4
        w=p-r
        A=sorted(set([Q(i,4)for i in range(5)])|xs(a)|xs(b));m=Q(0)
        for u,v in zip(A,A[1:]):
            k=int(2*(u+v));left=Q(k,4);right=left+Q(1,4)
            C=12500+Q(3125,2)*(max(0,1-r-left)**3+w**3/64)
            D=12500+Q(3125,2)*(max(0,right-r)**3+w**3/64)
            def f(x):
                return w*(C*max(0,(x-r)*(p-x))+D*max(0,(1-x-r)*(p+x-1)))/8
            c=f(u);d=f(v);e=f((u+v)/2)
            h=2*(c+d-2*e);j=d-c-h
            m=max(m,c,d)
            if h<0 and 0<j<-2*h:m=max(m,c-j*j/(4*h))
        return m
    E={(a,b):score(a,b) for b in T for a in T if a<b}
    assert len(E)==210 and sum(v<=1 for v in E.values())==91
    sol=[]
    def go(P):
        a=P[-1];m=len(P)-1
        if a==1:
            n=len(set.union(*(xs(s)for s in P)))+1
            sol.append((m*n,(5*n+2)*(11*m+2),P))
        elif m<5:
            for t in T:
                if t>a and E[a,t]<=1:go(P+[t])
    go([Q(0)])
    G=[Q(0),Q(23,65),Q(5,8),Q(54,65),Q(1)]
    assert (28,1702,G)in sol and min(s[0]for s in sol)==28 and min(s[1]for s in sol)==1702
    # 6 or more bands force nx>=8 and cannot improve either objective.
    print('F4 21 levels, 14 repeated, STATE LIMIT. Independent 210/91, paths through 5 strips',len(sol),
          'min spans/controls 28/1702. cap',max(E[x,y] for x,y in zip(G,G[1:])))
if __name__=='__main__':run()
