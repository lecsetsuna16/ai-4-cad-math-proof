"""Payload/field/turn accounting and real response replays. The known 4-field order is fixed."""
from Read43 import advance,load
from pathlib import Path
import csv,json
from fractions import Fraction as F
def demo(mode,A):
    w='';counter=[0]*4;calls=[]
    while True:
        z=advance(mode,w)
        if z['state'] in ('accept','reject'):return dict(mode=mode,history=w,actions=calls,depths=counter,label=z['state'])
        assert len(calls)<18 and z['state'] in ('ask','batch')
        J=z.get('additional')
        if not J:
            J=[0]*4;J[int(z['field'][-1])]=1
        bits=''
        for i,d in enumerate(J):
            if not d:continue
            counter[i]+=d
            v=(A[i]+2)*2**counter[i]//16
            bits+=bin(2**d+(v%2**d))[3:]
        w+=bits;calls.append([J,bits])
def run():
    X=json.loads(Path('Traces43.json').read_bytes())['matched'];tests=[]
    for y in X:
        a=list(map(F,y['coefficients']))
        for m in ['vector','fixed','three','threeFixed','batch']:
            t=demo(m,a);assert t['label']==advance('vector',y['answer'])['state']
            tests.append(t)
    Path('ReplayGroups43.json').write_text(json.dumps(tests,indent=1),encoding='utf8')
    # Explicit format in the report: selector header outside the count, per-frame padding absent.
    v=load('Continuous');b=load('Batch');p=load('Trade')
    assert v['adaptive']==11 and sum(v['staticDepths'])==12 and sum(p['static'])==16
    assert b['policy']['buy']==[3,3,0,0] and len(b['excluded'])==1365
    conditions=[
      ['cell','promise','one bit',1,0,1,1,1,'all'],
      ['chain','hard','resolve U conflict',0,0,3,3,12,'all; terminal may only exclude U'],
      ['chain','hard','weight only batch',0,0,3,1,0,'known list'],
      ['vector discrete','hard','adaptive',4,0,8,8,16,'all'],
      ['vector discrete','hard','fixed',4,0,8,1,8,'all'],
      ['vector discrete','promise','adaptive',2,0,2,2,4,'all'],
      ['vector continuous','promise','adaptive',4,0,11,11,22,'all; 4 sites allowed'],
      ['vector continuous','promise','three rounds',4,0,11,3,36,'all; 3 bits per count per field per frame'],
      ['vector continuous','promise','fixed',4,0,12,1,8,'all; 2 bits per depth in 1..4'],
      ['vector continuous','promise','adaptive cap 3',3,0,14,14,28,'all'],
      ['vector continuous','promise','fixed cap 3',3,0,16,1,12,'all; 3 bits per depth in 0..7'],
      ['vector continuous','promise','center instrument',0,1,6,1,4,'additional capability; b=1'],
      ['vector both','hard','max corner transcript',3,0,4,4,8,'single source only'],
      ['vector both','promise','max corner transcript',2,0,2,2,4,'single source only']]
    with open('Costs43.csv','w',encoding='utf8',newline='')as f:
        out=csv.writer(f);out.writerow(['family','contract','policy','distinct_mode_sites','meter_sites','answer_bits','rounds_at_most','explicit_request_bits','scope','packed_bytes','shared_bits'])
        for row in conditions:
            out.writerow(row+[(row[5]+row[7]+7)//8,row[5]])
    print(len(conditions),'format cases',len(tests),'replays')
    for z in tests:print(z['mode'],z['history'],z['depths'],z['label'])
if __name__=='__main__':run()
