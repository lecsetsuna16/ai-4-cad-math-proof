"""Freeze the base choices and re-sign at the higher error.
The table is built solely from the declared surface, menu and instrument."""
from Post35 import *
def build_reuse():
    d=suites()['error']
    Q=measure(suites()['base'])['choice']['points']
    args=inputs(d,Q)
    assert screen(*args)['stage']=='shape'
    n=table_for(args,d['gap'],'Same35.json')
    assert n
    print(Q,'same-site hard codes',n)
    t=total(args);a,b=t['conflicts'],t['end_conflicts']
    assert a==b==0
    D=load('Same35.json')
    print('sum=6',[(k,v)for k,v in D.items() if sum(map(int,k[1:-1].split(',')))==6][:8])
if __name__=='__main__':
    if len(sys.argv)==4:
        print(load('Same35.json').get(str(tuple(map(int,sys.argv[1:]))),'incompatible-under-contract'))
    else:build_reuse()
