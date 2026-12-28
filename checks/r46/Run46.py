"""Replay in a temporary directory. No optional dependencies for the proof."""
from pathlib import Path
import tempfile,subprocess,sys,time,hashlib,gzip,json,shutil
def compare(p):
    t=p.read_bytes()
    if p.suffix=='.gz':return json.loads(gzip.decompress(t))
    if p.suffix=='.json':return json.loads(t)
    return t.replace(b'\r\n',b'\n')
def run():
    assert sys.version_info>=(3,11)
    root=Path(__file__).resolve().parent
    manifest=root.parent/'SHA256SUMS.txt'
    if manifest.is_file():
        for l in manifest.read_text('utf-8').splitlines():
            h,path=l.split('  ',1)
            assert hashlib.sha256((root.parent/path).read_bytes()).hexdigest()==h,path
    mode=sys.argv[1]if len(sys.argv)>1 else '--check'
    quick=['Check-R45-Bins','CheckCodec46','CheckBits46','Receiver46','EdgeCheck46','Check46','CheckFree44','Audit46']
    check=['Recheck46','Axis45','Codec46',*quick,'NoSeven46','Circumscribe46']
    generator=['Limit46','Tail46','Reselect46','Bits46','Circumscribe46 Discover30.json']
    jobs={'--mini':quick,'--check':check,'--full':generator+check}[mode]
    names=['Limits46.json','NoSeven46.json','Bits46.json.gz','Protocol46.json','Outer46.json',
           'C46.json.gz','D46.json.gz']+[k+'-Tail'+a+'.json.gz' for k in 'AB' for a in ['0','2']]
    names+=['Axis45.json','Ablation46.csv','Codes46.json','Addresses46.csv','History46.csv']
    if mode=='--check':names=names[-5:]
    if mode=='--mini':names=names[-2:]
    start=time.perf_counter()
    print(mode,sys.version.split()[0],flush=True)
    with tempfile.TemporaryDirectory()as f:
        w=Path(f)
        for p in root.iterdir():
            if p.suffix in ('.py','.json','.gz','.csv')and p.name not in names:shutil.copyfile(p,w/p.name)
        for job in jobs:
            s=time.perf_counter();cmd,*args=job.split()
            entry=[sys.executable,'-E','-S','-B','-X','utf8',cmd+'.py',*args]
            r=subprocess.run(entry,cwd=w,stdout=subprocess.PIPE,check=True)
            print(job,round(time.perf_counter()-s,3),r.stdout.decode('utf-8').replace('\r','').rstrip(),flush=True)
        for name in names:assert compare(root/name)==compare(w/name),name
    print('PASS',len(jobs),'steps,',len(names),'objects match, seconds',round(time.perf_counter()-start,3))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    run()
