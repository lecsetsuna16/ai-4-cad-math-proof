"""Reproducibility: Python 3.11+ standard library only. Stages run in a scratch directory."""
import json,gzip,sys,hashlib,shutil,subprocess,time,tempfile
from pathlib import Path
if not __debug__ or sys.version_info < (3,11):raise RuntimeError('Python 3.11+, enable assertions')
def same(a,b):
    if a.name.endswith(".gz"):return json.loads(gzip.decompress(a.read_bytes()))==json.loads(gzip.decompress(b.read_bytes()))
    if a.name.endswith(".json"):return json.loads(a.read_bytes())==json.loads(b.read_bytes())
    return a.read_text('utf8')==b.read_text('utf8')
def run():
    r=Path(__file__).resolve().parent
    start=time.perf_counter()
    verify=r.parent/'SHA256SUMS.txt'
    if verify.exists():
        for line in verify.read_text('utf8').splitlines():
            h,name=line.split('  ')
            assert hashlib.sha256((verify.parent/name).read_bytes()).hexdigest()==h,name
    checks=['CheckAtlas44','CheckFree44','CheckGrid44','CheckScale44','CheckShell44','Report44']
    reviews=['Check-R43-Margin','Check-R44-Projection','CheckContinuous43','Check-R44-Cover .','CheckStrip44','AuditPairs44']
    gen=['Strip44','Atlas44','Fine44','Explore44','Free44','Grid44','Receiver44','Shell44','Scale44','Pairs44','Envelope44','MinW44','Tight44','Find44','Shared44']
    mode=sys.argv[1]if len(sys.argv)>1 else '--check'
    if mode=='--full':jobs=gen+checks+reviews
    elif mode=='--check':jobs=checks+reviews
    elif mode=='--mini':jobs=['CheckFree44','CheckGrid44','CheckShell44','Report44']
    else:raise ValueError('mode --mini/--check/--full')
    inputs=['Problem44.json','R44-Cover-46.json','Continuous43.json.gz','Policy43.json']
    with tempfile.TemporaryDirectory()as td:
        p=Path(td);orig=[]
        for f in r.iterdir():
            if not f.is_file()or f.suffix not in ['.py','.json','.gz','.csv']:continue
            if mode=='--full'and f.suffix!='.py'and f.name not in inputs:continue
            shutil.copyfile(f,p/f.name);orig.append(f.name)
        print('Python',sys.version.split()[0],'mode',mode,flush=True)
        for j in jobs:
            stem,*args=j.split()
            x=time.perf_counter()
            a=subprocess.run([sys.executable,'-E','-B','-S','-X','utf8',stem+'.py',*args],cwd=p,stdout=subprocess.PIPE,check=True)
            print(stem,'%.3fs'%(time.perf_counter()-x),a.stdout.decode('utf8').replace('\r','').rstrip(),flush=True)
        matched=[]
        for f in sorted(p.iterdir()):
            if f.is_file()and f.suffix in ('.gz','.csv','.json')and (f.name not in orig or f.suffix=='.csv'):
                assert same(f,r/f.name),f.name
                matched.append(f.name)
        if mode=='--full':
            assert not {f.name for f in r.iterdir()if f.suffix in ('.json','.gz','.csv')}-set(matched)-set(inputs)
        print('PASS',len(jobs),'steps;',len(matched),'regenerated results match.',round(time.perf_counter()-start,3),'s')
if __name__=='__main__':run()
