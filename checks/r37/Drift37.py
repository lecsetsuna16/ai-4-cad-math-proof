"""Continuous shared drift post-test, exact interval elimination, parity-aware.
This utility is independent of the preliminary class-constant height assumption."""
from Policy37 import *
from copy import deepcopy
def meet(seq):
    l=max(z[0] for z in seq);h=min(z[1] for z in seq)
    cl=all(z[0]!=l or z[2] for z in seq);ch=all(z[1]!=h or z[3] for z in seq)
    if l<h or l==h and cl and ch:return (l,h,cl,ch)
def anypoint(J):
    assert J
    return (J[0]+J[1])/2
def possible(D,shared,code,e=F(1,20),dx=F(1,25)):
    def cell(k):
        return (k-F(1,2)-e,k+F(1,2)+e,k%2==0,k%2==0)
    # Common calibration b, common weight offset if the index coincides.
    cells=[cell(i) for i in code]
    G=[[0,1]] if shared else [[0],[1]]
    parts=[(-D,D,True,True),cells[2]];P=[]
    for group in G:
        J=meet([cells[i]for i in group])
        if J is None:return None
        P.append(J);l,h,c,d=J
        parts.append((l-dx,h+dx,c,d))
    q=meet(parts)
    if q is None:return None
    b=anypoint(q);u=[]
    for l,h,c,d in P:
        u.append(anypoint(meet([(-dx,dx,True,True),(l-b,h-b,c,d)])))
    if shared:u.append(u[0])
    eps=[]
    for k,x in zip(code,(*u,F(0))):
        eps.append(max(-e,min(e,k-b-x)))
        assert round(b+x+eps[-1])==k
    return dict(b=b,offset=u,eps=eps)
def catalog(D,same):
    assert 0<=D<=1
    return [(c,w)for c in product((-1,0,1),repeat=3) if (w:=possible(D,same,c))]
def build_cont(d,D,retain=True):
    # Standard paired geometry, known exact action grammar.
    assert not d['cross'] and d['radius_x']==F(1,200) and d['noise_um']==F(1,20)
    V=compile_model(d);full=[];rows=[];lab=[];lookup={};cases={}
    for k in [True,False]:cases[k]=catalog(D,k)
    for p,(i,j,x,y,r) in enumerate(V.worlds):
        if r!=0:continue
        m=(x,y)
        for z,w in cases[i==j]:
            if not retain and z[2]!=0:continue
            W={a.name:a.responses[p]for a in V.actions}
            W['R']=z[2];W['M'+str(i+1)]=2+2*m[i]+z[0];W['M'+str(j+3)]=2*m[j]+z[1]
            full.append((i,j,x,y,z));lab.append(V.labels[p]);rows.append(W)
            lookup[(i,j,x,y,z)]=w
    A=[Action(a.name,a.cost,tuple(w[a.name]for w in rows),a.field,a.depth,a.bits) for a in V.actions]
    return Model(A,full,tuple(lab)),cases
def main():
    d=read('Shell37.json');result={}
    for D in [F(41,100),F(9,20),F(1)]:
        m,A=build_cont(d,D)
        assert [c for c,w in A[True]]==[c for c,w in A[False]]
        v={}
        for ser in [True,False]:
            u,t=summary(m,ser)
            v['serial' if ser else 'batch']=u
            print(D,len(m.worlds),ser,u['profiles'],u['prices'],u['states'],t,flush=True)
        result[str(D)]=dict(vertices=A[True],states=len(m.worlds),**v)
    save('Drift37.json',result)
if __name__=='__main__':main()
