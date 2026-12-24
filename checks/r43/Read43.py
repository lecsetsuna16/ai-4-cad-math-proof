"""On-line receiver. Only the pre-verified public plans and actual reply digits are used."""
import sys,json,gzip
from pathlib import Path
from Ask43 import ask
from functools import lru_cache
@lru_cache(None)
def load(k):
    return json.loads(gzip.decompress(Path(k+'43.json.gz').read_bytes()))
def advance(mode,reply=''):
    if mode in ['chain','gap','vector']:return ask(mode,reply)
    if set(reply)-set('01'):return {'state':'invalid'}
    if mode=='fixed':
        t=load('Continuous');J=t['staticDepths'];p=0;W=[]
        if not reply:return dict(state='batch',additional=J)
        for k in J:W.append(reply[p:p+k]);p+=k
        if len(reply)!=p:return {'state':'bad_length'}
        key=','.join(W)
        if key not in t['staticLeaves']:return {'state':'outside_box'}
        rec=t['staticFeasibility'][key]
        if 'conflict'in rec:return {'state':'promise_conflict'}
        a=t['staticLeaves'][key]
        return dict(state='reject' if t['library'][a][3]>0 else 'accept',proof=a)
    if mode not in ('three','threeFixed','batch'):return {'state':'invalid'}
    T=load('Batch'if mode=='batch'else 'Trade')
    node=T['fixedPlan'if mode=='threeFixed'else 'policy']
    if mode=='threeFixed':
        J=T['static']
        if not reply:return dict(state='batch',additional=J)
        if len(reply)!=sum(J):return {'state':'bad_length'}
        r=reply;bits=[]
        for i,k in enumerate(J):
            b=r[:k];r=r[k:]
            h=int(b or '0',2)
            from fractions import Fraction
            l,u=([0,Fraction(31,5)]if i<2 else [-2,Fraction(22,5)])
            if not ((l+2)*2**k//16<=h<=(u+2)*2**k//16):return {'state':'outside_box'}
            bits.append(b)
        while 'ask'in node:
            j=node['ask'];node=node['children'][bits[j][0]];bits[j]=bits[j][1:]
        if 'conflict'in node:return {'state':'promise_conflict'}
        return {'state':'accept' if 'accept'in node else 'reject'}
    W=['']*4;rest=reply
    while 'ask'in node or 'buy'in node:
        if 'ask'in node:
            i=node['ask']
            if not rest:return dict(state='ask',field='mode'+str(i))
            if rest[0]not in node['children']:return {'state':'outside_box'}
            node=node['children'][rest[0]];rest=rest[1:]
        else:
            J=node['buy']
            if not rest:return dict(state='batch',additional=J)
            if len(rest)<sum(J):return {'state':'incomplete_batch'}
            for i,k in enumerate(J):W[i]+=rest[:k];rest=rest[k:]
            h=','.join(W)
            if h not in node['reply']:return {'state':'outside_box'}
            node=node['reply'][h]
    if rest:return {'state':'excess'}
    for label in ('accept','reject','conflict'):
        if label in node:return dict(state=label,proof=node[label])
    raise AssertionError
if __name__=='__main__':print(json.dumps(advance(*sys.argv[1:])))
