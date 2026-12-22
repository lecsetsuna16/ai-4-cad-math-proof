"""Clean rebuild and independent reproducibility checks, no external dependencies."""
import sys,time,shutil,tempfile,subprocess,json,gzip,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
SUPPORT='Receiver23.py Cases22.py Audit22.py Finite22.py Kernel22.py Kernel-22.json Check21.py Replay21.py Audit20.py Opposite20.py Exact20.py Public-20.json.gz Extra-21.json.gz Ledger-21.json.gz Witness-20.json.gz Receipts-20.json.gz Hints-23.json'.split()
PRODUCTS='Bounds-23.csv Centre-23.csv Cubes-23.json Decision-23.json History-23.json.gz Plan-23.json Triad-23.json Upper-23.csv Walk-23.json'.split()
def digest(f):
 b=f.read_bytes()
 if f.suffix=='.gz':b=gzip.decompress(b)
 else:b=b.replace(b'\r\n',b'\n')
 return hashlib.sha256(b).hexdigest()
def call(t,script):
 start=time.monotonic()
 q=subprocess.run([sys.executable,'-E','-X','utf8','-B',script+'23.py'],check=True,cwd=t,capture_output=True,encoding='utf8')
 print(script,round(time.monotonic()-start,2),'seconds',q.stdout.strip().splitlines()[-1][:120],flush=True)
def run():
 assert __debug__ and sys.version_info>=(3,11)
 with tempfile.TemporaryDirectory(prefix='math23-')as tmp:
  t=Path(tmp)
  for script in SUPPORT:shutil.copyfile(P/script,t/script)
  steps=['Triad','Build','Audit','Upper','NormAudit','Results','Walk']
  for s in steps:
   f=s+'23.py';shutil.copyfile(P/f,t/f)
   call(t,s)
  d=t/'receiver';d.mkdir()
  for f in ['History-23.json.gz','Plan-23.json','Check21.py','Public-20.json.gz']:shutil.copyfile(t/f,d/f)
  shutil.copyfile(P/'Receiver23.py',d/'Receiver23.py')
  call(d,'Receiver')
  J=json.loads((d/'Decision-23.json').read_text(encoding='utf8'))
  assert [x['status']for x in J]==['pass','fail','pass','fail']+['pass']*5
  for f in PRODUCTS:
   assert digest(P/f)==digest((d if f=='Decision-23.json'else t)/f),f
 print('PASS all',len(PRODUCTS),'regenerated files,',len(J),'receiver decisions')
if __name__=='__main__':
 try:run()
 except subprocess.CalledProcessError as e:print(e.stdout,e.stderr);raise
