from Blend61 import *
if __name__=='__main__':
    q=3;D=matrix(q)
    S0=json.loads((root/'cuts3.json').read_bytes())['proposals'][0]
    for S in [sorted(set(S0)-{14,21}),sorted(set(S0)-{14}),[k for k in range(36) if k!=14]]:
        g=make(q,S,cap=11,strategy=0,signed=True)
        if g:
            (root/'relax.json').write_text(json.dumps(g,default=str,separators=(',',':')),encoding='ascii')
            break
