"""Development fixtures. Freezes public rules, then audits per-site certificates."""
from Locate35 import *
from Intervals35 import model,intersect
import csv
from time import perf_counter
def suites():
    d=load('Sheet35.json')
    def change(**kw):return dict(d,**kw)
    alpha=1-F(1,10**6)/(F(3,2)-F(1,1000))
    touch=F(49,20)-F(31,20)/alpha
    return dict(base=d,symmetric=change(plane=(1,1,1)),
     left=change(plane=(1,-2,1),width=F(359,400)),
     touch=change(plane=(1,-2,1),width=touch),
     right=change(plane=(1,-2,1),width=F(91,100)),
     new=change(plane=(2,3,1)), other=change(plane=(1,3,2)),
     shifted=change(circle=(F(9,16),H,F(7,50))), error=change(eta_um=F(7,100)),
     coarse=change(eta_um=F(2,5)), reg=change(rho_um=F(300)),scale=change(scale=F(9,10)))
def inputs(d,Q):
    M=build(d)[0]
    return dom(d),d['interval'],d['eta_um'],tuple(M[tuple(p)] for p in Q)
def subsets(d,ans):
    # Endpoint screening is exact only for interval-certified combinations.
    records=[]
    for rec in ans['templates']:
        args=inputs(d,rec['points'])
        P,I,e,R=args;C,B=model(*args);vertices0=[-d['gap'],d['gap']]
        Y=[set(),set()]
        C.sort(key=lambda z:(-len(z[3]),abs(z[1])))
        for k in product(*B):
            from Core35 import level
            for i,s in enumerate(vertices0):
                for dep in C:
                    z,op=level(dep,B,k);r=s*(dep[0]+s*dep[1])
                    if r>z or op and r==z:break
                else:Y[i].add(k)
        status='unknown-gap' if rec['stage']=='gap' and not (Y[0]&Y[1]) else 'conflict' if Y[0]&Y[1] else 'disjoint'
        records.append(dict(index=rec['index'],sizes=list(map(len,Y)),conflicts=len(Y[0]&Y[1]),status=status,
                      common=sorted(Y[0]&Y[1])[:1]))
    return records
def main():
    logs=[];output={};D=suites();put('Public35.json',D)
    for key,d in D.items():
        tic=perf_counter();ans=measure(d);mid=perf_counter()
        X=ans['choice'];s=Counter(x['stage'] for x in ans['templates'])
        if key=='base':ans['endpoints']=subsets(d,ans)
        if X:
            args=inputs(d,X['points'])
            if key in ['base','symmetric','left','touch','right']:
                ans['exact']=total(args,'Full35-sheet-'+key+'.json.gz')
                assert ans['exact']['conflicts']==0
                if ans['certified_interval']:assert ans['exact']['split']==0
        stop=perf_counter()
        output[key]=ans
        info=[key,ans['counts']['total_sites'],ans['counts']['triples'],ans['counts']['signs'],len(ans['templates']),
              *[s[n]for n in ['shape','range','local','verified-by-cuts','gap']],
              ans['counts']['family_interval'],ans['counts']['sum_cert'],ans['counts']['family_and_sum'],
              X and X['points'],X and X['stage'],round(mid-tic,4),round(stop-mid,4)]
        logs.append(info);print(info)
    put('Trials35.json',output)
    with open('Costs35.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('model sites triples signs reps shape range local cuts gap family_interval sum_bound both chosen stage choose_s audit_s'.split());w.writerows(logs)
if __name__=='__main__':main()
