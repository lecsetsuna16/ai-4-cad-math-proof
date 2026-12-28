"""On-demand materialization from an exact source net. No expanded array required."""
from Net50 import *
def load(k,source=HOME/'evidence'):
    data=json.loads((source/'Panels50.json').read_bytes())
    g=data[k]
    for f in ('points','outer','holes','knots'):g[f]=list(map(v,g[f]))
    return g
def request(g,i,side):
    assert i>=0 and side in ('lo','hi')
    B,P=next((B,P) for j,(B,P) in enumerate(blocks(g)) if j==i)
    a,b,c,d=B;p,q=g['degrees']
    T=tri(P,p,q,side=='hi')
    vertices=[[a,c],[b,c],[a,d]] if side=='lo' else [[b,d],[a,d],[b,c]]
    return dict(degree=p+q,span=i,side=side,vertices_uv=vertices,control_order='i_outer_j_inner',
                homogeneous_mm=list(T.values()),trim='use exact source rings in original UV')
def polygon(g,trees):
    from Trim50 import polygons
    return polygons(g,dict(trees=trees))
def contains(g,q):
    u,v=q
    return all((b[0]-a[0])*(v-a[1]) >= (b[1]-a[1])*(u-a[0]) for a,b in
      zip(g['outer'],g['outer'][1:]+g['outer'][:1])) and all(((u-x)/r)**2+((v-y)/s)**2>=1
      for x,y,r,s in g['holes'])
if __name__=='__main__':
    import sys
    if len(sys.argv)!=4:raise SystemExit('Decode50.py T|M|R span_number lo|hi    or    Decode50.py R U V')
    k,x,y=sys.argv[1:];g=load(k)
    if y in ('lo','hi'):print(wire(request(g,int(x),y)).decode())
    else:print('retained' if contains(g,(F(x),F(y))) else 'outside')
