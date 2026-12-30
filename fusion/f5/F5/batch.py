"""Run command-line conversions on a directory of public synthetic inputs."""
from pathlib import Path
import sys,time,subprocess,json
def run(s,n):
    p=subprocess.run([sys.executable,'-B','-E','-X','utf8',str(Path(__file__).resolve().with_name('convert.py')),str(s),str(n)],capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace'))
def batch(src,dst):
    dst.mkdir(exist_ok=True)
    for s in sorted(src.glob('*.json')):
        n=dst/s.name;t=time.perf_counter()
        run(s,n);a=json.loads(n.read_bytes())
        print(s.stem,len(a['base']['blocks']),a['A'],a['B']['status'],a['C']['status'],n.stat().st_size,'B',round(time.perf_counter()-t,3),'s',flush=True)
if __name__=='__main__':batch(*map(Path,sys.argv[1:3]))
