"""New R22 examples. Usage: python -B Strengthen22.py /path/to/checkout/checks.
Uses the same public input records as commit 0951ffc.
Uses Cases22/Kernel22 for synthesis and Audit22 for the positive certificate.
Independently re-evaluates the full negative nets with NetReplay22.py.
Writes Strengthened.json next to this script. Does not optimize gamma or address new spatial probes.
"""
import sys, json, subprocess
from pathlib import Path
from itertools import product
from fractions import Fraction as F
if not __debug__: raise RuntimeError('assertions required')
base=Path(sys.argv[1]).resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(base))
from Kernel22 import (Case,META,envelope,kernels,rows,mvec,norm2,root,amplitude,sign)
from Audit22 import coverage,legit
out={}
for info in META:
    C=Case(info)
    M=C.M
    K,_,J=kernels(C)
    U=rows(C.j['G'][3],[C.wit[0]])[0]
    assert min(U)>0
    record={'id':C.h,'uv':C.uv,'H':C.H}
    for name,gamma,axes in [('poles14',F(1,1000 if M==5000 else 10**6),[0]),
                            ('axes42',F(6,10**7) if M==5000 else F(25,10**8),range(3))]:
        t=C.find(F(5,4)*gamma)
        P,W=C.physical(t)
        C.ok((P,W))
        legit(C.j,P,W)
        cert=envelope(C,(P,W),M-gamma)
        coverage(C.j,C.g,P,W,cert)
        assert F(cert['upper_nm'])<=M-gamma
        d=C.witness((P,W))
        base_step=amplitude(C,P,W)
        denom=sum(U[i]*J[b]*W[19*i+b] for i,b in product(range(7),range(19)))
        A=[]
        for i,b,r in product(range(7),range(19),axes):
            assert K[b][b]==0 and mvec(J,K[b])>0
            for scale in (F(1),F(13,10),F(3,2),F(8,5),F(17,10),F(9,5)):
                step=sign(d[r])*int(base_step*scale)
                vec=list(d)
                vec[r]+=step*U[i]*mvec(J,K[b])/denom
                lower=root(norm2(vec),12)
                if F(lower)>M+gamma:
                    break
            else:
                raise ValueError((name,M,i,b,r))
            A.append(dict(row=i,omitted=b,axis=r,step_nm=step,lower_nm=lower))
        record[name]=dict(s=t,shift_nm=[0]*3,gamma_nm=gamma,good_certificate=cert,
                          alternatives=A,witness_nm=d)
        print(M,name,'gamma nm',gamma,'ceil',cert['upper_nm'],'floor',min(F(a['lower_nm']) for a in A),
              'cover leaves',len(cert['leaves']),'steps nm',sorted(set(abs(a['step_nm'])for a in A)),flush=True)
    out[str(M)]=record
temp=Path(__file__).with_name('Strengthened.json')
temp.write_text(json.dumps(out,default=str,indent=1)+'\n',encoding='utf8')
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('NetReplay22.py')),str(base),str(temp)],check=True)
