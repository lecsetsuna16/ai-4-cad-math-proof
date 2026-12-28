"""Reconstruct full homogeneous nets, absolute prefixes and strict counterexamples."""
from Select45 import *
def load(k):return json.loads(gzip.decompress(Path(k+'.json.gz').read_bytes()))
def source(a,b,c,offset):
    # The registered homogeneous XYZ are computed from the same (a,b,c) as every query.
    net=[]
    for i,j in product(range(3),repeat=2):
        x,y=F(i,2),F(j,2);x2=int(i==2);y2=int(j==2)
        D=1+a*x+b*y
        old=5*D+2*(a*x+b*y)-x2-y2-c
        v=offset[P.index((i,j))]if (i,j)in P else [0,0,0]
        h0=[4000*(x+a*x2+b*x*y),2000*(y+a*x*y+b*y2),80*(x*y+a*x2*y+b*x*y2)+old]
        net.append([*(F(z+D*t)/1000 for z,t in zip(h0,v)),D])
    e=F(35,8)-7+(4+c)/(1+a+b)
    err=max(-F(5,16),min(e,F(5,16)))
    return dict(a=a,b=b,c=c,delta=offset,net=net,err=err)
def simple(z,h,A=F(0),var=True):
    a,b,c,*t=[F(v,U)for v in z];H=[]
    for k,(i,j)in enumerate(P):
        r=A if (i,j)!=(2,0)else min(A,F(1,64))
        H.append([(-1)**i*r if var else r,(-1)**j*r if var else r,t[k]/(1+(a*i+b*j)/2)])
    return source(a,b,c,H)
def absCode(p):
    X,Y,Z,W=p['net'][6]
    # absolute cells after two bits with three different known origins
    return [int((1000*X/W-4000+F(3,32))*16//1),int((1000*Y/W+F(3,32))*16//1),int((1000*Z/W-F(79,32))*F(4,5)//1)]
def check_xyz(g,q):
    u,v=q;A=[(1-u)**2,2*u*(1-u),u*u];B=[(1-v)**2,2*v*(1-v),v*v]
    H=[x*y for x in A for y in B]
    X,Y,Z,W=[sum(j*k for j,k in zip(H,C))for C in zip(*g['net'])]
    return (1000*X/W-4000*u,1000*Y/W-2000*v,1000*Z/W-80*u*v)
def sq(z):return sum(x*x for x in z)
def complete(L,h):
    a,b,c,*t=L
    # A z-only failing source is also valid in XYZ. Give all seven a real
    # nonzero, signed XY move while keeping the complete cut unchanged.
    return simple(L,h,min(F(1,2048),h))
def relax(S,h):
    R=[addr(*q)for q in S];rhs=problem(R,float(h),0)
    # Search the legal side of the curved hole rim. Inputs are the rows, never a true source.
    best=None
    for k in range(-20,21):
        a=F(k,20);X=F(1,4)-(1-a*a)/(16*(1+a*a));Y=F(1,4)+a/(8*(1+a*a))
        q=X,Y;assert keep(*q)
        lam,z=simplex(rhs,obj(addr(*q),.01),len(S))
        z=[round(x*U) for x in z[:10]]
        z=[x+(b-x)//2**25 for x,b in zip(z,anchor)]
        if not valid(z,h)or any(f(z,p)>0 for p in R):continue
        g=simple(z,h,h,False)
        v=sq(check_xyz(g,q))
        if not best or v>best[0]:best=v,q,g
    return best
def near(a,c,t):
    def offset(k,i,j):
        h=F(3,50);r=h if (i,j)!=(2,0)else F(1,64)
        return [(-1)**i*r,(-1)**j*r,t*h]
    return source(a,a,c,[offset(k,i,j)for k,(i,j)in enumerate(P)])
def run():
    rows=[];counts={};proof={}
    for name in ['Grid512','Grid256','Grid128','Grid32','Grid20','Ring32','Ring50','Ring10']:
        T=load(name);h=F(T['h']);Q=[tuple(map(F,p))for p in T['menu']]
        counts[name]=0
        for j,(q,L,m)in enumerate(T['cuts']):
            A=complete(L,h)
            assert sq(check_xyz(A,tuple(map(F,q))))>F(501,100)**2
            A.update(case=name,id=j,cut=m,q=q)
            if absCode(A)==[1,1,1]:counts[name]+=1
            rows.append(A)
        print(name,len(T['cuts']),counts[name])
        if name=='Ring50':
            v,q,g=relax([Q[i]for i in T['chosen']],h)
            print('height-only witness',float(v)**.5,q,absCode(g))
            proof['height']=[q,g]
        if name=='Grid20':
            C=next(i for i in T['chosen']if any([j for j in T['chosen']if m>>j&1]==[i]for p,z,m in T['cuts']))
            j=next(t for t,(_,_,m)in enumerate(T['cuts'])if [p for p in T['chosen']if m>>p&1]==[C])
            proof['missing']=[C,Q[C],j]
            print('delete/restore',proof['missing'])
    proof['prefix']=[near(F(1,4),c,1)for c in (F(7,32),F(7,50))]
    proof['loose']=near(F(53,200),F(47,250),1)
    proof['other']=near(F(1,4),F(5,32),-1)
    proof['xyz_cut']=[source(F(0),F(15,32),F(1,4),[[F(0),F(0),-F(1,20)]]*7),
        source(F(1,4),F(1,4),F(1,5),[[F(1,20),0,0]]*7),
        source(F(1,4),F(1,4),F(1,5),[[0,F(1,20),0]]*7)]
    for s in [*proof['prefix'],proof['loose'],proof['other']]:
        print('shared-example',s['a'],s['c'],absCode(s),float(sq(check_xyz(s,(F(3,10),)*2)))**.5)
    save('Nets45',dict(complete=rows,other=proof))
if __name__=='__main__':run()
