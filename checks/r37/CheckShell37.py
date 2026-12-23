"""Physical witnesses and exact replay. No planner or geometry compiler imports.
Distinguish constructions (one simultaneous physical explanation of each row)
from the continuous enclosure in the paper. Coordinates are normalized."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
if not __debug__:raise RuntimeError('assertions required')
def read(n):return json.loads(Path(n).read_text(encoding='utf8'))
def even(t):
    k,r=divmod(t,1)
    return k+int(2*r>1 or (2*r==1 and k%2))
def point(x,y):return Q(x,100),Q(y,100)
centres=[point(i,j)for j in (25,75)for i in (25,75)]
anchor=point(50,50)
def box(q,holes,r,h):
    # Closed kept boundary. The point is returned separately from the safety check.
    def distance(z):
        return min(sum(max(abs(x-y)-z,0)**2 for x,y in zip(q,o)) for o in holes)
    return distance(0)>=r*r, min(*q,1-max(q))>=h and distance(h)>=r*r
def layout(a,b,shift):
    holes=[centres[1-a],centres[3-b]]
    x,y=centres[2+b]
    holes.append((x+Q(1,10)+shift,y))
    return holes
def geom(d):
    h=Q(d['clearance'])+Q(d['position']);r=Q(d['radius'])
    l=Q(d['plateau']);s=Q(d['support'])
    assert Q(d['size_mm'])==100 and Q(d['tau'])==5 and Q(d['noise_um'])==Q(1,20)
    assert 0<h<l<s and 2*s*s<r*r and r==Q(1,10)
    if 'side'not in d:
        for i,C in enumerate(centres):
            holes=[c for c in centres if c!=C]
            assert [box(q,holes,r,h)[1] for q in centres]==[i==j for j in range(4)]
        for i,(u,v)in enumerate(d['weights']):
            for w in [Q(u),Q(v)]:
                t=(2+16*w)/(1+2*w)
                assert w>0 and int(w>=Q(d['comparison']))==i==int(t>5)
                assert {even(t+e)for e in (Q(-1,20),Q(1,20))}=={4+2*i}
        return
    dx=Q(d['side']);sh=Q(d['edge_shift'])
    assert 0<sh<h and h+dx<l and r+sh+r<Q(1,4)
    assert dx>h+sh and 2*(dx+h)**2<r*r
    assert Q(d['radius_x'])==Q(1,200) and not d['cross']
    assert [[Q(u),Q(v)]for u,v in d['calibration']]==[[-Q(43,50),-Q(37,50)],[Q(37,50),Q(43,50)]]
    probes=[(x-(dx if j>1 else 0),y)for j,(x,y)in enumerate(centres)]
    for a,b,w in product((0,1),(0,1),(-sh,0,sh)):
        holes=layout(a,b,w)
        assert all(r<min(x,y,1-x,1-y)for x,y in holes)
        for j,c in enumerate(holes):
            assert all(sum((x-y)**2 for x,y in zip(c,o))>(2*r)**2 for o in holes[j+1:])
        assert box(anchor,holes,r,h)==(True,True)
        assert box(centres[2+b],holes,r,h)==(w>=0,False)
        assert [box(q,holes,r,h)[1]for q in probes]==[j in (a,2+b)for j in range(4)]
    # For the signed nominal band, endpoints suffice by monotonicity.
    for j,sign,dev,err,B in product(range(4),(-1,1),(-1,1),(-1,1),(37,43)):
        X=Q(2*j+1,8)+Q(dev,200)
        assert 0<X<1 and int(4*X)==j
        w=X/(1-X)
        for k,t in enumerate(((1+9*w)/(1+w),(-1+7*w)/(1+w))):
            assert (abs(t)<=Q('4.04') or abs(t)>=Q('5.96'))
            assert even(t+Q(sign*B,50)+Q(err,20))==2*j+2-2*k+sign
        assert even(Q(sign*B,50)+Q(err,20))==sign

def item(a,b,x,y,offsets,nu,noise):
    # positions 1,3 share the exact same weight; likewise 2,4.
    X=[Q(2*j+1,8)+v/8 for j,v in zip((x,y),offsets)]
    assert all(abs(t)<=Q(1,25) for t in offsets) and all(abs(t)<=Q(1,20)for t in noise)
    assert [int(4*t)for t in X]==[x,y]
    w,v=[X[j]/(1-X[j]) for j in (a,b)]
    f=(1+9*w)/(1+w);g=(-1+7*v)/(1+v)
    A={'J1':1-a,'J2':a,'J3':1-b,'J4':b,'C3':0,'C4':0,
       'X1':x//2,'X2':x,'Y1':y//2,'Y2':y,'F':32*a+16*b+4*x+y,
       'R':even(nu+noise[2]),'M1':'U','M2':'U','M3':'U','M4':'U'}
    A['M'+str(1+a)]=even(f+nu+noise[0]);A['M'+str(3+b)]=even(g+nu+noise[1])
    E=max(abs(f),abs(g));assert (E>5)==((x,y)[a]>=2 or (x,y)[b]==3)
    return dict(front=a+1,back=b+3,X=X,bias=nu,e=noise,peaks=[f,g],E=E,label='reject'if E>5 else 'pass',out=A)

def rows(D):
    # Construct a joint witness for EVERY abstract vector using one signed
    # offset shared across both positions, even on different weight indices.
    if D is None:C=[(1,1,1),(-1,-1,-1)]
    elif D<=Q('.41'):C=[(0,0,0)]
    else:C=sorted({(s*l,s*r,s*n)for s,l,r,n in product((-1,1),range(2),range(2),range(2))
                   if not n or D>Q('.45')})
    for a,b,x,y in product(range(2),range(2),range(4),range(4)):
        for t in C:
            k=next((z for z in t if z),0)
            if D is None:nu=Q(4*k,5);u=Q(0);e=[Q(0)]*3
            else:
                nu=k*min(D,Q('.43') if D<=Q('.45') else Q('.48'))
                u=Q(k,25);e=[Q(k if z else -k,20)for z in t]
                assert abs(nu)<=D
            r=item(a,b,x,y,(u,u),nu,e);A=r['out']
            assert (A['M'+str(1+a)]-2-2*(x,y)[a],A['M'+str(3+b)]-2*(x,y)[b],A['R'])==t
            yield r
def compare(l,r,allowed):
    assert l['label']!=r['label']
    diff=sorted(n for n,x in l['out'].items() if x!=r['out'][n])
    assert set(diff)==set(allowed)
    return dict(left=l,right=r,differences=diff)
def main():
    geom(read('Base37.json'));geom(read('Shell37.json'))
    report={};counts={}
    for name,D in [('band',None),('even',Q('.41')),('right',Q('.4100000001')),('middle',Q('.45')),('wide',Q(1))]:
        data=list(rows(D))
        P=read('ShellTrees37.json')if D is None else read('Drift37.json')['41/100' if D<=Q('.41') else ('9/20' if D<=Q('.45')else'1')]
        seen=set()
        for w in data:
            key=tuple(w['out'].items());assert key not in seen;seen.add(key)
            for rule in (P['batch'],P['serial']):
                for plan in rule['policies']:
                    t=plan['tree']
                    while 'buy'in t:
                        r=[w['out'][n]for n in t['buy']]
                        nxt=[z for y,z in t['branches']if y==r]
                        assert len(nxt)==1
                        t=nxt[0]
                    assert t['verdict']==w['label']
        counts[name]=len(data)
    assert list(counts.values())==[128,64,448,448,960]
    zz=[Q(0)]*2;zero=[Q(0)]*3
    p=item(0,0,0,3,zz,Q(4,5),zero)
    q=item(0,1,0,3,zz,Q(4,5),zero)
    report['missing_trim']=compare(p,q,['F','J3','J4','M3','M4'])
    report['same_J1_M4_X1_need_R']=compare(item(0,1,0,2,zz,Q(4,5),zero),item(0,1,0,3,zz,-Q(4,5),zero),
                                             ['F','M1','R','Y2'])
    nu=Q('0.4100000001')
    report['prefix_required']=compare(
        item(1,0,2,0,[Q(1,25),Q(0)],nu,[0,Q(1,20),0]),
        item(1,0,3,0,[-Q(1,25),Q(0)],-nu,[0,-Q(1,20),0]),['F','X2'])
    report['joint_only_reject']=item(0,1,2,0,zz,Q(-4,5),zero)
    report['rows']=counts
    Path('Witness37.json').write_text(json.dumps(report,default=str,indent=1),encoding='utf8')
    print('PASS all simultaneous geometric witnesses and decisions',counts)
if __name__=='__main__':main()
