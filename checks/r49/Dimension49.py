"""Lower certificates independent of a decision threshold, only public laws used."""
from Tube49 import *
def determinant(rows):
    A=list(map(list,rows));d=F(1)
    for j in range(len(A)):
        i=next((k for k in range(j,len(A)) if A[k][j]),None)
        if i is None:return 0
        if i!=j:A[i],A[j]=A[j],A[i];d=-d
        d*=A[j][j]
        for i in range(j+1,len(A)):
            m=A[i][j]/A[j][j]
            A[i]=[a-m*b for a,b in zip(A[i],A[j])]
    return d
def rankcert(g):
    d=len(g['fields']);P=midpoint(g['prefix'])
    r=[];where=[]
    for i,j in product(range(1,8),repeat=2):
        q=(F(i,8),F(j,8))
        if not Trim(g,None).keep(q):continue
        a,b=[basis(vec(t),k,x) for t,k,x in zip(g['knots'],g['deg'],q)]
        Z={int(k):tuple(sum(x*y*row[l] for (x,y),row in zip(product(a,b),map(vec,M))) for l in range(4))
           for k,M in g['terms'].items()}
        def jac(t):
            def h(k):return coeff(k^t,P) if k&t==t else 0
            return tuple(sum(h(k)*v[w] for k,v in Z.items()) for w in range(4))
        Y=jac(0)
        for h in range(3):
            row=[(v[h]*Y[3]-v[3]*Y[h])/Y[3]**2 for v in map(jac,[1<<i for i in range(d)])]
            rows=r+[row]
            gram=[[sum(a*b for a,b in zip(s,t)) for s in rows] for t in rows]
            if determinant(gram):
                r=rows;where.append((q,h))
            if len(r)==d:return dict(parameters=P,rows=r,addresses=where,det=determinant(r))
    return dict(status='unproved')
def packed(g):
    out=[]
    for flag,count,step,q in [(0,5,F(1023,4096),(F(9,64),F(15,64))),
                              (1,4,F(341,1024),(F(55,64),F(3,4)))]:
        A=[(F(1,4),F(1,4),step*i) for i in range(count)]
        assert all(0<=x<1 for a in A for x in a) and Trim(g,flag).keep(q)
        Z=[delta(g,actual(g,a),q) for a in A]
        D=min(sum((x-y)**2 for x,y in zip(s,t)) for i,s in enumerate(Z) for t in Z[:i])
        assert D>F(2,5)**2
        out.append(dict(cut=flag,points=A,q=q,minimum2=D))
    return out
