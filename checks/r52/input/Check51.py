"""Source-net verifier for the declared annular vertical graph class. No source builder calls."""
from Edge51 import *
from collections import defaultdict,Counter
from math import comb
import json
class Stop(Exception): pass
def need(b,code,*data):
    if not b:raise Stop(dict(reason=code,details=data))
def disk_test(uses,center,radius,sense):
    dirs=[]
    for u in uses:
        C=u['pc'];need(C['deg']==2 and len(C['H'])==3,'conic-format')
        P=Cpoly(C,Q(1,2));a,b,c=P
        X=sub(a,scale(c,center[0]));Y=sub(b,scale(c,center[1]))
        need(add(sq(X),sq(Y))==scale(sq(c),radius**2),'conic-identity')
        velocity=sub(mul(X,der(Y)),mul(Y,der(X)))
        need(positive(scale(velocity,-u['sign']*sense),Q(0),Q(1)),'conic-speed-or-sense')
        # A quadrant is traced once if both coordinates stay in the corresponding orthant.
        ends=[tuple((x-y)/radius for x,y in zip(cart(P,t),center)) for t in (Q(0),Q(1))]
        need(all(d in ((1,0),(-1,0),(0,1),(0,-1)) for d in ends) and sum(a*b for a,b in zip(*ends))==0,'quadrant')
        need(all(min(bern(scale(f,s+t),Q(0),Q(1)))>=0 for (s,t),f in zip(zip(*ends),[X,Y])),'quadrant-range')
        dirs.append(ends[0 if u['sign']==1 else 1])
    need(len(set(dirs))==len(dirs)==4,'ring-degree')
    need(all(radius<t<1-radius for t in center),'hole-not-inside')
def uvchecks(name,face):
    loops=face['loops']
    need(len(loops) in [1,2] and loops[0],'loop-number',name)
    parts=defaultdict(list);sg=face['sense'];need(sg in (1,-1),'face-orientation',name)
    for j,L in enumerate(loops):
        need(len(L)>=2,'short-loop',name)
        for k,u in enumerate(L):
            need(u['sign'] in (-1,1),'bad-use-sign',name,u['edge'])
            c=u['pc'];need(all(Q(p[-1])>0 for p in c['H']),'pc-weight',name)
            e=V(c['H'][0]);t=V(c['H'][-1])
            r=L[k-1];s=V(r['pc']['H'][-1 if r['sign']==1 else 0])
            ratio=lambda a:tuple(y/a[-1] for y in a[:-1])
            a,b=ratio(e),ratio(t)
            if u['sign']<0:a,b=b,a
            need(a==ratio(s),'pc-chain',name,u['edge'])
            if j:continue
            need(c['deg']==1 and len(c['H'])==2,'linear-outer-required',name)
            need(a!=b,'constant-pcurve',name)
            sides=[i for i in (0,1) if a[i]==b[i] and a[i] in (0,1)]
            need(len(sides)==1,'not-square-side',name,u['edge'])
            h=sides[0];w=a[h];l,m=a[1-h],b[1-h]
            sign=sg*(1 if h==1 else -1)*(1 if w==0 else -1)
            need(sign*(m-l)>0,'wrong-UV-direction',name,u['edge'])
            parts[(h,w)].append((min(l,m),max(l,m)))
    for k in product((0,1),repeat=2):
        z=sorted(parts[k])
        need(z and z[0][0]==0 and z[-1][1]==1 and all(a[1]==b[0] for a,b in zip(z,z[1:])), 'side-cover',name,k)
    if name in ('floor','SW'):
        need(len(loops)==2,'hole-missing',name)
        disk_test(loops[1],(Q(1,4),)*2 if name=='floor' else (Q(1,2),)*2,Q(1,8) if name=='floor' else Q(1,4),sg)
    else:need(len(loops)==1,'unverified-hole',name)
def links(W):
    result={}
    for key,pairs in W.items():
        A=defaultdict(list)
        for a,b in pairs:A[a].append(b);A[b].append(a)
        need(all(len(t)==2 for t in A.values()),'link-valence',key)
        S=set();front=[min(A)]
        while front:
            a=front.pop()
            if a not in S:S.add(a);front.extend(A[a])
        need(len(A)==len(S),'link-disconnected',key,sorted(S),sorted(set(A)-S))
        result[key]=pairs
    return result
def curve_shape(z,dimension):
    p=z['deg'];K=V(z['breaks'])
    need(isinstance(p,int) and p>=1 and K[0]==0 and K[-1]==1 and
         all(a<b for a,b in zip(K,K[1:])) and len(z['H'])==1+p*(len(K)-1)
         and all(len(h)==dimension+1 and Q(h[-1])>0 for h in z['H']),'curve-format')
def topology(g):
    need(g['unit']=='mm' and g['orientation']=='outward','unsupported-unit-or-normal')
    faces=g['faces'];edges=g['edges'];verts=g['vertices'];W=defaultdict(list);U=defaultdict(list)
    for k,e in edges.items():
        Z=e['space'];curve_shape(Z,3);need(len(e['ends'])==2,'edge-end-count');P=list(map(V,Z['H']))
        need(all(h[-1]>0 for h in P),'edge-weight',k)
        for h,i in zip([P[0],P[-1]],e['ends']):
            need(i in verts and tuple(x/h[-1] for x in h[:-1])==V(verts[i]),'edge-endpoint',k,i)
        need(e['ends'][0]!=e['ends'][1],'loop-edge-unsupported',k)
    for name,f in faces.items():
        for L in f['loops']:
            for j,u in enumerate(L):
                curve_shape(u['pc'],2)
                k=u['edge'];b=L[j-1];need(k in edges and b['edge'] in edges,'missing-edge',k)
                U[k].append((name,u))
                st=edges[k]['ends'][int(u['sign']==-1)]
                last=edges[b['edge']]['ends'][int(b['sign']==1)]
                need(st==last,'broken-loop',name,b['edge'],k)
                W[st].append([b['edge'],k])
    A=defaultdict(set)
    for k in edges:
        need(len(U[k])==2,'uses-not-two',k,len(U[k]))
        (a,u),(b,w)=U[k]
        need(u['sign']==-w['sign'],'not-opposite',k)
        if a==b:need(faces[a]['periodic_u'] and u['pc']!=w['pc'],'missing-periodic-copy',k)
        A[a].add(b);A[b].add(a)
    need(set(W)==set(verts),'unused-vertex')
    links(W)
    S=set();front=[min(faces)]
    while front:
        a=front.pop()
        if a not in S:S.add(a);front.extend(A[a])
    need(S==set(faces),'shell-disconnected')
    for k,f in faces.items():uvchecks(k,f)
    chi=len(verts)-len(edges)+sum(2-len(f['loops']) for f in faces.values())
    return U,dict(vertices=len(verts),edges=len(edges),faces=len(faces),uses=sum(map(len,U.values())),chi=chi,
            links=dict(W),neighbors={k:sorted(V) for k,V in A.items()})
def evalrow(f,u,v):
    U,L=map(V,f['breaks']);p,q=f['deg'];i=span(u,U);j=span(v,L)
    x=(u-U[i])/(U[i+1]-U[i]);y=(v-L[j])/(L[j+1]-L[j])
    A=block_eval(f,i,j,x,y)
    return tuple(t/A[-1] for t in A[:3])
def block_eval(f,i,j,x,y):
    p,q=f['deg'];N=block(f,i,j)
    A=[comb(p,k)*x**k*(1-x)**(p-k) for k in range(p+1)]
    B=[comb(q,k)*y**k*(1-y)**(q-k) for k in range(q+1)]
    return tuple(sum(A[k]*B[l]*N[k][l][a] for k in range(p+1) for l in range(q+1)) for a in range(4))
def chart_class(g):
    # Range of exact proof: fixed cells in the square with one through-hole.
    # Scalar heights of roofs are free, separated by an independently checked slab.
    P=[(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)]
    names={'SW','SE','NE','NW','floor','bore'}|{'wall'+str(i) for i in range(8)}
    need(set(g['faces'])==names,'class-unknown')
    loft=[];floor=[]
    for k,f in g['faces'].items():
        U,L=map(V,f['breaks']);p,q=f['deg']
        need(f['sense']==(-1 if k in ['floor','bore'] else 1),'not-outward',k)
        need(f['periodic_u']==(k=='bore'),'alias',k)
        need(all(list(w)==sorted(set(w)) and w[0]==0 and w[-1]==1 for w in (U,L)),'param-breaks')
        H=list(map(V,f['H']))
        need(p>=1 and q>=1 and len(H)==((len(U)-1)*p+1-int(f['periodic_u']))*((len(L)-1)*q+1) and all(len(a)==4 for a in H),'tensor-size',k)
        need(all(a[-1]>0 for a in H),'surface-weight',k)
        shellside=k.startswith('wall') or k=='bore'
        if shellside:
            need(q==1 and len(L)==2,'not-ruled',k)
            for a,b in zip(H[::2],H[1::2]):
                need(a[3]==b[3] and a[:2]==b[:2] and b[2]>a[2],'not-positive-wall',k)
        else:
            (floor if k=='floor' else loft).extend(h[2]/h[3] for h in H)
        if k=='bore':
            need(U==V([0,Q(1,4),Q(1,2),Q(3,4),1]),'bore-breaks')
        # XY polynomial identities along U for each V-control row; Y affine along V on graphs.
        w=(len(L)-1)*q+1
        for i,(a,b) in enumerate(zip(U,U[1:])):
            test=p+(2 if k=='bore' else 1)
            for m in range(test+1):
                z=Q(m,test);t=a+z*(b-a)
                if k=='bore':
                    r,s=[(1,0),(0,1),(-1,0),(0,-1)][i]
                    x=Q(-1,2)+(r*(1-z*z)-2*s*z)/(4*(1+z*z))
                    y=Q(-1,2)+(s*(1-z*z)+2*r*z)/(4*(1+z*z))
                elif k.startswith('wall'):
                    h=int(k[4:]);x,y=tuple(l+(n-l)*t for l,n in zip(P[h],P[(h+1)%8]))
                elif k=='floor':x=2*t-1
                else:x=t-1 if 'W' in k else 2*t/(1+t) if k=='NE' else t
                r=[comb(p,h)*z**h*(1-z)**(p-h) for h in range(p+1)]
                for j in range(w):
                    T=[H[((i*p+l)%(len(H)//w))*w+j] for l in range(p+1)]
                    W=sum(u*h[3] for u,h in zip(r,T))
                    need(sum(u*h[0] for u,h in zip(r,T))==x*W,'projection-x',k)
                    if shellside:need(sum(u*h[1] for u,h in zip(r,T))==y*W,'projection-y',k)
        if not shellside:
            for i in range(len(H)//w):
                for j,(a,b) in enumerate(zip(L,L[1:])):
                    for m in range(q+2):
                        z=Q(m,q+1);t=a+z*(b-a);y=2*t-1 if k=='floor' else t if 'N' in k else t-1
                        r=[comb(q,l)*z**l*(1-z)**(q-l) for l in range(q+1)]
                        need(sum(u*(H[i*w+j*q+l][1]-y*H[i*w+j*q+l][3]) for l,u in enumerate(r))==0,'projection-y',k)
    S=min(loft)-max(floor)
    if S>0:return dict(method='positive-slabs',floor=max(floor),roof=min(loft),gap=S,
                   embedded=True,outward=True,solid=True)
    f=g['faces']
    for i,j in product(range(1,8),repeat=2):
        x=Q(i,8);y=Q(j,8)
        top=evalrow(f['NE'],x/(2-x),y)
        low=evalrow(f['floor'],(1+x)/2,(1+y)/2)
        if top==low:return dict(method='nonneighbor-hit',faces=['NE','floor'],xyz=top,
            pair=[[x/(2-x),y],[(1+x)/2,(1+y)/2]],embedded=False,solid=False)
    return dict(method='slab-overlap',embedded=None,solid=None)

def inner(g):
    R=[]
    for name,f in g['faces'].items():
        p,q=f['deg'];m,n=[len(k)-1 for k in f['breaks']]
        def part(i,j):
            return dict(deg=(p,q),sense=f['sense'],periodic_u=False,breaks=([0,1],[0,1]),
                        H=sum(block(f,i,j),[]))
        for i,j in product(range(m),range(n)):
            for w in [0,1]:
                if (i>=m-1 if w==0 else j>=n-1):continue
                x=part(i,j);y=part(i+1,j) if w==0 else part(i,j+1)
                def edge(F,r):
                    a=(Q(0),Q(1));b=(Q(r),) if r else O
                    return jet(F,(b,a,I) if w==0 else (a,b,I),Q(1,2))
                s=edge(x,1);t=edge(y,0)
                k,_,_=checksegment(s,t,s[0],Q(1,2),False)
                R.append([name,i,j,w,k])
    return R

def run(g):
    U,structure=topology(g)
    globalcheck=chart_class(g)
    cert={}
    for k,e in g['edges'].items():
        (a,u),(b,w)=U[k]
        rows=restriction(g['faces'][a],g['faces'][b],u['pc'],w['pc'],e['space'],e.get('intent')=='smooth')
        if e.get('intent')=='smooth':result=extrema(rows)
        else:result=dict(grade=min((t['grade'] for t in rows),key=['gap','opposed','G0','G1','G2'].index))
        cert[k]=dict(charts=[a,b],cuts=[rows[0]['start']]+[x['end'] for x in rows],detail=rows,result=result)
    glued=not any(x['grade']=='gap' for t in cert.values() for x in t['detail'])
    if not glued:globalcheck=dict(method='open-gap',embedded=None,solid=False)
    return dict(topology=structure,edges=cert,internal=inner(g),glued=glued,global_check=globalcheck)
if __name__=='__main__':
    import sys
    try:
        t=run(json.load(open(sys.argv[1],encoding='utf8')))
        print(json.dumps(t,default=str))
    except Stop as err:print(json.dumps(err.args[0],default=str))
    except (AssertionError,KeyError,IndexError,ValueError,ZeroDivisionError,TypeError) as err:
        print(json.dumps(dict(reason='unsupported_or_unverified',message=str(err))))
