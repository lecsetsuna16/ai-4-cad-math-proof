"""Recompute all public examples. Output directory must be absent or empty."""
from pathlib import Path
import sys,json
import Align48,Circuit48
import Make48,Plate48,Discover48,Basis48
from fractions import Fraction as Q
from collections import Counter

def write(dest,name,obj):
    (dest/name).write_bytes((json.dumps(obj,default=str,separators=(',',':'))+'\n').encode())

def build(dest):
    dest.mkdir(exist_ok=True)
    if list(dest.iterdir()): raise RuntimeError('use an empty output folder')
    write(dest,'Circuit48.json',Circuit48.example())
    aff=Align48.inputs()
    write(dest,'Affine48.json',[dict(input=a,certificate=Align48.generate(a)) for a in aff])
    data=Make48.data()
    write(dest,'Controls48.json',data)
    # Cold-start takes only the published expanded fields as input.
    jobs=json.loads((dest/'Controls48.json').read_text())
    out=[Discover48.test(j) for j in jobs]
    for g in out:
        for k in ('natural','fixed','adaptive'):
            c=g[k]
            # normalized codec description, header d plus signed int8 columns.
            # exact inverse, base, scale reconstructed; no source writes in header.
            assert all(x.denominator==1 and -128<=x<=127 for v in c['cols'] for x in v)
            c['wire']=bytes([g['d']]+[int(x)%256 for v in c['cols'] for x in v]).hex()
    write(dest,'Solutions48.json',out)
    write(dest,'Costs48.json',Plate48.run())
    write(dest,'Stress48.json',Basis48.stress())
    for i,g in enumerate(out):
        print('case',i,g['metrics'])
        for k in ('natural','adaptive'):
            z=[p['n'] for p in g['paths'] if p['slot']==k]
            print(k, 'factor counts',g[k]['counts'],'bill',g[k]['fixed'],g[k]['adaptive'],
                  'traces',len(z),'bits',sum(z),'range',min(z),max(z),
                  'one-by-one request+reply packed per trace, bytes',sum((3*t+7)//8 for t in z))
    # Negative controls. Same true cube throughout.
    A=out[0]['adaptive'];B=out[1]['adaptive']
    fake=next((u,Basis48.decode(A,u)) for u in Discover48.product((Q(0),Q(1)),repeat=4)
              if any(not 0<=s<=1 for s in Basis48.decode(A,u)))
    p=(Q(1,2),)*4
    q=tuple(a+b/8 for a,b in zip(p,B['cols'][0]))
    def heights(job,x):return [Discover48.val(Discover48.unpack(r),x) for r in job['dz_um']]
    assert heights(jobs[1],p)!=heights(jobs[1],q)
    assert max(heights(jobs[1],p))!=max(heights(jobs[1],q))
    assert (max(heights(jobs[1],p))>5)==(max(heights(jobs[1],q))>5)
    e=Q(1,4096)
    loss=[(Q(1,2)-e/2,y) for y in [Q(0),Q(1)]]
    inc=Q(5,3)/4+Q(1,12)
    assert inc==Q(1,2)
    write(dest,'Break48.json',dict(fake=fake,same_task=[p,q],
          two_max=[max(heights(jobs[1],v)) for v in [p,q]],tiny=loss,
          exact_threshold=[Q(2,3),1,0],first_bit_increasing=int(2*inc),
          old_permission=[(Q(5,6),Q(5,6)+u*Q(3,1024),0) for u in (-1,1)]))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions enabled')
    build(Path(sys.argv[1]))
