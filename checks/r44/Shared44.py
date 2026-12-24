from Pairs44 import *
from Search43 import parts,gate,nxt,valid,refute
def lookup(K,w):
    def visit(s):
        L,U,C=parts(s)
        if gate(L,w,9)[0]==1 or gate(U,w,11)[0]==-1:return
        i=min((j for j in range(4)if len(s[j])<K[j]),key=lambda j:len(s[j]),default=-1)
        if i<0:return refute(s,w)
        for b in [0,1]:
            if valid(i,s[i]+str(b)) and (x:=visit(nxt(s,i,b))):return x
    return visit(('',)*4)
def run():
    E=json.load(gzip.open('MinW44.json.gz'))
    def cert(v,h):
        a,b=gate(v,3968,h)
        assert a==(-1 if h==9 else 1)
        return v,3968,h,a,b
    z=[]
    X=E['optimistic']
    for j in X:
        q=lookup(j,3968);print(j,q,flush=True)
        if not q:continue
        if q:z.append([cert(q[0],9),cert(q[1],11)])
    remaining=[p for p in plans if not any(le(p,length(g[0],b[0]))for g,b in z)]
    if remaining:
        new=[max(v)for v in zip(*remaining)]
        p=lookup(new,3968)
        print('assigned remainder',remaining,new,p)
        if p:z.append([cert(p[0],9),cert(p[1],11)])
    assert len(z)==len(X) and all(any(le(p,length(g[0],b[0]))for g,b in z)for p in plans)
    print('realized',len(z),'of',len(E['optimistic']))
    Path('Shared44.json').write_text(json.dumps(z,separators=(',',':')))
if __name__=='__main__':run()
