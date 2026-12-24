"""Minimax over ordered binary residual-pole and weight prefixes. Each costs one bit."""
from Gate43 import *
from functools import lru_cache
def state(z,words):
    r=deepcopy(z)
    for i,word in enumerate(words):
        B=r['box'][0]if i==0 else r['poles'][i-1]['code']
        l,u=map(F,B)
        for b in word:
            v=(l+u)/2
            if b=='0':u=v
            else:l=v
        B[:]=[str(l),str(u)]
    return r
def oracle(z,flag,words):
    S=systems(state(z,words),flag)
    g=result(S['good'])
    if 'point'not in g:
        a=next((r['point'] for k,v in S.items() if k.startswith('peak') and 'point'in (r:=result(v))),None)
        if a is None:return dict(stop='conflict')
        return dict(stop='noGood',dual=g['empty'],source=a)
    for j in z['region']:
        t=result(S['local'+str(j)])
        if 'point'in t:return dict(good=g['point'],bad=t['point'],zone=j)
    return dict(stop='noLocalBad',dual=[result(S['local'+str(i)])['empty'] for i in z['region']],source=g['point'])
def design(z,flag,onlyW=False):
    fields=1+len(z['poles'])
    @lru_cache(None)
    def answer(words):return oracle(z,flag,words)
    def step(w,i,x):return w[:i]+(w[i]+str(x),)+w[i+1:]
    @lru_cache(None)
    def decision(w,h):
        y=answer(w)
        if 'stop'in y:return True,y
        if not h:return False,y
        eliminated=[]
        for i in range(1 if onlyW else fields):
            children=[]
            for b in (0,1):
                success,tree=decision(step(w,i,b),h-1)
                if not success:
                    eliminated.append([i,b,tree]);break
                children.append(tree)
            if len(children)==2:return True,dict(ask=i,children=children)
        return False,dict(forced=eliminated)
    w=('',)*fields;last=None
    for h in range(5):
        ok,t=decision(w,h)
        if ok:return dict(depth=h,tree=t,impossible=last,visited=answer.cache_info().misses)
        last=t
    raise ValueError('budget not certified')
def anchors(z):
    U=systems(z,False);names=list(range(len(z['poles'])));required=names[:]
    def gateSet(I):
        return result({k:v for k,v in U['good'].items() if k[0]!='g' or int(k[1:])in I})
    ref=gateSet(names)['range']
    for j in names:
        if gateSet([i for i in required if i!=j])['range']==ref:required.remove(j)
    # Deletion changes the projection even when the two guards not in the core are imposed.
    omissions=[]
    for j in required:
        K=gateSet([i for i in names if i!=j]);L=K['range'];assert L!=ref
        v=(ref[0]+L[0])/2 if L[0]<ref[0] else (ref[1]+L[1])/2
        F0={k:v0 for k,v0 in U['good'].items()if k!='g'+str(j)}
        omissions.append([j,fiber(F0,v)['point']])
    return dict(core=required,omissions=omissions)
def run():
    v=json.loads(Path('Input43.json').read_bytes());T={x['name']:x for x in v}
    out={'gap':design(T['open'],True),'chain':design(T['chain'],False),
        'weight':design(T['chain'],False,True),'projection':anchors(T['chain'])}
    for t in ['gap','chain','weight']:
        s=out[t];print(t,s['depth'],s['visited'],'states')
    print('core',out['projection']['core'])
    Path('Plans43.json').write_text(json.dumps(out,default=str,indent=1),encoding='utf8')
if __name__=='__main__':run()
