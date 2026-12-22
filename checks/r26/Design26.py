"""Generate before seeing any source. The templates are searched by depth,
then by a guard-width or a strip packing inequality. Uses exact arithmetic."""
from Maps26 import *
import json
if not __debug__:raise RuntimeError("assertions must be enabled")
def lower(policy):
 review=policy=='review'
 D=10*G+G**2 if review else 20*G
 length=7 if review else 7-10*G+G**2
 K=ceil(length/D)-1
 p=next(p for p in range(1,40) if (2**p-1)**2>=K)
 step=Q(11 if review else 21,10**7)
 assert step>D and step>10*G+G**2
 m=int((Q(3499,1000)-Q(1,1000))/step)
 leaves=m*(3 if review else 2)
 return K,p,leaves,(leaves-1).bit_length()
def enclosure(lo,hi,C,a,d,r,umin,bits):
 # Certified rational approximation and quantization, including transformed ends
 H=Q(1,2**(bits+1))
 assert 0<lo<hi and 0<r<1
 assert a*a*(1-r)**2<=lo*(1+r)**2 and hi*(1-r)**2<=a*a*(1+r)**2
 assert C*C<lo
 er=2*r**d
 assert C*C>hi*(umin+er+H)**2
 deriv=2*C*C/umin**3
 return deriv*(er+H)
def selector(mode,bits=30):
 K,pmin,leaves,depth=lower(mode)
 candidates=[]
 for p in range(pmin,pmin+4):
  for g in (4,8,16,32,64):
   t=Scalar(mode,p,(1<<p)//g)
   h=t.h
   if t.gray:
    r=h+2*t.s+2*Q(25,10**9)
   else:r=h/2+2*Q(25,10**9)
   e=enclosure(Q(899,100),Q(1601,100),Q(5,2),Q(7,2),12,Q(8,100),Q(62,100),bits)
   assert e<Q(25,10**9)
   v=[t.signal(Q(i,t.N),Q(j,t.N))for i in (t.a,t.b)for j in ([0,t.C,t.N-t.C,t.N]if t.gray else [0,t.N])]
   assert min(v)>Q(899,100)and max(v)<Q(1601,100)
   assert 0<h and t.n*2==t.M
   if not t.gray:assert (t.M-HALF)*h==7+G**2 and h/2>G**2
   budget=t.n.bit_length()+(2 if t.gray else 1)
   candidates.append([p,g,budget,r<10*G-(G**2 if t.gray else 0)])
   if candidates[-1][-1]:
    return t,dict(policy=mode,K=K,min_p=pmin,lower_leaves=leaves,lower_queries=depth,
            p=p,guard_denominator=g,M=t.M,n=t.n,h=h,bits=bits,per_cut_error=e,critical_bound=r,
            worst_points=budget,verified=candidates)
 raise ArithmeticError('no affordable design')
def mesh():
 t=Mesh()
 ex=enclosure(t.L,t.H,HALF,Q(7,4),18,Q(195,1000),Q(196,1000),32)
 ez=enclosure(25-t.H-t.s,25-t.L+t.s,Q(5,2),Q(9,2),18,Q(60,1000),Q(515,1000),32)
 assert ex<Q(8,10**9) and ez<Q(11,10**9)
 e=Q(19,10**9);sigma=e+Q(2,10**9)
 assert sigma==t.s
 n0=(t.H-t.L)/(10*G-G*G-sigma-e)
 cols=next(c for c in range(10,1360,10)if c*2*t.c-1>n0)
 assert cols==t.columns and t.h+e+sigma<10*G-G*G
 return dict(cols=cols,p=t.p,bits=32,cell_count=t.M,h=t.h,ex=ex,ez=ez,critical=t.h+e+sigma,points=(t.M-1).bit_length()+2)
def main():
 D={}
 for m in ['promise','review']:
  T,v=selector(m)
  assert T.a==design(m).a and v['worst_points']==v['lower_queries'] and v['p']==v['min_p']
  D[m]=v;print(m,v['K'],v['p'],v['worst_points'],v['lower_leaves'],float(v['critical_bound']))
 D['mesh']=mesh();print('mesh',D['mesh']['cols'],float(D['mesh']['critical']))
 (ROOT/'Plans-26.json').write_text(json.dumps(D,default=str,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':main()
