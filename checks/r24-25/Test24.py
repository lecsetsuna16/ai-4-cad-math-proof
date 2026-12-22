"""Portable verification without the floating location adviser. Python >=3.11."""
from pathlib import Path
import tempfile,sys,subprocess,shutil,time,hashlib
P=Path(__file__).resolve().parent
support='Audit20.py Exact20.py Opposite20.py Check21.py Replay21.py Audit22.py Cases22.py Audit23.py Public-20.json.gz Receipts-20.json.gz Witness-20.json.gz Ledger-21.json.gz Extra-21.json.gz Kernel-22.json Cubes-23.json Plan-23.json'.split()
inputs='Frames-24.json Pairs-24.json Trace174-24.json.gz Tracelocal-24.json.gz'.split()
outputs='Proof-24.json Depth-24.csv Phase-24.json Fixed-24.json Collision-24.json Costs-24.csv'.split()
def digest(q):return hashlib.sha256(q.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def run(short):
 assert __debug__ and sys.version_info>=(3,11)
 with tempfile.TemporaryDirectory(prefix='audit24-')as tmp:
  d=Path(tmp)
  for s in support+inputs:shutil.copyfile(P/s,d/s)
  for s in P.glob('*24.py'):shutil.copyfile(s,d/s.name)
  checks=['Bound','Lab','Phase','Fixed','Totals','Check']
  if not short:checks+=['TraceAudit']
  for z in checks:
   start=time.monotonic()
   r=subprocess.run([sys.executable,'-E','-X','utf8','-B',z+'24.py'],cwd=tmp,capture_output=True,encoding='utf8')
   if r.returncode:print(r.stdout,r.stderr);raise RuntimeError(z)
   print('PASS',z,round(time.monotonic()-start,2),'s',flush=True)
  for s in outputs:assert digest(P/s)==digest(d/s),s
  print('PASS six rebuilt outputs', 'without transcript audit' if short else 'and all archived transcripts')
if __name__=='__main__':run('--short'in sys.argv)
