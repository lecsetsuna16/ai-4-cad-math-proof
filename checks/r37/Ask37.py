"""Receiver for a public template and arbitrary PAID history, no hidden files.
Each positional token after the file is one paid batch (comma-separated).
X2 / Y2 are the decoded full prefix, even if only one extra bit crossed the wire."""
import argparse
from Drift37 import build_cont
from Policy37 import DP,price,EMPTY,F,json,read,compile_model,Outside
def receiver(file,past,delay=F(0),left=None,serial=False,drift=None,budget=None):
    d=read(file)
    if delay<0 or (left is not None and left<0) or (budget is not None and budget<0):
        raise ValueError('nonnegative limits required')
    if drift is not None:
        if d['model']!='paired' or not 0<=drift<=1:raise Outside('unsupported drift')
        m=build_cont(d,drift)[0]
    else:m=compile_model(d)
    S=m.all;paid=0;cache=EMPTY;asked=set();H=[]
    for j,word in enumerate(past):
        queries=word.split(',')
        B=[];A=[]
        for q in queries:
            name,r=q.split('=')
            if name in asked:raise ValueError('this endpoint caches earlier replies')
            asked.add(name);B.append(m.names.index(name));A.append('U'if r=='U'else int(r))
        c,cache,T=m.step(S,tuple(B),cache)
        paid+=c;S=T.get(tuple(A),0)
        H.append(dict(batch=j+1,fee=c,low=(S&~m.high).bit_count(),high=(S&m.high).bit_count()))
        if not S:break
    out=dict(actions_paid=paid,rounds_consumed=len(H),parsed=H,previous_total=str(paid+delay*len(H)),
             remaining_rows=S.bit_count(),credit=cache)
    if m.stop(S):return dict(out,status=m.stop(S),worst_new='0')
    D=DP(m,serial=serial);P=D.solve(S,cache)
    if not P:return dict(out,status='inseparable')
    opts=[p for p in P if left is None or len(p)<=left]
    if not opts:return dict(out,status='round_limit')
    best=min(opts,key=lambda p:(price(p,delay),len(p),p))
    c=price(best,delay)
    if budget is not None and c>budget:return dict(out,status='budget_limit',required=str(c))
    B=P[best][0];f=m.bill(B,cache)[0]
    return dict(out,status='ask',next=[m.names[i] for i in B],next_fee=f,
                worst_new=str(c),tail=best,offline_states=len(D.memo))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model');p.add_argument('batches',nargs='*')
    p.add_argument('--serial',action='store_true');p.add_argument('--drift',type=F)
    p.add_argument('--left',type=int);p.add_argument('--delay',type=F,default=F(0))
    p.add_argument('--budget',type=F)
    a=p.parse_args()
    try:out=receiver(a.model,a.batches,a.delay,a.left,a.serial,a.drift,a.budget)
    except (Outside,AssertionError) as e:out=dict(status='unproved',detail=str(e))
    except (ValueError,KeyError) as e:out=dict(status='invalid input',detail=str(e))
    print(json.dumps(out))
if __name__=='__main__':main()
