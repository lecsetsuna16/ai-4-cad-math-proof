"""Five-bit design via exact conflict generation. Reuse verified 56 continuous obstructions."""
from Fine44 import *
def run():
    q=grid(32);r=list(map(row,q))
    V=json.loads(Path('Free44.json').read_bytes())['lower'];C={bad(z,r):z for z in V}
    hist=[]
    for it in range(150):
        x=prune(C);J=mincover(x)
        hist.append(J)
        if it%5==0:print(it,len(x),J,flush=True)
        if len(J)>=8:
            p=json.loads(Path('Fine44.json').read_bytes())[1]['positions']
            J=[q.index(tuple(map(F,k))) for k in p];break
        R=[r[i]for i in J]
        L=[z for z in vertices(H,R)if not bad(z,R) and rad(z,1,100)>0]
        if not L:break
        for a,b,c,d in L:
            for m in range(11,81):
                h=2**m-1;v=primitive((20*a*h+5*d,20*b*h+5*d,20*c*h+4*d,20*d*(h+1)))
                y=bad(v,r)
                if rad(v,1,100)>0 and not any(y>>i&1 for i in J):break
            else:raise ValueError
            C[y]=v
    else:raise ValueError('cap')
    R=[r[i]for i in J]
    v=max(scale(z)for z in vertices(H,R)if not bad(z,R))
    assert v*100<=D
    L=[C[k]for k in prune(C)]if len(J)>7 else []
    print('done',len(J),[q[i]for i in J],v,len(L))
    Path('Grid44.json').write_text(json.dumps(dict(chosen=J,Q=[q[i]for i in J],ceil=v,history=hist,lower=L),default=str,separators=(',',':')))
if __name__=='__main__':run()
