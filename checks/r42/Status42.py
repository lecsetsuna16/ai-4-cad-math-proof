"""Fees for a declared wire format only. Synthetic point interface."""
from pathlib import Path
import json,csv
from fractions import Fraction as F
if not __debug__:raise RuntimeError
def run():
    t=[]
    def add(family,kind,b,n,m,bmin,note):
        real=kind=='real'
        addr=(2*b+2)*m if m is not None else None
        payload=None if real or m is None else 6*m
        total=4+addr+payload if payload else None
        t.append(dict(model=family,meter=kind,b=b,minimum_b=bmin,N_lower=n,N_upper=m,address_bits=addr,reply_bits=payload,
                    batch_roundtrips=1 if m else None,explicit_bits=total,explicit_bytes=(total+7)//8 if total else None,
                    synced_bits=payload+4 if payload else None,scope=note))
    # Old circle addresses use b bits for the wrapped first coordinate.
    for b,kind,m in [(7,'real',9),(7,'quant',10),(8,'quant',9)]:
        add('old_periodic',kind,b,m,m,4,'b8 is the first depth with nine quantized reads')
        a=t[-1];a['address_bits']-=m
        if kind=='quant':
            a['explicit_bits']-=m;a['explicit_bytes']=(a['explicit_bits']+7)//8
    A=json.loads(Path('Plan42.json').read_bytes())
    for key,d,k in [('one',9,0),('smooth_join',16,1),('double_knot',25,2)]:
        for m in ('real','quant'):
            a=next(z for z in A if z['k']==k and any(F(s['C'])*(1 if m=='real' else 2)<5 for s in z['choices']))
            add(key,m,a['b'],d,d,a['b'],'minimum adaptive and fixed')
    add('smooth_join','quant',2,None,None,3,'impossible at b2 (same 23 codes)')
    for m in ('real','quant'):
        add('six_caps',m,3,6,6,3,'dimension 5, 6 required')
    add('stationary_H16','real',3,36,79,3,'b3 upper and grid packing')
    add('stationary_H16','quant',3,79,79,3,'all surviving sites mandatory')
    add('stationary_H16','quant',5,26,55,3,'55 sufficient, continuous packing 26')
    for z in json.loads(Path('Move42.json').read_bytes()):
        n=len(z['chosen']);assert n==len(z['forced'])**2
        add('translation','quant',z['b'],n,n,5,'required and sufficient at this depth')
    add('independent_shift','quant','all',None,None,None,'impossible including continuous locations')
    with open('Costs42.csv','w',encoding='utf8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=t[0].keys());w.writeheader();w.writerows(t)
    print('wire format examples',len(t))
if __name__=='__main__':run()
