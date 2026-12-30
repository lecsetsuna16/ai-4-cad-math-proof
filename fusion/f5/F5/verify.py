"""Full command-line and mathematical replay. ROOT is the extracted F5 folder."""
from pathlib import Path
import hashlib,subprocess,sys,json,time,tempfile
from copy import deepcopy
from accept import validate,read,enc,R
if not __debug__:raise RuntimeError('Assertions required')
root=Path(__file__).resolve().parent
def run(tmp,*args,show=True):
    p=subprocess.run([sys.executable,'-B','-E','-X','utf8',*map(str,args)],cwd=tmp,capture_output=True)
    out=p.stdout.decode('utf8','replace').replace('\r','')
    if show:print(out,flush=True)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace')+out)
def negative():
    # The receiver is given an independent copy of the source.
    def test(k,why,mutation,source=False):
        s=read(root/'inputs'/(k+'.json'));r=read(root/'certs'/(k+'.json'))
        if source:
            # Rebind a different input in the response and refresh its hash. Now the geometric proof itself must fail.
            mutation(s);r['source']=deepcopy(s);r['input_sha256']=hashlib.sha256(enc(s)).hexdigest()
        else:mutation(r)
        try:validate(s,r)
        except (AssertionError,KeyError,IndexError):
            print('rejected:',why);return
        raise AssertionError(why)
    test('complex','missing hole',lambda s:s['loops'].pop(1),True)
    test('complex','one edge reversed',lambda s:s['loops'][0][0]['points'].reverse(),True)
    def move(s):
        v=s['loops'][0]
        for j,h in [(0,0),(7,1)]:v[j]['points'][h][0]='1/15'
    test('complex','move shared trim vertex',move,True)
    test('ring','reverse radial chart',lambda s:s['B']['atlas'][0]['patches'][0]['H'].reverse())
    test('center','changed original positive weight',lambda s:s['controls'][1][1].__setitem__(3,'1000001/1000000'),True)
    test('var2','omitted nonempty span',lambda s:s['base']['blocks'].pop(3))
    test('negative','false denominator bound',lambda s:s['base']['blocks'][0]['proof'][0].__setitem__(1,'1'))
    test('tangent','change order of tangency',lambda s:next(h for t in s['trim']['parts']['trace']for e in t['events']for h in e['hit'] if h[2]==2).__setitem__(2,1))
    test('ring1','false zero chord error',lambda s:s['C'].__setitem__('position_um',0))
    test('offset','overwrite exact radical',lambda s:s['B']['radicands'].__setitem__(0,'1/2'))
    test('diamond','change homogeneous control',lambda s:s['registration']['requested']['pieces'][0]['H'][0].__setitem__(2,'1'))
    # Hash must also fail against a trusted different input, even if a complete new certificate is supplied.
    try:validate(read(root/'inputs/ring.json'),read(root/'certs/center.json'))
    except AssertionError:print('rejected: substitution of a complete source and record')
    else:raise AssertionError('substitution')
def regression(r):
    for name in ('center','ring','eccentric'):
        a=r[name]['B']['atlas']
        assert [w['seams']for w in a]==[[[False,False]]*4,[[True,True]]*4]
    for k in ('diamond','diamondW','shear'):
        b=r[k]['registration']['requested']
        assert 'pieces' in b and b['status']in ('rational_graph_lift','F4_homogeneous_template')
    assert r['tangent']['B']['status']=='impossible'and r['offset']['B']['status']=='exact_algebraic'
    assert r['off_general']['B']['status']=='unknown'
    for k in ['near','small','complex','tinyedge','nested']:assert r[k]['trim']['status']=='certified'
    assert [x['depth'] for x in r['nested']['trim']['topology']['nesting']]==[0,1,2,0]
    assert r['coarse']['C']['status']=='unknown' and r['coarse']['B']['status']=='exact'
    assert r['coincident']['registration']['active']==[] and r['coincident']['trim']['parts']['lines'][0]['overlap']
    assert r['cross']['registration']['min_order']==r['root']['registration']['min_order']==3
    assert r['cancellation']['registration']['cancelled']==[0]and r['broken']['registration']['min_order']==0
    assert r['redundant']['registration']['cancelled']==[]
    assert r['pole']['base']['status']['denominator']=='not_strictly_positive'
    assert r['negative']['base']['status']['denominator']=='positive'
    assert r['degenerate']['base']['status']['embedding']=='unknown'
    assert r['grazing']['trim']['parts']['open_cells']==['mixed']
    assert any(d==2 and R(t)==0 and k==0 for e in r['grazing']['trim']['parts']['trace'][0]['events']for k,t,d in e['hit'])
    assert r['periodic']['trim']['status']=='unknown'
    for k in ['opened','overlap','bowtie','touch','reversed']:assert r[k]['trim']['status'].startswith('invalid')
    assert r['ring']['C']['proof']['segments']==84 and r['ring1']['C']['proof']['segments']==176
    # Same geometry across degree elevation, uniform gauge rescaling, unit conversion and redundant corner knots.
    for k in ['redundant','elevated','micro','cancellation']:
        for t in r[k]['base']['blocks']:
            a,b,c,d=map(R,t['box']);V=t['H']
            assert all(R(z)*R(w)==R(x)*R(y) for x,y,z,w in V)
    print('PASS fixture-specific regression guards')
def runall():
    start=time.perf_counter();print(sys.version)
    manifest=root.parent/'SHA256SUMS.txt'
    if manifest.is_file():
        for row in manifest.read_text('ascii').splitlines():
            h,p=row.split('  ')
            assert hashlib.sha256((root.parent/p).read_bytes()).hexdigest()==h,p
        print('PASS manifest',len(manifest.read_text('ascii').splitlines()))
    S=sorted((root/'inputs').glob('*.json'))
    data={};total=[0]*3
    for src in S:
        a=read(src);r=data[src.stem]=read(root/'certs'/src.name)
        n=validate(a,r);total=[u+v for u,v in zip(n,total)]
        print('independent',src.stem,n,flush=True)
    print('PASS independent checks',len(S),total,'seconds',round(time.perf_counter()-start,3))
    negative();regression(data)
    # Actual CLI entrypoints including the two commands a user would type.
    run(root.parent,'F5/legacy.py')
    with tempfile.TemporaryDirectory()as folder:
        out=Path(folder)
        run(root.parent,'F5/convert.py','F5/inputs/complex.json',out/'demo.json')
        run(root.parent,'F5/accept.py','F5/inputs/complex.json',out/'demo.json')
        assert (out/'demo.json').read_bytes()==(root/'certs/complex.json').read_bytes()
        for key in ('shear','diamond','diamondW'):
            # Both CLI entrypoints must agree on the documented optional band count.
            doc=read(root/'inputs'/(key+'.json'))
            doc.pop('bands',None)
            inp=out/(key+'-default-input.json')
            ans=out/(key+'-default-output.json')
            inp.write_bytes(enc(doc))
            run(root.parent,'F5/convert.py',inp,ans,show=False)
            run(root.parent,'F5/accept.py',inp,ans,show=False)
            req=read(ans)['registration']['requested']
            assert req['status'] in ('rational_graph_lift','F4_homogeneous_template') and req['pieces']
        print('PASS implicit four-band CLI round trips: shear, diamond, diamondW')
        run(root.parent,'F5/cases.py',out/'inputs')
        run(root.parent,'F5/batch.py',out/'inputs',out/'certs')
        run(root.parent,'F5/table.py',out,out/'ledger.csv')
        run(root.parent,'F5/figure.py',out,out/'holes.svg')
        for n in ['ledger.csv','holes.svg']:assert (out/n).read_bytes()==(root/n).read_bytes()
        for n in ['inputs','certs']:
            assert {p.name for p in (out/n).iterdir()}=={f.name for f in S}
            for f in S:assert (out/n/f.name).read_bytes()==(root/n/f.name).read_bytes(),f.name
    print('F5 PASS',len(S),'CLI conversions + demo + receiver + legacy, identical inputs/outputs, ledger and SVG. seconds',round(time.perf_counter()-start,3))
if __name__=='__main__':runall()
