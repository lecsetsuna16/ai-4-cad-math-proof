"""Certified strip scores and finite-menu optimizers. Computations are in micrometres."""
from exact import *
def at(D,t):return tuple(coeff(g,t)for sign,g in D['curves'])
def maxf(D):return tuple(max((sg*(x-coeff(g,t))) for t in (Z,O)for x in (Z,O))**3 for sg,g in D['curves'])
def costs(D,d,active,F):
    e=[u**3/32 if i in active else Z for i,u in enumerate(d)]
    return sum(abs(a)*(prod(F[i]+e[i]for i in ix)-prod(F[i]for i in ix))for ix,a in D['terms'])
def row(D,A,B,F,bins=4):
    W=[abs(a-b) for a,b in zip(A,B)]
    X=sorted(set([Z,O,*A,*B]))
    seq=[]
    for p,q in zip(X,X[1:]):
        ids=[i for i,(a,b)in enumerate(zip(A,B)) if min(a,b)<=p and q<=max(a,b)]
        # Split only the proof, not the geometry. Bounds increase under strip inclusion.
        bound=Z
        if ids:
            for k in range(int(p*bins),min(bins,int(q*bins)+1)):
                lo,hi=R(k,bins),R(k+1,bins)
                l,r=max(p,lo),min(q,hi)
                if r<=l:continue
                coeffs={i:Z for i in ids}
                for ix,v in D['terms']:
                    for i in ix:
                        if i not in ids:continue
                        t=abs(v)
                        for j in ix:
                            if i==j:continue
                            sign=D['curves'][j][0]
                            t*=max(Z,sign*((hi if sign>0 else lo)-B[j]))**3+W[j]**3/64
                        coeffs[i]+=t*W[i]/8
                mid=sum(coeffs[i]*(A[i]+B[i])for i in ids)/(2*sum(coeffs.values()))
                t=min(r,max(l,mid))
                val=sum(coeffs[i]*(t-min(A[i],B[i]))*(max(A[i],B[i])-t)for i in ids)
                bound=max(bound,val)
        seq.append((p,q,ids,bound))
    return seq
def summary(D,T):
    assert T[0]==0 and T[-1]==1 and all(a<b for a,b in zip(T,T[1:]))
    F=maxf(D);Y=[at(D,t) for t in T];U=set([Z,O]);V=[];J=0
    for a,b in zip(Y,Y[1:]):
        R0=row(D,a,b,F);V.append(R0);U.update(a);U.update(b)
    m=len(V);nx=len(U)-1;cells=sum(map(len,V));r,s=D['degree']
    cap=max(v[3] for w in V for v in w)
    for p,q in zip(V,V[1:]):
        j={x[0]for x in p};k={x[0]for x in q};J+=len(j^k)
    return dict(cuts=T,m=m,local=cells,grid=nx*m,nx=nx,Tnodes=J,local_cp=cells*(r+1)*(s+1),
        grid_cp=(2+nx*(r-1))*(2+m*(s-1)),cap=cap,
        crude=max(costs(D,[abs(c-d)for c,d in zip(a,b)],range(len(F)),F)for a,b in zip(Y,Y[1:])))
def closest(fun,t,N=4096):
    lo=0;hi=N
    assert fun(Z)<=t<=fun(O)
    while hi>lo+1:
        k=(lo+hi)//2
        if fun(R(k,N))>t:hi=k
        else:lo=k
    return min([R(lo,N),R(hi,N)],key=lambda u:abs(fun(u)-t))
def policy(D,m,name):
    if name=='uniform':return [R(i,m)for i in range(m+1)]
    def F(t):return sum(sg*(c[0]-coeff(c,t)) for sg,c in D['curves'])
    assert name in ('projection','paired')
    T=[closest(F,F(O)*i/m) for i in range(m+1)]
    if name=='paired':
        assert D['g']==[3*O/4,-O/4,-O/4]and D['h']==[O/4,O/4,O/4]
        for i in range(1,(m+1)//2):
            # Rational circle through (1,3), parameter k=(3-b)/(a-1).
            # a=1+2(3k-1)/(1+k^2) on k in [1/3,1].
            def left(t):
                k=(1+2*t)/3
                return (3*k-1)/(1+k*k)
            a=closest(left,T[i],4096);k=(1+2*a)/3
            T[i]=left(a);T[m-i]=1-k*T[i]
            assert coeff(D['g'],T[i])==coeff(D['h'],T[m-i])
    return T
def menu(D,tau,N,extra=()):
    assert 0<tau and 2<=N<=256
    assert all(0<z<1 for z in extra)
    T=sorted(set([R(i,N)for i in range(N+1)]+list(extra)));V=[at(D,t) for t in T];F=maxf(D)
    n=len(T);E=[[]for i in range(n)];seen=0
    for i in range(n-1):
        for j in range(i+1,n):
            rows=row(D,V[i],V[j],F);seen+=1
            if max(c[3]for c in rows)>tau:break
            E[i].append((j,len(rows)))
    return T,V,E,seen
def optimize(D,tau,N,extra=()):
    T,V,E,seen=menu(D,tau,N,extra);n=len(T)
    reach=[None]*n;reach[0]=(0,0,[0])
    for i in range(n):
        if reach[i] is None:continue
        c,m,path=reach[i]
        for j,w in E[i]:
            a=(c+w,m+1,path+[j])
            if reach[j] is None or a<reach[j]:reach[j]=a
    stats=dict(N=N,candidates=n,tested=seen,admissible=sum(map(len,E)),tau=tau)
    if reach[-1] is None:return dict(stats=stats)
    def S(path):return summary(D,[T[i]for i in path])
    result=dict(local=S(reach[-1][2]),stats=stats)
    # Retain only levels with repeated X boundaries in the mask. Others are additive.
    counts={}
    for v in V:
        for c in set(v):counts[c]=counts.get(c,0)+1
    dupl=[c for c,j in counts.items()if j>1];stats['repeated']=len(dupl)
    if len(dupl)>10:return result
    masks=[sum(1<<dupl.index(x) for x in set(v) if x in dupl) for v in V]
    w=[len(set(v))-mask.bit_count() for v,mask in zip(V,masks)]
    A=[{} for _ in T];A[0][(0,masks[0])]=(w[0],[0])
    for i in range(n):
        for (m,h),(c,path)in A[i].items():
            for j,_ in E[i]:
                key=m+1,h|masks[j];val=c+w[j]
                if key not in A[j]or val<A[j][key][0]:
                    A[j][key]=val,path+[j]
    stats['states']=sum(map(len,A));r,s=D['degree']
    def compare(m,x):return (m*x,(2+x*(r-1))*(2+m*(s-1)))
    finals=[(*compare(m,1+h.bit_count()+c),p)for (m,h),(c,p)in A[-1].items()]
    for index,lab in enumerate(['grid','grid_cp']):
        ans=min(finals,key=lambda z:(z[index],z[1-index]))
        result[lab]=S(ans[2])
        assert result[lab][lab]==ans[index]
    return result
def decide(rec,task):
    from readnet import locate
    try:
        D=locate(rec);tau=R(task['tau']);mode=task['layout'];budget=task['budget']
        assert type(budget)==int and budget>0 and tau>=0
        assert len(task['degree'])==2 and all(type(i)==int and i>0 for i in task['degree'])
        if mode=='atlas':
            if not (task['boundary']=='transport' and task['interior']=='G1' and
                D['g']==[3*O/4,-O/4,-O/4] and D['h']==[O/4,O/4,O/4] and
                all(a[1][0]==b[0]for a,b in zip(D['curves'],[D['g'],D['h']])) and
                len(D['curves'])==2 and D['degree'][0]<=min(task['degree'])and budget>=16):
                return dict(status='unknown',why='atlas_contract')
            return dict(status='pass',why='atlas',upper=0,used=16)
        if tau==0:return dict(status='unknown',why='zero_tolerance')
        assert mode in ('local','local_cp','grid','grid_cp')and task['boundary'] in ('value','jet1')
        assert task['interior']=='C1'
        if task['degree'][0]<6 and not D['w']:
            top=at(D,O);X=sorted({Z,O,*top})
            for l,r in zip(X,X[1:]):
                act={i for i,(sg,_) in enumerate(D['curves'])if sg*((l+r)/2-top[i])>0}
                if sum(c for ix,c in D['terms']if len(ix)==2 and set(ix)<=act):
                    return dict(status='impossible',why='sixth_degree_boundary',interval=[l,r])
        if not all(a<=b for a,b in zip(D['degree'],task['degree'])):return dict(status='unknown',why='degree_template')
        N=task['N']
        assert type(N)==int and len(task['degree'])==2
        menu=optimize(D,tau,N,list(map(R,task.get('extra',[]))))
    except (AttributeError,AssertionError,ValueError,IndexError,TypeError,KeyError,ZeroDivisionError,StopIteration):
        return dict(status='unknown',why='outside_input_contract')
    a=menu.get('local'if mode=='local_cp'else mode)
    if a is None:return dict(status='unknown',why='no_path_or_state_limit',stats=menu['stats'])
    return dict(status='pass' if a[mode]<=budget else 'unknown',why='sufficient' if a[mode]<=budget else 'budget_for_template',
                minimum_in_menu=a[mode],selected=a,stats=menu['stats'],degree=D['degree'])
