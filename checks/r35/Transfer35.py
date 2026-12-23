"""Post-freeze exact refinement. A local puncture is dangerous only if
the other inequalities allow the SAME code on both sides. Physical menus,
not the union of gain intervals. Counts for all distinct-strip triples."""
from Batch35 import *
from Intervals35 import *
from time import perf_counter

def relevant(args,short=False):
    P,I,e,R=args
    C=list(dependencies(P,R))
    Q=[(d,set(i for i,v in d[3])) for d in C]
    return sorted(Q,key=lambda p: (len(p[1]),abs(p[0][1])))

def local(cutval,L,H0,z,strict):
    return L<z<=H0 if strict else L<=z<H0

def sweep(d):
    M,gap=build(d);T=types(M);I=d['interval'];P=dom(d);e=d['eta_um']
    B={p:menu_codes(P,I,e,r) for p,r in M.items()}
    records=[];prefixes=0;extensions=0
    total=Counter()
    def fast(I,C,B,K,proj,mid):
        V=proj
        for d in C:
            b,a=d[:2];z,st=level(d,B,K)
            if not (a or b):
                if z<0 or (z==0 and st):return []
            else:
                V=cap(V,allowed(I,z,-b,-a,st))
                if not V or cmp(V[0][0],mid)>=0 or cmp(V[-1][2],mid)<=0:return []
        return V
    for labels in combinations(sorted(T),3):
        sets=[T[i] for i in labels]
        R=[M[L[0]]for L in sets]
        Q=relevant((P,I,e,R))
        ns=math.prod(map(len,sets))
        potential=set();partial=set();bad={};checks=0
        for dep,J in Q:
            b,a,c,S,op,ray=dep
            if kind(I,b,a)!='peak':continue
            top=-b*b/(4*a);bottom=max(qr(Z,b,a,x) for x in I);mid=-b/(2*a)
            A=sorted(J);L=[j for j in range(3) if j not in J]
            short=[f for f,Y in Q if Y<=J]
            extra=[f for f,Y in Q if not Y<=J]
            for ps in product(*(sets[i] for i in A)):
                bands={i:B[p] for i,p in zip(A,ps)}
                sub=dict(zip(A,ps))
                danger=[]
                for i,w in S:
                    danger.append([(k,term(w,v),v[2])for k,v in bands[i].items()])
                if c+sum(min(t[1]for t in opts)for opts in danger)>top:continue
                if c+sum(max(t[1]for t in opts)for opts in danger)<bottom:continue
                for tup in product(*danger):
                    z=c+sum(t[1] for t in tup)
                    if not local(dep,bottom,top,z,op or any(t[2]for t in tup)):continue
                    k={i:t[0]for (i,_),t in zip(S,tup)}
                    assert len(k)==len(S)
                    pending=[]
                    for suffix in product(*(sets[j]for j in L)):
                        U=sub|dict(zip(L,suffix));Y=tuple(U[t]for t in range(3))
                        if Y not in bad:pending.append(Y)
                    potential.update(pending)
                    if not pending:continue
                    checks+=1; prefixes+=1
                    proj=intersect(I,short,bands,k)
                    if not (proj and cmp(proj[0][0],mid)<0 and cmp(proj[-1][2],mid)>0):continue
                    partial.update(pending)
                    for p in pending:
                        fullB=tuple(B[q]for q in p)
                        for extraK in product(*(fullB[j]for j in L)):
                            K=k|dict(zip(L,extraK));extensions+=1
                            G=fast(I,extra,fullB,K,proj,mid)
                            if G and cmp(G[0][0],mid)<0 and cmp(G[-1][2],mid)>0:
                                assert not cap(G,[(mid,True,mid,True)])
                                bad[p]=[tuple(K[i]for i in range(3)),mid,display(G)];break
        counts=dict(total=ns,bound_risk=len(potential),same_sides=len(partial),real_gaps=len(bad))
        total.update(counts);records.append(dict(types=labels,counts=counts,checks=checks,
            first=list(bad.items())[:1]))
    return dict(totals=dict(total),prefixes=prefixes,extensions=extensions,table=records)
def main():
    out={}
    for name in ['base','symmetric']:
        tic=perf_counter();z=sweep(suites()[name]);out[name]=z
        print(name,z['totals'],z['prefixes'],z['extensions'],round(perf_counter()-tic,3),flush=True)
    put('Sweep35.json',out)
if __name__=='__main__':main()
