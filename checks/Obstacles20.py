"""Strictly retrospective adversarial audit, after the scored runs are fixed.
Projection proposes a perturbation only. Accept only if exact re-encoding and
all rounded reports agree. No assumption of full rank."""
from Select20 import *
from Exact20 import *
from collections import Counter
import sys
root=Path(sys.argv[1]);sys.path.insert(0,str(root))
from weightaudit.review import BASE,load_input
from weightaudit.review_math import pieces,signature,project
from vectorcad.reader import net_at
from triminfo.check import sender
from tieproof.verify import norm,valid
from blindfield.check import record
def proposals(j,g,X,W,trace,G):
 Q,p=decoded(j);L,r,H=np.asarray(j['w'],float).T/j['wscale']
 w=np.array(W,float);x=np.array(X,float)
 Y=(G*w)@x/(G@w)[:,None]
 V=(G*r)@np.array(Q,float)/(G@r)[:,None]
 use=[g['addresses'].index(v[0])for v in trace]
 # Fix a true maximum and use the symmetric part of each weight interval.
 margin=np.maximum(np.minimum(w-L,H-w),0);margin[np.argmax(w)]=0
 J=(x[None,:,:]-Y[:,None,:])*G[:,:,None]*margin[None,:,None]/(G@w)[:,None,None]
 cols=J.transpose(0,2,1).reshape(-1,len(w))
 M=J[use].transpose(0,2,1).reshape(-1,len(w))
 U,s,T=np.linalg.svd(M,full_matrices=False)
 A=T[s>1e-12*max(s[0],1e-16)]
 D=cols-(cols@A.T)@A
 best=[]
 for z in [D,np.sign(D)-(np.sign(D)@A.T)@A]:
  a=z/np.maximum(abs(z).max(1)[:,None],1.e-25)
  for sign in [1,-1]:
   trial=w+.998*sign*a*margin
   for k in range(3):
    S=trial[k::3];M=G*S
    U=(M@x)/M.sum(1)[:,None]
    score=np.linalg.norm(U-V,axis=1)
    for i in np.argsort(-score)[:3]:
     if score[i]>j['t']/1000:best.append((score[i],int(i),a[3*i+k]*sign))
 best.sort(key=lambda a:-a[0])
 for t,i,d in best[:16]:
  alt=[]
  for u,v,(l,m,h) in zip(W,d,j['w']):
   radius=min(u-F(l,j['wscale']),F(h,j['wscale'])-u)
   alt.append(u+radius*F(round(v*.998*(1<<32)),1<<32))
  yield g['addresses'][i],alt
def main():
 U=load();Rec=load('Receipts');Bill=load('Invoice')
 panel=json.loads((BASE/'panel.json').read_text(encoding='utf8'))
 out={};count=Counter()
 for i in range(20):
  ids=[h for h in Rec if Bill['jobs'][h]['face']=='N%02d'%(i+1)and not U['jobs'][h]['D'] and Bill['jobs'][h]['truth']=='母面通过']
  if not ids:continue
  _,a,P0,mask=load_input(i,panel)
  X=[project(p)for row in a['H']for p in row];W=norm(a)
  for h in ids:
   j=U['jobs'][h];g=U['geo'][j['geom']]
   b,m=sender(a,j['t'],'B',j['b'])
   assert signature([*m,g['T']])==h and not valid('D',W,norm(b))
   Q=pieces(b);G=phi(g,len(W));r=Rec[h];proved=set()
   assert len(r['A']['path'])==len(r['C']['path'])==4
   out[h]={}
   for path in ['AC','A','C']:
    if set(path)<=proved:continue
    hist=[z for u in path for z in r[u]['path']]
    for uv,alt in proposals(j,g,X,W,hist,G):
     model=net_at(a,X,alt)
     truth=pieces(model)
     if not all(record(truth,Q,mask,f)[0]['reply']==y==record(P0,Q,mask,f)[0]['reply'] for f,y,_ in hist):continue
     info,q=record(truth,Q,mask,uv)
     if q<=F(j['t'],1000)**2:continue
     x,msg=sender(model,j['t'],'B',j['b'])
     assert norm(model)==alt and max(alt)==1 and signature([*msg,g['T']])==h and signature(x)==signature(b)
     assert not valid('D',alt,norm(x))
     out[h].update(xyz=[list(map(str,u))for u in X],w=list(map(str,W)))
     out[h][path]=dict(uv=uv,alt=list(map(str,alt)),reply=info['reply'],over_nm=info['nm'])
     proved.update(path)
     break
   count[''.join(sorted(proved)) or 'none']+=1
   print(i+1,j['t'],j['b'],''.join(sorted(proved)) or '-',flush=True)
 print(count)
 dump('Obstacles',out)
if __name__=='__main__':main()
