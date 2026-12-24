"""Public, deterministic receiver. It never reads any source or response not given on stdin/CLI.
Run only after verifying the corresponding proof files. bit strings are ordered transcripts."""
from pathlib import Path
import json,sys
def ask(mode,word):
    if set(word)-{'0','1'}:return {'state':'invalid'}
    vector=mode=='vector'
    if vector:T=json.loads(Path('Policy43.json').read_bytes())
    else:
        if mode not in ('chain','gap'):return {'state':'invalid'}
        T=json.loads(Path('Plans43.json').read_bytes())[mode]['tree']
    for c in word:
        if 'stop'in T:return {'state':'excess'}
        T=(T['next']if vector else T['children'])[c if vector else int(c)]
    if 'stop'in T:
        s=T['stop']
        if mode=='gap':s={'noGood':'reject','noLocalBad':'accept'}[s]
        return {'state':s}
    if vector:return dict(state='ask',field='mode'+str(T['field']))
    i=T['ask']
    return dict(state='ask',field='w' if not i else 'residual'+str(i-1))
if __name__=='__main__':print(json.dumps(ask(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else '')))
