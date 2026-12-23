"""Declared synthetic stress modifications. All use the fast proof,
which deliberately leaves unproved cases open. No field or label lookup."""
from Quick36 import *
def generate():
    d=read('Panel36.json')
    alt=lambda **k:dict(d,**k)
    return dict(base=d,coupling=alt(b=Q(1,8)),denominator=alt(weight_unit=Q(1,1024)),
        edge=alt(hole=(Q(5,8),H,Q(9,100))),registration=alt(rho_um=650),
        counting=alt(eta=Q(3,40)),near=alt(eta=Q(9,100)),
        coarser=alt(eta=Q(1,10)),outside=alt(rho_um=1200))
def main():
    R={}
    for name,d in generate().items():
        if Q(d['rho_um'],d['size_um'])>d['flat']:
            R[name]=dict(state='outside-flat-box');continue
        q=fast(d)
        all_zero=any(a.get('obstruction')and list(a['ids'])==q['legal']for a in q['tests'])
        if d['eta']>=Q(1,10):
            # t=0, s=+-g, nominal positions, independent errors of opposite sign
            assert d['g']-d['eta']==H
            all_zero=True
        state='exact-three' if q['exact_three'] else 'infinite' if all_zero else 'open'
        print(name,state,q['choice'])
        R[name]=dict(state=state,proof=q)
    save('Fixtures36.json',generate());save('Cases36.json',R)
if __name__=='__main__':main()
