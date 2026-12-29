"""Optional candidate search only. Exact proof does not require this file or scipy."""
import sys,json,numpy as np
from pathlib import Path
from scipy.optimize import linprog
home=Path(__file__).resolve().parent
D=home/'input'/'R52'
sys.path.insert(0,str(D))
from Inverse52 import tables,F
N,U,T,A=tables(7,5)
d=json.loads((D/'evidence/Inverse52.json').read_bytes())[1]
P=[j for j,h in d['decoder']]
idx=sorted({tuple(row):i for i,row in reversed(list(enumerate(A)))}.values())
M=np.array(A,dtype=float);R=M@np.linalg.inv(M[P,:])
L=np.zeros([48,182])
for k,row in enumerate(json.loads((D/'evidence/Decoder52.json').read_bytes())['full']):
    for j,v in row:L[k,j]=float(F(v))
sel=set(P);active=set(range(182))-sel
while active:
    def loss(i):
        return max(np.sum(abs(L),axis=1)-abs(L[:,i])-np.sum(abs(L[:,P]),axis=1)+np.sum(abs(L[:,P]+L[:,i,None]*R[i,:]),axis=1))
    val,i=min((loss(i),i) for i in active)
    if val>float(F(d["opt"]))+1e-7:break
    L[:,P]+=L[:,i,None]*R[i,:];L[:,i]=0;active.remove(i)
K=M[idx]/N
v=np.array([float(F(t)) for t in d['dual']])
forced=[]
for j,i in enumerate(idx):
    if max(abs(K[j]@v),abs(K[j]@v[::-1]))<1-1e-6:continue
    J=np.delete(K,j,axis=0)
    for k in [20,27]:
        u=linprog(-np.eye(48)[k],A_ub=np.r_[J,-J],b_ub=np.ones(2*len(J)),bounds=(None,None),method='highs')
        if u.success and -u.fun>float(F(d["opt"]))+1e-5:
            forced.append([i,k,[round(x*10**10) for x in u.x]]);break
out=home/'input'/'List53.json';assert not out.exists()
V=sorted(active|sel);print(len(V),len(forced))
out.write_text(json.dumps(dict(choice=V,forced=forced),separators=(',',':')),encoding='ascii')
