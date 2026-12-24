"""Per-span rational charts and derivative charges, all w in [1,4], all allowed slot widths."""
from fractions import Fraction as Q
import json,gzip,csv
from pathlib import Path
from itertools import product
if not __debug__:raise RuntimeError
def rate(l,r):
    # one lifted rational half-circle
    n=2*((l+r+2)//4);x,y=l-n,r-n
    assert -1<=x<y<=1
    return 2/(1+max(abs(x),abs(y))**2),2/(1+max(0,x,-y)**2)
def radius(y):
    n=(y+1)//2;u=y-2*n
    return 4+(1-u*u)/(1+u*u)*(1 if n%2==0 else -1)
def amp(w,g):return 2+5*w*g/(1+(w-1)*g)
def run():
    D=json.loads(gzip.decompress(Path('Surfaces41.json.gz').read_bytes()))
    W=D['nets'];N=[W['w1'],W['w4']]
    assert all(x['knots']==N[0]['knots'] and x['degrees']==[8,8]for x in N)
    u,v=[sorted(set(map(Q,g))) for g in N[0]['knots']];out=[]
    for i,(s,z)in enumerate(zip(u,u[1:])):
        for j,(l,r)in enumerate(zip(v,v[1:])):
            ws=[min(Q(A['H'][m][n][-1],A['divisor'])for m,n in product(range(8*i,8*i+9),range(8*j,8*j+9)))for A in N]
            assert min(ws)>=1
            p,P=rate(s,z);q,R=rate(l,r)
            r0=min(radius(t)for t in [l,r]+([1]if l<=1<=r else []))
            r1=max(radius(t)for t in [l,r]+([0]if l<=0<=r else []))
            # G can be nonzero only in four cells, wholly inside the longitudinal range of the slot.
            active=(z<=Q(1,4)or s>=Q(15,4))and l>=1 and r<=Q(5,4)
            g=Q(27,64)if active else Q(0)
            d=amp(4,g)
            xs=[8,16]if active else [0,0]
            x2=[96,128,384]if active else [0,0,0]
            grad=[20*x for x in xs];sec=[20*x+120*xs[a]*xs[b]for x,(a,b)in zip(x2,[(0,0),(0,1),(1,1)])]
            dv=[y+d*h for y,h in zip(grad,(P,R))]
            hess=[x+grad[a]*[P,R][b]+grad[b]*[P,R][a]+d*h for x,(a,b,h) in zip(sec,((0,0,2+P*P),(0,1,P*R),(1,1,2+R*R)))]
            entry=dict(si=i,tj=j,s0=s,s1=z,t0=l,t1=r,wmin1=ws[0],wmin4=ws[1],
                 s_lower=r0*p,s_upper=r1*P,t_lower=q,t_upper=R,active=int(active),
                 scalar_s=grad[0],scalar_t=grad[1],scalar_ss=sec[0],scalar_st=sec[1],scalar_tt=sec[2],
                 vector_s=dv[0],vector_t=dv[1],vector_ss=hess[0],vector_st=hess[1],vector_tt=hess[2],
                 upper_parent_good=amp(Q(37,27),int(active)),upper_clipped_good=amp(Q(37,27),g),
                 upper_clipped_all=d)
            out.append(entry)
    assert len(out)==30 and sum(z['active']for z in out)==4
    assert max(z['upper_parent_good']for z in out)==7 and max(z['upper_clipped_good']for z in out)==Q(9,2)
    assert min(z['s_lower']for z in out)>=3 and min(z['t_lower']for z in out)>=1
    with open('Atlas41.csv','w',encoding='utf8',newline='')as f:
        p=csv.DictWriter(f,fieldnames=out[0]);p.writeheader();p.writerows(out)
    print('30 spans, 4 active. Good parent / clipped 7 -> 4.5 um.')
if __name__=='__main__':run()
