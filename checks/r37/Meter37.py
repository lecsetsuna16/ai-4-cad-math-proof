"""Byte traces and deterministic baselines. No hidden labels used to pick a test.
Four bits encode a test id, five encode a batch length, two independent frames."""
from Drift37 import build_cont
from Policy37 import *
import csv
def observe_cost(m,B,results,cache):
    ask=f'{len(B):05b}'+''.join(format(i,'04b')for i in B)
    reply='';nt=0;jt=0;f=0;weight=0
    for i,r in zip(B,results,strict=True):
        a=m.actions[i];name=a.name
        if name.startswith('M'):
            val=15 if r=='U'else r+1
            assert 0<=val<16
            reply+=format(val,'04b');nt+=int(r!='U');jt+=1
        elif name.startswith(('C','J')):
            reply+=str(r);jt+=1
        elif name=='R':reply+=format(r+1,'02b');nt+=1
        elif name=='F':reply+=format(r,'06b');f+=1
        elif a.field>=0:
            l=a.depth-cache[a.field]
            reply+=format(r%(2**l),'0'+str(l)+'b');weight+=l
        else:reply+=str(r);weight+=1
    def pack(s):return bytes(int(s[i:i+8].ljust(8,'0'),2)for i in range(0,len(s),8)).hex()
    req,rep=pack(ask),pack(reply)
    return dict(request=req,answer=rep,request_bits=len(ask),answer_bits=len(reply),
        wire_bytes=(len(req)+len(rep))//2,measurements=nt,box_checks=jt,weight_bits=weight,fallback=f)
def greedy(m,rule):
    def node(S,cp):
        if m.stop(S):return dict(verdict=m.stop(S))
        def conflicts(m0):return (m0&m.high).bit_count()*(m0&~m.high).bit_count()
        best=None
        for i,a in enumerate(m.actions):
            c=m.credit(i,cp)
            if not c:continue
            cells=[x&S for x in m.parts[i].values()if x&S]
            if len(cells)<2:continue
            if rule=='cheap':k=0
            if rule=='weight':k=0 if a.name[0] in 'XYH'else 1
            if rule=='trim':k=0 if a.name[0] in 'JC'else 1
            if rule=='cut':k=-F(conflicts(S)-max(map(conflicts,cells)),c)
            if rule=='size':k=-F(S.bit_count()-max(x.bit_count()for x in cells),c)
            v=k,c,i
            if best==None or v<best:best=v
        assert best
        _,c,i=best;f,cc,W=m.step(S,(i,),cp)
        return dict(buy=[m.names[i]],fee=c,branches=[[ans,node(y,cc)] for ans,y in W.items()])
    return node(m.all,EMPTY)
def routes(m,t):
    out=[]
    def rec(S,T,cache,H):
        if m.stop(S):
            assert T['verdict']==m.stop(S)
            out.append(dict(steps=H,classes=S.bit_count(),label=m.stop(S)))
            return
        B=[m.names.index(a)for a in T['buy']]
        c,cp,R=m.step(S,B,cache)
        assert c==T['fee']
        for ans,s in R.items():
            E=dict(buy=T['buy'],fee=c,receipts=ans,prior=S.bit_count(),left=s.bit_count(),
                   low=(s&~m.high).bit_count(),high=(s&m.high).bit_count(),**observe_cost(m,B,ans,cache))
            W=next(branch for k,branch in T['branches']if tuple(k)==ans)
            rec(s,W,cp,H+[E])
    rec(m.all,t,EMPTY,[])
    assert sum(x['classes']for x in out)==len(m.worlds)
    return out
def run():
    rows=[];out={};header='model method tail first max_fee max_rounds max_actions reply_bits request_bits wire_bytes measures box_checks weight_bits fallback leak_leaves classes leaves'.split()
    d=read('Shell37.json')
    for name,m,V in [('orig',compile_model(read('Base37.json')),read('BaseTrees37.json')),
                     ('band',compile_model(d),read('ShellTrees37.json'))]+[
        (name,build_cont(d,F(k))[0],read('Drift37.json')[k]) for name,k in
        [('small','41/100'),('middle','9/20'),('large','1')]]:
        paths={}
        def record(kind,t):
            A=routes(m,t);P=[z['steps']for z in A];n=max(map(len,P))
            def amount(z,k):return sum(a[k]for a in z)
            def worst(k):return max(amount(z,k)for z in P)
            tail=[max(amount(z,'fee')for z in P if len(z)>=i)for i in range(1,n+1)]
            rows.append([name,kind,'/'.join(map(str,tail)),'+'.join(t['buy']),worst('fee'),n,
                max(sum(len(a['buy'])for a in z)for z in P),
                *[worst(k)for k in ('answer_bits','request_bits','wire_bytes','measurements','box_checks','weight_bits','fallback')],
                sum(z['steps'][-1]['low']*z['steps'][-1]['high']>0 for z in A),len(m.worlds),len(A)])
            paths[kind]=A
        for mode in ['batch','serial']:
            for i,p in enumerate(V[mode]['policies']):record(mode+str(i),p['tree'])
        for rule in ('cheap','trim','weight','size','cut'):record(rule,greedy(m,rule))
        out[name]=paths
    with open('Prices37.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
    import gzip
    Path('AllPaths37.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
    save('Examples37.json',[next(x for x in out['band']['batch1'] if x['steps'][0]['receipts']==(1,) and
        x['steps'][1]['receipts']==(5,0,1)),next(x for x in out['large']['batch1']if x['steps'][0]['receipts']==(1,)and
        x['steps'][1]['receipts']==(0,0,3))])
    print('verified',sum(len(P)for V in out.values()for P in V.values()),'paths for',len(rows),'method/condition rows')
if __name__=='__main__':run()
