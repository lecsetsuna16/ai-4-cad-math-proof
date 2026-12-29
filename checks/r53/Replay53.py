"""Build all public fixtures in a fresh directory, then validate separately."""
from pathlib import Path
import hashlib,tempfile,sys,subprocess,time,json,numpy
here=Path(__file__).resolve().parent
def call(name,*args,cwd=here):
    subprocess.run([sys.executable,'-B','-E','-X','utf8',name,*args],cwd=cwd,check=True)
def main():
    if not __debug__:raise RuntimeError
    print('Python',sys.version.split()[0],'NumPy',numpy.__version__,flush=True)
    t=time.perf_counter()
    call('input/Normal53.py');call('input/duplicates53.py')
    with tempfile.TemporaryDirectory(dir=here,prefix='check53-') as f:
        r=Path(f);p=r/'out';ref=here/'evidence'
        call('Issue53.py',p)
        assert sorted(v.name for v in p.iterdir())==sorted(v.name for v in ref.iterdir())
        for z in sorted(p.iterdir()):
            h=z.read_bytes()
            assert h==(ref/z.name).read_bytes()
            print(z.name,len(h),hashlib.sha256(h).hexdigest(),flush=True)
        call('Check53.py',p)
        # Isolate the half-table client by materializing only its declared dependencies.
        root=r/'isolated';e=root/'input/R52/evidence';e.mkdir(parents=True)
        for k in ['Blind53','Domain53','Topology53','Range53','Grid53','Atlas53','Ray53','input/R52/Read52']:
            (root/(k+'.py')).write_bytes((here/(k+'.py')).read_bytes())
        for k in ['Skeleton52.json','Header52.json','Decoder52.json','Wire52-09.bin']:
            (e/k).write_bytes((here/'input/R52/evidence'/k).read_bytes())
        assert not (e/'Network52.json').exists()
        call('Blind53.py','half','unused','issued.json',cwd=root)
        h=json.loads((root/'issued.json').read_bytes())
        assert h['status']=='embedded' and h['orientation']=='outward' and h['tree']==json.loads((p/'half1653.json').read_bytes())['tree']
        print('stripped-input replay: no original cap net, no generator, no analytic inverse PASS')
    print('R53 extracted reproducibility PASS',round(time.perf_counter()-t,3))
if __name__=='__main__':main()
