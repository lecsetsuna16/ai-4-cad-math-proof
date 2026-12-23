"""Exact lower certificate: choose an adversarial first answer before the second question.
A named pair per second address is sufficient, since it replays both answers."""
from Design32 import *
def joint(M,N):
 out={}
 for a,u in M.items():
  for b,v in N.items():
   w=intersect(u,v)
   if w:out[a,b]=(w[0][0]+w[1][0])/2
 return out
def make(z,b,pm,points=None):
 e=F(pm,1000000);n=2**b
 P=[(F(i,n),F(j,n))for i in range(1,2*n)if i!=n for j in range(1,n)]
 if points!=None:P=points
 data={q:mats(z,q,e)for q in P}
 def allpairs(m):
  for k in sorted(set(m[0])&set(m[1])):
   used=[]
   for q in P:
    v=data[q]
    def can(t,x):return (t,Z)>x[0]and(t,Z)<x[1]or (t,Z)==x[0]and x[2]or (t,Z)==x[1]and x[3]
    if any(any(can(t,v[0][i])and can(s,v[1][i])for i in v[0]if i in v[1])for t,s in used):continue
    X,Y=[joint(m[i],v[i])for i in (0,1)]
    match=[r for r in sorted(set(X)&set(Y))if r[0]==k]
    if not match:break
    r=match[0];used.append([X[r],Y[r]])
   else:return k,used
 out=[]
 for q in P:
  k,used=allpairs(data[q]);out.append(dict(q=q,reply=k,pairs=used))
 return dict(pm=pm,depth=b,attacks=out)
def main():
 d=read('Dev32.json')[0];s=read('Results32.json')[0]
 out=make(d,s['b'],s['eta_pm']+1)
 print('replies',len(out['attacks']),'diameters',sum(len(i['pairs'])for i in out['attacks']))
 write('Ladder32.json',out)
if __name__=='__main__':main()
