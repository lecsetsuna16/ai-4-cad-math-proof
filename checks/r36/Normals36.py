"""Compress R35 proof templates after scalar cuts. No sampled frequency weights."""
from Audit35in36 import *
from collections import defaultdict
import sys
@lru_cache(None)
def cached(R):
    H=[r[3:] for r in R]
    assert dot(H[0],cross(H[1],H[2]))!=0
    raw=dict(planes(H));a=[(n,z)for n,z in raw.items() if min(n)>=0]
    assert len(raw)==22 and len(a)==11 and all(raw[neg(n)]==v for n,v in a)
    return sorted(a,key=lambda x:(sum(t!=0 for t in x[0]),x[0]))
def supports(R):return cached(tuple(R))
def decide(R,P,K,probes=None):
    little=big=True
    for i,(n,support) in enumerate(supports(R)):
        if probes is not None and i not in probes:continue
        strict=any(a and k%2 for a,k in zip(n,K))
        v=[ends(j,k)for j,k in zip(P,K)]
        low=dot(n,tuple(x[0]for x in v))-dot(n,dval(R,-g))-support
        high=dot(n,dval(R,g))-support-dot(n,tuple(x[1]for x in v))
        little&=(low<0 if strict else low<=0)
        big&=(high<0 if strict else high<=0)
    return ['impossible','pass','reject','ambiguous'][int(little)+2*int(big)]
def test(R,Y):
    A=supports(R)
    base=3
    M=[];sL=dval(R,-g);sH=dval(R,g)
    # Include scalar bounds as the first three directions. Codes -1..5
    # contain every legal readout. Keep only those that can occur on both sides.
    for i in range(3):
        n=E[i];J=dict(A)[n];L=[]
        for j,k in product(Y[i],range(-1,6)):
            l,u=ends(j,k)
            if l>sL[i]+J or u<sH[i]-J:continue
            if k%2 and (l==sL[i]+J or u==sH[i]-J):continue
            L.append((j,k,l,u))
        M.append(L)
    C=[]
    for n,support in A[base:]:
        r=dot(n,sL)+support;t=dot(n,sH)-support
        D=lcm(r.denominator,t.denominator,*(a.denominator for col in M for _,_,l,u in col for a in (l,u)))
        scaled=[[(int(w*l*D)*4+int(w!=0 and k%2==1),int(w*u*D)*4-int(w!=0 and k%2==1))
                for j,k,l,u in col] for col,w in zip(M,n)]
        C.append((*scaled,int(r*D)*4,int(t*D)*4))
    hits={};cuts=defaultdict(set)
    tested=0
    for p,q,r in product(*(range(len(s)) for s in M)):
        x,y,z=M[0][p],M[1][q],M[2][r];J=x[0],y[0],z[0]
        if J in hits:continue
        mask=0;tested+=1
        for i,(aa,bb,cc,l,u) in enumerate(C):
            a,b,c=aa[p],bb[q],cc[r]
            if a[0]+b[0]+c[0]>l or a[1]+b[1]+c[1]<u:mask|=1<<i
        if not mask:hits[J]=(x[1],y[1],z[1])
        else:cuts[J].add(mask)
    pool={t for j in cuts if j not in hits for t in cuts[j]}
    candidates=sorted(range(1<<len(C)),key=lambda v:(v.bit_count(),v))
    K=next(m for m in candidates if all(m&v for v in pool))
    ids=[i+3 for i in range(len(C)) if (1<<i)&K]
    return dict(n=A,extra=ids,mask=K,pool=sorted(pool),tested=tested,overlaps=sorted(hits))
def run():
    rows,M=menu();S=json.loads(Path('Audit36.json').read_text());out=[]
    for v in S['full']:
        X=v['types'];R=[rows[i]for i in X]
        t=test(R,[M[i] for i in X]);A=t['n']
        assert t['overlaps']==[tuple(q['j'])for q in v['pairs']]
        print(X,'remaining directions',t['extra'],'masks',len(t['pool']),'conflict',len(t['overlaps']))
        out.append(dict(bands=X,**t))
    # Find a safe triple where a raw sum cannot decode. Actual endpoints.
    found=None
    for d in out:
        X=d['bands'];R=[rows[i]for i in X]
        avoid=set(d['overlaps'])
        # Integer tables of exact same-side feasibility at s=-g and +g.
        level=[(0,0,0)]
        D=lcm(100000,*(v.denominator for j in range(1,16) for k in range(-1,6) for v in ends(j,k)))
        tab={(j,k):(int(ends(j,k)[0]*D),int(ends(j,k)[1]*D)) for j in range(1,16)for k in range(-1,6)}
        for s in (-g,g):
            rules=[]
            for n,z in supports(R):
                a=dot(n,dval(R,s));rules.append((n,(a-z)*D,(a+z)*D))
            level.append(rules)
        for J in product(*(M[i] for i in X)):
            if J in avoid:continue
            for z in (5,6):
                choices=[None,None]
                for i,j in product(range(-1,6),repeat=2):
                    k=z-i-j
                    if not -1<=k<=5:continue
                    K=i,j,k;F0=[tab[t] for t in zip(J,K)]
                    for t in range(2):
                        if choices[t] is not None:continue
                        for n,l,u in level[t+1]:
                            A=n[0]*F0[0][0]+n[1]*F0[1][0]+n[2]*F0[2][0]
                            B=n[0]*F0[0][1]+n[1]*F0[1][1]+n[2]*F0[2][1]
                            if A>u or B<l or (A==u or B==l) and any(a and v%2 for a,v in zip(n,K)):break
                        else:choices[t]=K
                    if all(choices):break
                if all(choices):
                    K,L=choices
                    assert decide(R,J,K)=='pass' and decide(R,J,L)=='reject'
                    found=dict(X=X,common_y=J,low=[K,witness(R,J,K,-g)],high=[L,witness(R,J,L,g)])
                    break
            if found:break
        if found:break
    assert found
    print('same raw sum',found)
    Path('Normals36.json').write_text(json.dumps(dict(templates=out,same_sum=found),indent=1,default=str))
if __name__=='__main__':
    if len(sys.argv)==7:
        rows,M=menu();j=tuple(map(int,sys.argv[1:4]))
        assert all(v in M[i] for i,v in zip([3,1,5],j))
        print(decide([rows[i]for i in [3,1,5]],j,tuple(map(int,sys.argv[4:]))))
    elif len(sys.argv)==4:
        rows,M=menu();print(decide([rows[j]for j in [3,1,5]],(8,8,8),tuple(map(int,sys.argv[1:]))))
    else:run()
