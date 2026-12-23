"""Predeclared developments. Separate the pricing scan from primary results."""
from Policy37 import *
from copy import deepcopy
def fixtures():
    d=read('Shell37.json')
    alt=lambda **k:dict(d,**k)
    return dict(paired=d,mirror=alt(cross=True),known=alt(calibration=[d['calibration'][0]]),
        uniform=alt(prefix=[[1,2],[1,2]]),pricy=alt(prefix=[[2,5],[4,7]]),
        no_side=alt(J=[1,1,None,None],M=[2,2,None,None]),
        tight_fallback=alt(fallback=5),shift=alt(edge_shift=F(9,10000),position=F(1,800)),
        drift_outside=alt(calibration=[[-1,1]]))
def scans():
    b=read('Base37.json')
    # Nonconstant response prices, integer. Find first exact gap vs
    # buying a tree only on max fee and max batches.
    for i,j,k in product(range(1,4),range(1,6),range(2,7)):
        yield dict(b,J=[1,1,1,i],H=[1,1,3,j],M=[2,2,2,k])
def change(f):
    m=compile_model(f);z,_=summary(m)
    for l,r,b,c,v in z['prices']:
        t=(l+r)/2 if r!=None else l+1
        wrong=min(p[0]+len(p)*t for p in z['profiles'])
        if b+c*t<wrong:return dict(config=f,delay=t,naive=wrong,true=b+c*t,results=z)
def main():
    data={}
    for name,d in fixtures().items():
        try:m=compile_model(d)
        except Outside as e:
            data[name]=dict(state='unproved',reason=str(e));continue
        z,_=summary(m);data[name]=dict(config=d,results=z)
        print(name,z['profiles'],z['prices'])
    save('Variants37.json',data)
    for n,d in enumerate(scans()):
        q=change(d)
        if q:
            q['trials']=n+1
            print('pricing exception',n+1,d['J'],d['H'],d['M'],q['delay'],q['true'],q['naive'],q['results']['profiles'])
            save('Pricing37.json',q);break
    else:
        print('no pricing counterexample',n+1);save('Pricing37.json',dict(trials=n+1))
if __name__=='__main__':main()
