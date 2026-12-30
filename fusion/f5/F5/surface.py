from algebra import *
def positives(H,p,q,depth):
    # One proof leaf per quadrant path. Independent of whether geometric weights are positive.
    leaves=[]
    def work(A,key):
        w=[r[3]for r in A]
        if min(w)>0:leaves.append([key,min(w)]);return
        if min(w[0],w[-1],w[q],w[-q-1])<=0:
            leaves.append([key,'nonpositive_vertex']);return
        if len(key)>=depth:leaves.append([key,'unresolved']);return
        for i,C in enumerate(facets(A,p,q)):work(C,key+str(i))
    work(H,'')
    return leaves
def derivative_bounds(P,box,w):
    N=P[:3];W=P[3]
    a,b,c,d=box;J=[]
    for k in range(2):
        vals=[]
        for H in N:
            f=minus(prod2(partial(H,k),W),prod2(H,partial(W,k)))
            h=change(f,a,b-a,c,d-c)
            C=coeff2(h,*deg(h));vals.append([min(C),max(C)])
        J.append(vals)
    return J
def jump(k,t,F0,F1):
    # order of vanishing in the normal direction; None means a polynomial identity
    trans=lambda P:change(P,t if k==0 else Z,O,t if k else Z,O)
    diff=[trans(minus(b,a))for a,b in zip(F0,F1)]
    J=[trans(minus(prod2(F1[i],F0[3]),prod2(F0[i],F1[3])))for i in range(3)]
    order=lambda A:min((ij[k]for p in A for ij in p),default=None)
    v=order(J);z=order(diff)
    lead=[sparse({ij:x for ij,x in P.items()if ij[k]==v})for P in J]
    return dict(axis=k,at=t,Horder=z,order=v,lead=lead)
def extract(A):
    p,q=A['degree'];T,V=[list(map(F,v))for v in A['knots']]
    M=A['controls'];n=len(M);m=len(M[0])
    req(all(len(v)==m for v in M) and all(len(t)==4 for r in M for t in r),'control_shape')
    a,b=spans(p,T,n),spans(q,V,m)
    direction=A['direction']
    req(direction in ([1,1],[1,-1],[-1,1],[-1,-1]),'directions_are_chart_signs')
    sc={'mm':O,'um':F(1,1000)}[A['unit']]
    H=[[(F(x)*F(w)*sc,F(y)*F(w)*sc,F(z)*F(w)*sc,F(w))for x,y,z,w in r]for r in M]
    U0=[u for _,u,_ in a]+[a[-1][2]];V0=[v for _,v,_ in b]+[b[-1][2]]
    req([list(map(F,x))for x in A['domain']]==[[T[p],T[n]],[V[q],V[m]]],'domain_mismatch')
    ra=[basis(p,T,n,i)for i,_,_ in a];rb=[basis(q,V,m,i)for i,_,_ in b]
    depth=A.get('weight_depth',4);req(type(depth)==int and 0<=depth<=7,'weight_depth')
    powers={};blocks=[];edges=[];terms=[]
    for i,B in enumerate(ra):
        for j,C in enumerate(rb):
            P=[{}for _ in range(4)]
            for z,d in B.items():
                for h,e in C.items():
                    for k,x in enumerate(d):
                        for l,y in enumerate(e):
                            for zz,t in enumerate(H[z][h]):
                                P[zz][k,l]=P[zz].get((k,l),Z)+x*y*t
            P=[plus(f)for f in P];powers[i,j]=P
            rect=[U0[i],U0[i+1],V0[j],V0[j+1]]
            net=grid(P,rect,p,q)
            pr=positives(net,p,q,depth)
            good=all(type(x)==F for _,x in pr)
            wb=[min(x for _,x in pr),max(h[3]for h in net)]if good else None
            mapping=[[rect[2*k+(direction[k]<0)],direction[k]*(rect[2*k+1]-rect[2*k])] for k in range(2)]
            blocks.append(dict(index=[i,j],box=rect,directed_uv=mapping,raw=[a[i][0],b[j][0]],H=net,weight=wb,proof=pr,
                              derivative=derivative_bounds(P,rect,wb)if good else None))
            if i:edges.append(dict(jump(0,U0[i],powers[i-1,j],P),span=[V0[j],V0[j+1]],index=[i,j]))
            if j:edges.append(dict(jump(1,V0[j],powers[i,j-1],P),span=[U0[i],U0[i+1]],index=[i,j]))
            d1=powers.get((i-1,j),[{}]*4);d2=powers.get((i,j-1),[{}]*4);d3=powers.get((i-1,j-1),[{}]*4)
            Aij=[change(minus(plus(r,w),plus(s,t)),U0[i],O,V0[j],O)for r,s,t,w in zip(P,d1,d2,d3)]
            if any(Aij):terms.append(dict(index=[i,j],origin=[U0[i],V0[j]],coeff=list(map(sparse,Aij))))
    W=all(t['weight']for t in blocks)
    cont=W and all(e['order']!=0 for e in edges)
    status=dict(positive_controls=all(w>0 for r in H for *_,w in r),
       denominator='positive' if W else 'not_strictly_positive' if any(v=='nonpositive_vertex'for t in blocks for _,v in t['proof']) else 'unknown',
       continuous='proved' if cont else ('jump' if W else 'unknown'),embedding='unknown',L=None,projected_margin=None)
    if cont:
        steps=[];margins=[]
        for t in blocks:
            d,D=t['weight'];J=t['derivative']
            steps.append(sum(max(abs(k),abs(l)) for u in J for k,l in u)/d**2)
            off=max(abs(sum(w))for w in product(J[0][1],J[1][0]))/2
            margins.append((min(J[0][0][0],J[1][1][0])-off)/D**2)
        status['L']=max(steps)
        if min(margins)>0:
            status.update(embedding='xy_strong_monotone',projected_margin=min(margins))
    record=dict(degree=[p,q],direction=direction,U=U0,V=V0,unit='mm',blocks=blocks,terms=terms,jumps=edges,
                status=status,aliases='not_assumed' if not any(A.get('periodic',[]))else 'unresolved_periodic')
    return record,powers
