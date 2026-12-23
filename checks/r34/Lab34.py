"""Post-selection tests. Generates sources after selection. No future history to chooser."""
from Choose34 import *
from Generate34 import cases
from Unify34 import fit,strip,leak
from time import perf_counter
import csv
def reach(read,e,z):
    r,l,h=read;f=pval(r,*z)
    return round(min(f*l,f*h)-e),round(max(f*l,f*h)+e)
def common(R,e,a,b):
    l,h=reach(R,e,a);i,j=reach(R,e,b)
    return max(l,i) if max(l,i)<=min(h,j) else None
def proof(d,menu,choice):
    # Explicit two sources. Minimax over the declared address interface only.
    pr=domain(d);g=d['gamma'];e=d['noise_um']/d['step_um']
    groups={}
    for q,(r,l,h) in menu.items():groups.setdefault(r,[]).append(q)
    one=[]
    for r,P in groups.items():
        matched=None
        for t in [0,1,-1,F(4,5),-F(4,5),F(4,3),-F(4,3)]:
            u=t*g;v=pr[0]*u
            a=(H-g,u,v);b=(H+g,-u,-v)
            if legal(pr,u,v) and pval(r,*a)==pval(r,*b):
                matched=(a,b);break
        if matched is None:
            for t in range(-50,51):
                u=F(t,100);v=pr[0]*u
                a=(H-g,u,v);b=(H+g,-u,-v)
                if all(common(menu[q],e,a,b)!=None for q in P):
                    matched=(a,b);break
        if matched:one.append(dict(p=matched,sites=P))
    def search():
        ep=[(H-g,H+g)]
        if d['contract']=='review':
            ep.extend([(H-g,H+F(1,100)),(H,H+g)])
        options=[F(0),F(2,15),-F(2,15)]+[F(i,100) for i in range(-23,24) if i]
        reps=list(dict.fromkeys(menu.values()))
        for s,z in ep:
            for u,v in product(options,repeat=2):
                if not legal(pr,u,v):continue
                a=(s,u,v);b=(z,-u,-v)
                if all(common(R,e,a,b)!=None for R in reps):
                    return dict(pair=[a,b],transcript=[[q,common(R,e,a,b)] for q,R in menu.items()])
    full=search() if not choice else None
    return dict(single=one,covered=sum(len(j['sites']) for j in one),universal=full)
def replay(d,menu,c):
    g=d['gamma'];pr=domain(d);e=d['noise_um']/d['step_um']
    points=c['points'];results={};tests=0
    for s in sorted({Z,H-g,H,H+g,O,(1-g)/2,(1+g)/2}):
        if d['contract']=='hard' and abs(s-H)<g:continue
        for u,v in verts(pr)+[(Z,Z),(F(1,4),F(pr[0],4))]:
            bounds=[reach(menu[q],e,(s,u,v)) for q in points]
            for k in product(*(range(a,b+1) for a,b in bounds)):
                verdict=decode(c,k)
                assert verdict in ('pass','reject','review')
                if verdict=='review': assert abs(s-H)<g and d['contract']=='review'
                else:assert (verdict=='pass')==(s<=H)
                results[verdict]=results.get(verdict,0)+1;tests+=1
    return dict(count=tests,by_output=results)
def main():
    out={};logs=[]
    for name,d in cases().items():
        tic=perf_counter();menu=table(d);S=select(d);after=perf_counter()
        c=S['selected'];pr=domain(d);m=0;U={}
        # Check all observed sign patterns with a separate arbitrary-dimension solver.
        for r,b in product(set(t[0]for t in menu.values()),repeat=2):
            s=[signs(q)[1:] for q in (r,b)]
            a,reason=fit(s,[v[0] for v in strip(*pr)])
            test=structure(pr,(r,b))[0]
            assert bool(a)==(test in ['closed','constant'])
            if a:
                if a not in U:U[a]=leak(a,2,strip(*pr))
                assert U[a] is None
                m+=1
        P=proof(d,menu,c)
        record=dict(S=S,proof=P,owner_checks=m)
        if c:record['replay']=replay(d,menu,c)
        status='two' if c and P['covered']==len(menu) else 'upper-two' if c else 'impossible' if P['universal'] else 'open'
        record['status']=status;out[name]=record
        p=c['points'] if c else []
        logs.append([name,len(menu),S['counts']['all'],S['counts']['direct'],S['counts']['signs'],S['counts']['closed'],S['counts']['both'],S['counts']['filled'],S['representative_evaluations'],status,p,record.get('replay',{}).get('count',0),round(after-tic,5),round(perf_counter()-after,5)])
        print(name,status,p,P['covered'],P['universal'] and P['universal']['pair'])
    put('Tests34.json',out)
    with open('Cost34.csv','w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow('model sites pairs direct signs closed both padded scored status selected replays search_s post_s'.split());w.writerows(logs)
if __name__=='__main__':main()
