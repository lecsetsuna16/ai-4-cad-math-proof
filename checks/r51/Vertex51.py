"""Pointwise order-2 atlas tests. H[out][i][j] is a Hessian, not its Taylor half."""
from Shell51 import Q,product,V,line,net,use
from Edge51 import restriction
Z=(((0,0),(0,0)),)*2
Id=(((1,0),(0,1)),Z)
def diag(a,b):
    return (((Q(a),0),(0,1)),(((Q(b),0),(0,0)),Z[1]))
def compose(A,B): # A after B
    L,H=A;J,K=B;I=range(2)
    return (tuple(tuple(sum(L[i][j]*J[j][k] for j in I) for k in I) for i in I),
        tuple(tuple(tuple(sum(L[i][j]*K[j][k][l] for j in I)+
            sum(H[i][u][w]*J[u][k]*J[w][l] for u,w in product(I,repeat=2))
            for l in I) for k in I) for i in I))
def loop(m):
    r=Id
    for x in m:r=compose(x,r)
    return r
def fan():
    # Eight glued sectors with projection degree two. Each radial pair extends
    # to the same plane, yet opposite sectors have the same interior points.
    e=[(1,0),(0,1),(-1,0),(0,-1)]*3
    faces=[]
    for j in range(8):
        def f(u,v):return (e[j][0]*u+e[j+1][0]*v,e[j][1]*u+e[j+1][1]*v,Q(0),Q(1))
        faces.append(net(1,1,f))
    edges=[];grades=[]
    for i in range(8):
        a=line((0,0,0),(*e[i],0))
        p=line((0,0),(0,1));q=line((0,0),(1,0))
        t=restriction(faces[i-1],faces[i],p,q,a)
        assert t[0]['grade']=='G2'
        grades.append(t[0]['grade'])
        edges.append(dict(space=a,uses=[[(i-1)%8,use(str(i),-1,p)],[i,use(str(i),1,q)]]))
    rot=(((0,1),(-1,0)),Z)
    assert loop([rot]*8)==Id
    return dict(faces=faces,radial_edges=edges,ordered=grades,degree=2,loop=loop([rot]*8),
        overlap=dict(sectors=[0,4],uv=V([Q(1,2)]*2),xyz=V([Q(1,2),Q(1,2),0])))
def check():
    # Using centered chart coords. NE alone x=2u/(1+u) is nonlinear.
    world=[diag(1,0),diag(1,0),diag(2,-4),diag(1,0)]
    inv=[diag(1,0),diag(1,0),diag(Q(1,2),Q(1,2)),diag(1,0)]
    transitions=[compose(inv[(j+1)%4],world[j]) for j in range(4)]
    assert loop(transitions)==Id
    bad=list(transitions);bad[0]=(Id[0],(((0,1),(1,0)),Z[1]))
    assert loop(bad)[0]==Id[0] and loop(bad)[1]!=Z
    flip=[diag(2,0)]+transitions[1:]
    assert loop(flip)[0]!=Id[0]
    return dict(centered=['SW','SE','NE','NW'],steps=transitions,holonomy=loop(transitions),
       twist=bad,twist_loop=loop(bad),wrong_scale=flip,wrong_scale_loop=loop(flip),star=fan())
