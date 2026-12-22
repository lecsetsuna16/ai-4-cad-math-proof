"""Recheck every old-prefix continuation. Optional use of the original public
writer on freshly materialized candidate surfaces, with no source files."""
from Check21 import *
from pathlib import Path
import sys
def signature(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def material(j,z):
 h,p=z
 T=F(j['t'],1000)
 x=[[F(c,j['unit'])+T*F(d,2**36) for c,d in zip(v,r)]for v,r in zip(j['X'],p)]
 w=[F(c,j['wscale'])*(1+F(r,1<<44)) for (_,c,_),r in zip(j['w'],h)]
 return x,w
def source(j,X,W):
 from vectorcad.reader import net_at
 def ax(t):return dict(degree=t[0],size=t[1],periodic=bool(t[2]),knots=t[3])
 m,n=j['G'][3:5]
 return net_at(dict(u=ax(m),v=ax(n),H=[[None]*n[1]for _ in range(m[1])]),X,W)
def send(j,z):
 from triminfo.check import sender
 from tieproof.verify import norm,valid
 x,w=material(j,z);a=source(j,x,w)
 q,data=sender(a,j['t'],'B',j['b'])
 assert signature(data)==signature([j['G'],j['W']]) and norm(a)==w
 assert int(valid('D',norm(a),norm(q)))==j['D']
def go():
 extra=read('Extra-21');U=read('Public-20');R=read('Ledger-21')['jobs'];V=read('Evidence-21')
 stat=Counter();closure=Counter()
 for h,books in V.items():
  j=U['jobs'][h];v=Audit(j,U['geo'][j['geom']])
  Z=list(books)
  if h in extra:
   for key,s in extra[h].items():
    prefix=s['prefix']
    expected=[]
    for name in key:
     for r in R[h][name]['steps']:
      if [r['ix'],r['y']]not in expected:expected.append([r['ix'],r['y']])
    assert expected==prefix
    for k in ['candidates','after']:
     if k not in s:continue
     f=s[k]
     f['prefix']=prefix if k=='candidates'else prefix+[[s['i'],s['received']]]
     v.verify(f)
     if f.get('rays') and k=='candidates':
      i=s['i'];assert i==f['rank']['R']
      assert v.a[i]==s['address']
      if key=='B':
       closure['opposite']+=1
       closure['weight']+=int(any(r['kind']=='weights'for r in f['rays']))
     stat['diagnostic']+=len(f.get('rays',[]))
     Z.append(f)
  if len(sys.argv)>1:
   seen=set()
   for f in Z:
    if 'anchor'not in f:continue
    for z in [f['anchor']]+[q['end']for q in f.get('rays',[])]:
     s=signature(z)
     if s in seen:continue
     send(j,z);seen.add(s);stat['sender']+=1
 print('PASS diagnostic and optional original writer',stat,closure)
if __name__=='__main__':
 if len(sys.argv)>1:sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
 go()
