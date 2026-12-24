"""Portable replay from published/synthetic inputs only. No external CAD installation or IO."""
from pathlib import Path
import os,sys,subprocess,time,hashlib,json,gzip,shutil,tempfile
if not __debug__ or sys.version_info<(3,11):raise RuntimeError('use Python 3.11+ with assertions')
ROOT=Path(__file__).resolve().parent
def equivalent(a,b,k):
    if k.endswith('.gz'):
        a,b=gzip.decompress(a),gzip.decompress(b);k=k[:-3]
    if k.endswith('.json'):return json.loads(a)==json.loads(b)
    return a.replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')
def main():
    start=time.perf_counter();full='--check'not in sys.argv and '--small'not in sys.argv
    short='--small'in sys.argv
    basic=['Limits43','Models43','Gate43','Plan43','Vector43','Table43','Export43','CheckGate43','CheckVector43','Endpoints43']
    if short:jobs=basic
    elif full:jobs=['Check-R42-Bounds','Check-R43-Cell','Cover43']+basic+[
        'Continuous43','CheckContinuous43','Batch43','CheckBatch43','Trade43','CheckTrade43','Probe43','Replay43','CheckProbe43','CheckPath43','Cost43']
    else:jobs=['Cover43','CheckGate43','CheckVector43','Endpoints43','CheckContinuous43',
               'CheckBatch43','CheckTrade43','Replay43','CheckProbe43','CheckPath43','Cost43']
    tmp=ROOT.parent/'SHA256SUMS.txt'
    if tmp.exists():
        for line in tmp.read_text('utf8').splitlines():
            h,name=line.split('  ')
            assert h==hashlib.sha256((tmp.parent/name).read_bytes()).hexdigest(),name
    with tempfile.TemporaryDirectory()as d:
        dest=Path(d);copied=set()
        for f in ROOT.iterdir():
            if f.is_file()and (f.suffix=='.py' or f.name in ['Peak42.json','VectorInput43.json','Contract43.json']or
                 (not short and not full and f.suffix in ('.gz','.json','.csv'))):
                shutil.copyfile(f,dest/f.name);copied.add(f.name)
        print('Python',sys.version.split()[0],'mode','small' if short else ('full'if full else 'check'))
        for j in jobs:
            t=time.perf_counter()
            x=subprocess.run([sys.executable,'-E','-B','-S','-X','utf8',j+'.py'],cwd=d,check=True,stdout=subprocess.PIPE)
            print(j,round(time.perf_counter()-t,3),'s',x.stdout.decode().replace('\r','').strip(),flush=True)
        names=[]
        for y in sorted(dest.iterdir()):
            if y.suffix in ('.json','.csv','.gz')and y.name not in copied:
                assert equivalent(y.read_bytes(),(ROOT/y.name).read_bytes(),y.name)
                names.append(y.name)
        if full:
            assert not {f.name for f in ROOT.iterdir()if f.suffix in ('.json','.csv','.gz')}-set(names)-copied
        print('PASS',len(jobs),'programs,',len(names),'regenerated data files matched,',round(time.perf_counter()-start,2),'s',flush=True)
if __name__=='__main__':main()
