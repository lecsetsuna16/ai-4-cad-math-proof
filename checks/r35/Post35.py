"""Post-freeze endpoint test and actual decision tables. No labels.
Use the first endpoint-disjoint interval-certified template in lexicographic order."""
from Batch35 import *
from Intervals35 import *
def table_for(args,g,save):
    P,I,e,R=args;C,B=model(*args)
    C.sort(key=lambda d:(bool(d[1]),bool(d[0]),-len(d[3])))
    rows={}
    for k in product(*B):
        S=intersect(I,C,B,k)
        if not S:continue
        low=bool(cap(S,[(I[0],True,-g,True)]));high=bool(cap(S,[(g,True,I[1],True)]))
        if low and high:return None
        if low or high:rows[str(k)]='pass' if low else 'reject'
    put(save,rows)
    return len(rows)
def trial(name,d,trial):
    rep=subsets(d,trial)
    out=dict(verified=sum(q['status']=='disjoint' for q in rep),rows=rep)
    for c,ans in zip(trial['templates'],rep):
        if ans['status']=='disjoint':
            n=table_for(inputs(d,c['points']),d['gap'],'Decoder35-'+name+'.json');assert n
            out.update(chosen=c['points'],codes=n)
            break
    return out
def main():
    T=load('Trials35.json');V=suites();out={}
    for name in ('base','error','scale','coarse'):
        d=V[name];out[name]=trial(name,d,T[name])
        print(name,out[name]['verified'],out[name].get('chosen'),out[name].get('codes'))
    put('Post35.json',out)
if __name__=='__main__':main()
