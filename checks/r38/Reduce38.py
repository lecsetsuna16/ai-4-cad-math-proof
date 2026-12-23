"""Take a sparse refutation log, retain only ancestors of one empty row.
No full outcome-cell atlas is created. A separate checker re-enumerates all
canonical tests needed by indicated rows without using this reducer."""
from Demand38 import *
def trace(m,out):
    if out['status']!='NO':return out
    prior=out['drop'];target=out['reason']
    def cell(t,x):
        u=m.all
        for q in bitids(t):u&=m.parts[q][m.actions[q].responses[x]]
        return u
    # Re-index only recorded removals. The verifier, not this index, is
    # responsible for checking that no supporting leaf was omitted.
    entries=[(t,cell(t,x),h,y)for t,x,h,y in prior]
    wanted=set()
    def need(row,Q,limit):
        for k,(t,u,d,y)in enumerate(entries):
            if k in wanted or d>=limit or not (u>>row)&1 or not t&Q:continue
            wanted.add(k)
            v=(u&-u).bit_length()-1
            diff=sum(1<<q for q in bitids(t)if m.actions[q].responses[v]!=m.actions[q].responses[y])
            assert diff
            need(y,diff,d)
    need(target,(1<<len(m.actions))-1,10**6)
    return dict(out,raw_records=len(prior),drop=[prior[k]for k in sorted(wanted)])
def main():
    D=json.load(open('Demand38.json'))
    out={}
    for n,z in D.items():
        if z['status']!='NO':continue
        r=trace(make(n),z);out[n]=r
        print(n,len(z['drop']),len(r['drop']))
    save('Local38.json',out)
if __name__=='__main__':main()
