"""Paid-history regression, independent wire decoding and seven-row crosswalk."""
from Ask37 import receiver,F,json
from pathlib import Path
import re,gzip
def main():
    d='Shell37.json'
    def ask(*x,**k):return receiver(d,x,**k)
    z={'start':ask(left=2),'front':ask('J1=1',left=1),'alternate':ask('J1=0',left=1),
       'peek':ask('J1=1','M4=5,X1=0',left=1),'done':ask('J1=1','M4=5,X1=0,R=1',left=0),
       'joint':ask('M1=5,M4=-1'),'contradiction':ask('X1=0','X2=2'),
       'band_budget':ask(budget=5),'at':ask(drift=F('0.41')),'above':ask(drift=F('0.4100000001')),
       'wide':ask(drift=F(1),left=2),'already_trimmed':ask('C3=0,C4=0'),
       'upgrade':ask('X1=1','X2=2'),'bad_center':ask('C4=1')}
    assert z['start']['next']==['J1'] and z['front']['next']==['M4','X1','R']
    assert z['alternate']['next']==['M2','M3','R'] and z['peek']['next']==['R']
    assert z['done']['status']=='pass' and z['done']['actions_paid']==5
    assert z['joint']['status']=='reject' and z['band_budget']['status']=='budget_limit'
    assert z['contradiction']['status']==z['bad_center']['status']=='conflict'
    assert z['upgrade']['actions_paid']==2 and z['already_trimmed']['remaining_rows']==128
    assert [z[i]['worst_new'] for i in ['at','above','wide']]==['5','8','8']
    for name in ['J1=1','M4=5','X1=0','R=1']:
        r=ask(','.join(n for n in ['J1=1','M4=5','X1=0','R=1'] if name!=n))
        assert r['status']=='ask'
        z['delete_'+name]=r
    Path('Receiver37.json').write_text(json.dumps(z,indent=1),encoding='utf8')
    print('PASS',len(z),'receiver states and deletion checks')
def wires():
    data=json.loads(gzip.decompress(Path('AllPaths37.json.gz').read_bytes()))
    def bits(s):return bin(int('1'+s,16))[3:]
    # Explicit public wire alphabet; no access to the encoder.
    names='J1 J2 J3 J4 H1 H2 H3 H4 M1 M2 M3 M4'.split()
    alt='J1 M1 J2 M2 J3 M3 J4 M4 C3 X1 X2 C4 Y1 Y2 R F'.split()
    count=0
    for n,Z in data.items():
        for paths in Z.values():
            for p in paths:
                cache={}
                for t in p['steps']:
                    u=bits(t['request']);m=int(u[:5],2)
                    T=[(names if n=='orig'else alt)[int(u[i:i+4],2)]for i in range(5,5+4*m,4)]
                    assert T==t['buy'] and len(u)-5-4*m<8 and '1' not in u[5+4*m:]
                    v=bits(t['answer']);r=[]
                    for a in T:
                        h=a[0];k=4 if h=='M' else 2 if h=='R' else 6 if h=='F' else 1
                        if h in 'XY':k=int(a[1])-(h in cache)
                        x=int(v[:k],2);v=v[k:]
                        if h in 'XY':
                            x+=cache.get(h,0)<<k
                            cache[h]=x
                        if h in 'MR':x='U' if x==15 else x-1
                        r.append(x)
                    assert r==t['receipts'] and len(v)<8 and '1' not in v
                    count+=1
    print('PASS',count,'wire exchanges decoded')
def match():
    data=json.loads(Path('Cores37.json').read_bytes())['right']['physical_rows']
    text=Path('Seven37.lean').read_text(encoding='utf8')
    entries=re.findall(r'\| ([A-G]) => \(([\d,]+)\)',text)
    assert len(entries)==len(data)==7
    for i,((name,w),p) in enumerate(zip(entries,data)):
        assert name=='ABCDEFG'[i] and (p['label']=='pass')==(name in 'AC')
        r=p['out']
        assert r['F']==[7,15,22,23,26,35,54][i] and r['R']==r['C3']==r['C4']==0 and r['Y1']==1
        assert r['J1']+r['J2']==r['J3']+r['J4']==1 and r['X1']==r['X2']//2
        vals=[10 if r[k]=='U' else r[k] for k in 'J1 J3 M1 M2 M3 M4 X2 Y2'.split()]+[i]
        assert list(map(int,w.split(',')))==vals
    print('PASS seven rows against Lean input, including answer recoding and labels')
if __name__=='__main__':main();wires();match()
