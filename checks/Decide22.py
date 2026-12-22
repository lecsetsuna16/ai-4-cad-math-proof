"""Receiver for the analytic line only. Reads observed codes, never source s.
Arguments: promise/review, rational gamma nm, optional JSON array of extra observations.
For an address: [index,k,[old XYZ nm],[three subcell numbers]]. For weight: [4,k,d].
The issued plans and their worst prices apply at the initial history, not a new
optimum for arbitrary partial replies."""
from Line22 import F,field,c,C2,P,csvout,save
import csv,ast,sys,json
def decide(mode,g,H):
 assert mode in ('promise','review') and 0<g<5000
 cap=F(1,1000);hi=F(1,250);left=right=True;possible=True
 def bound(A,B,closed):
  # A*s <= B, strict when not closed
  nonlocal cap,hi,left,right,possible
  if not A:
   possible &= (B>0 or (B==0 and closed));return
  x=B/A
  if A>0:
   if x<hi:hi=x;right=closed
   elif x==hi:right &= closed
  elif x>cap:cap=x;left=closed
  elif x==cap:left &= closed
 for obs in [[0,0,[0,14,164],[0,0,0]]]+H:
  i,k=obs[:2];assert 0<=i<=4 and isinstance(k,int) and k>=0
  n=1<<k
  if i==4:
   d=obs[2];assert isinstance(d,int) and 0<=d<n
   bound(64,1-F(d,n),True);bound(-64,F(d+1,n)-1,d==n-1)
   continue
  A,u=field(i)
  for a,r,d in zip(A,obs[2],obs[3],strict=True):
   assert isinstance(r,int)and isinstance(d,int) and 0<=d<n
   l=r-F(1,2)+F(d,n);h=l+F(1,n)
   bound(-a-l*u,-l,d>0 or r%2==0)
   bound(a+h*u,h,d==n-1 and r%2==0)
 if not possible or cap>hi or cap==hi and not(left and right):return dict(result='conflict')
 def less(s,T):
  # E(s) irrational and T rational, none of these tests is a tie.
  return C2*s*s<T*T*(1-c*s)**2
 low=less(cap,5000-g);high=not less(hi,5000+g)
 if mode=='promise':
  v='ambiguous'if low and high else'pass'if low else'fail'if high else'promise-void'
 else:
  v='pass'if less(hi,5000)else'fail'if not less(cap,5000)else'need-more'if low or high else'review'
 return dict(result=v,s_interval=[cap,hi],included=[left,right],touches_required_sides=[low,high])
def plan(mode,g):
 with (P/'LineCosts-22.csv').open(encoding='utf-8-sig')as f:
  for r in csv.DictReader(f):
   if r['interface']=='all' and r['policy']==mode and F(r['gamma_nm'])==g:
    return dict(price=int(r['fixed_price']),actions=ast.literal_eval(r['asks']))
def demo():
 h=[2,1,[0,294,3639],[1,0,0]];t=[2,1,[0,294,3639],[1,0,1]]
 y=[1,4,[0,335,4989],[8,15,3]]
 cases=[]
 for mode,H,status in [('promise',[],'ambiguous'),('promise',[h],'pass'),('promise',[t],'fail'),('promise',[h,t],'conflict'),
                       ('review',[h],'need-more'),('review',[y],'review'),('promise',[y],'promise-void')]:
  res=decide(mode,F(1,10),H);assert res['result']==status,(mode,H,res)
  cases.append(dict(mode=mode,gamma='1/10',extra=H,initial_plan=plan(mode,F(1,10)),**res))
 save('Decisions-22.json',cases)
 print('PASS',len(cases),'receiver tests')
if __name__=='__main__':
 if len(sys.argv)==1:demo()
 else:
  mode,g=sys.argv[1],F(sys.argv[2]);H=json.loads(sys.argv[3])if len(sys.argv)>3 else []
  print(json.dumps(dict(initial_plan=plan(mode,g),**decide(mode,g,H)),default=str,indent=1))
