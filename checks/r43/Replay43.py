"""Offline evaluator. Each terminal certified attainable by one complete source."""
from fractions import Fraction as F
from pathlib import Path
from Ask43 import ask
from Vector43 import fullnet,read
import json,gzip
def get(k):return json.loads(Path(k+'43.json').read_bytes())
def run():
    S=get('Plans');V=json.loads(gzip.decompress(Path('Continuous43.json.gz').read_bytes()))
    traces=[];nets=[]
    def walk(d,mode,bits):
        if 'stop'in d:
            src=None
            if mode=='vector':
                a,w,t,_,_=V['library'][d['valid']]
                a=list(map(lambda v:F(v,V['unit']),a));w=F(w,4096)
                src=[a,w]
            else:x=list(map(F,d['source']));src=x
            path=[];length=0;cnt={}
            for v in bits:
                key=ask(mode,bits[:length])['field']
                n=cnt.get(key,0)+1;cnt[key]=n
                if mode=='vector':value=a[int(key[-1])];origin,step=-2,16
                elif key=='w':value=x[0];origin,step=F(1,2),F(1,4)
                else:
                    assert mode=='gap'and key=='residual0'
                    value=x[1];origin,step=4,4
                bit=((value-origin)*2**n//step)%2;assert bit==int(v)
                path.append([key,bit]);length+=1
            label=ask(mode,bits)['state']
            if mode=='vector':
                assert label==d['stop']
                if length==V['adaptive'] and not any(t['decision']==label for t in nets):
                    nets.append(dict(decision=label,history=bits,truth=src,H=fullnet(read(),a,w)))
            traces.append(dict(menu=mode,history=bits,path=path,decision=label,source=src));return
        for bit,t in (d['next'].items()if mode=='vector'else enumerate(d['children'])):walk(t,mode,bits+str(bit))
    walk(S['gap']['tree'],'gap','');walk(S['chain']['tree'],'chain','');walk(V['policy'],'vector','')
    print('leaf replays',len(traces),[(q['history'],q['decision'])for q in nets])
    def replayCommon():
        for g in traces:
            if g['menu']!='vector' or len(g['history'])!=V['adaptive']:continue
            fields=['']*4
            for name,bit in g['path'][:-1]:fields[int(name[-1])]+=str(bit)
            key=','.join(fields);U=V['worstLower'].get(key)
            if not U:continue
            out=[]
            for j in U['pair']:
                a,w,h,side,x=V['library'][j]
                a=[F(v,V['unit'])for v in a];w=F(w,4096);used=[0]*4;bits=''
                while True:
                    what=ask('vector',bits)
                    if what['state']!='ask':break
                    i=int(what['field'][-1]);used[i]+=1
                    bits+=str(((a[i]+2)*2**used[i]//16)%2)
                assert what['state']==('accept'if side<0 else 'reject')
                assert bits[:-1]==g['history'][:-1]
                out.append(dict(library=j,answer=bits,coefficients=a,w=w,net=fullnet(read(),a,w)))
            print('same weight final split',fields,U['pair'])
            return out
        raise AssertionError
    Path('Traces43.json').write_text(json.dumps(dict(traces=traces,examples=nets,matched=replayCommon()),default=str,indent=1),encoding='utf8')
if __name__=='__main__':run()
