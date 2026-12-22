"""Run the portable reproduction on a fresh copy of the package files.
Requires Python >=3.11. Uses no network and no external software."""
from pathlib import Path
import hashlib,sys,subprocess,time,shutil,tempfile
P=Path(__file__).resolve().parent
def digest(p):
 b=p.read_bytes()
 if p.suffix in ('.csv','.json','.txt','.lean'):b=b.replace(b'\r\n',b'\n')
 return hashlib.sha256(b).hexdigest()
def run():
 assert __debug__ and sys.version_info>=(3,11)
 items=[x for x in P.iterdir()if x.name.endswith(('22.py','-22.csv','-22.json','-22.txt'))]
 expected={x.name:digest(x) for x in items if x.suffix in ('.json','.csv')}
 support='Check21.py Replay21.py Audit20.py Opposite20.py Exact20.py Public-20.json.gz Extra-21.json.gz Ledger-21.json.gz Witness-20.json.gz Receipts-20.json.gz'.split()
 assert len(expected)==16
 with tempfile.TemporaryDirectory(prefix='math22-')as td:
  t=Path(td)
  for p in [*items,*(P/x for x in support)]:
   if p.name not in expected:shutil.copyfile(p,t/p.name)
  for a in ('Precision','PairCost','Kernel','Outside','Cost','Finite','Line','Decide','Audit','AuditCost'):
   t0=time.monotonic()
   subprocess.run([sys.executable,'-E','-X','utf8','-B',a+'22.py'],cwd=t,check=True)
   print(a,'seconds',round(time.monotonic()-t0,2),flush=True)
  for name,h in expected.items():
   assert digest(t/name)==h,('mismatch',name)
  print('PASS reproducible tables and certificates',len(expected))
if __name__=='__main__':run()
