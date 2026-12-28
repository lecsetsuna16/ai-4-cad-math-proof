"""No runtime dependencies other than Python 3.11+. Scratch replay and SHA-256 checks."""
from pathlib import Path
import sys,time,tempfile,shutil,subprocess,hashlib,gzip,json
if not __debug__ or sys.version_info<(3,11):raise RuntimeError('assertions and Python 3.11+ required')
def same(p,q):
    if p.suffix=='.gz':return json.loads(gzip.decompress(p.read_bytes()))==json.loads(gzip.decompress(q.read_bytes()))
    if p.suffix=='.json':return json.loads(p.read_bytes())==json.loads(q.read_bytes())
    if p.suffix=='.csv':
        # Compression ratio may depend on zlib. Compare geometry costs separately.
        return [t.rsplit(',',1)[0]for t in p.read_text().splitlines()]==[t.rsplit(',',1)[0]for t in q.read_text().splitlines()]
    return p.read_bytes()==q.read_bytes()
def run():
    a=Path(__file__).resolve().parent;f=a.parent/'SHA256SUMS.txt'
    if f.exists():
        for line in f.read_text('utf8').splitlines():
            h,n=line.split('  ')
            assert hashlib.sha256((a.parent/n).read_bytes()).hexdigest()==h,n
    t=time.perf_counter()
    mode=sys.argv[1]if len(sys.argv)>1 else '--check'
    core=['Verify45','CheckNets45','Step45','Account45','CheckExtra45']
    audit=['Check-UV45','Check-R44-Seven','Check-R45-XYZ','Axis45',
           'CheckFree44','CheckGrid44','CheckTables45']
    jobs={'--mini':core,'--check':audit+core,'--full':['Tables45','Select45','Cases45','Attack45']+audit+core}[mode]
    print('Python',sys.version.split()[0],mode,flush=True)
    with tempfile.TemporaryDirectory()as d:
        root=Path(d)
        for p in a.iterdir():
            if not p.is_file() or p.suffix not in ('.py','.json','.gz','.csv'):continue
            if mode=='--full'and p.suffix!='.py' and not(p.name.endswith('44.json')or p.name in ('Spec45.json')):continue
            shutil.copyfile(p,root/p.name)
        for j in jobs:
            ti=time.perf_counter()
            m=subprocess.run([sys.executable,'-E','-B','-S','-X','utf8',j+'.py'],stdout=subprocess.PIPE,cwd=d,check=True)
            print(j,'%.3f s'%(time.perf_counter()-ti),m.stdout.decode().replace('\r','').rstrip(),flush=True)
        total=0
        for p in a.iterdir():
            if p.suffix in ('.gz','.json','.csv')and not p.name.endswith('44.json')and p.name not in ('Spec45.json'):
                if mode!='--full' and p.name not in (['Costs45.csv']if mode=='--mini'else ['Costs45.csv','Axis45.json']):continue
                assert same(p,root/p.name),p.name
                total+=1
        print('PASS',len(jobs),'steps,',total,'regenerated data sets match, %.3f s'%(time.perf_counter()-t))
if __name__=='__main__':run()
