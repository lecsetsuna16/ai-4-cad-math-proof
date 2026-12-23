"""Rebuild in a clean temporary directory. Run with Python 3.11+ and assertions enabled."""
import json,sys,tempfile,hashlib,subprocess,shutil,time,zipfile
from pathlib import Path
D=Path(__file__).resolve().parent
def main():
 assert sys.version_info>=(3,11)and __debug__
 quick='--quick'in sys.argv
 def hash(p):return hashlib.sha256((D/p).read_bytes()).hexdigest()
 for f,h in [('Freeze32.zip','e0a3206b6889a3409574579b345413de93917abe9aef21d46e0d64384efe220d'),('Cold32.zip','605bdbcd4e408118c14bcfe078caa1de386e531f24610950088e827247a9d26d')]:
  assert hash(f)==h
  with zipfile.ZipFile(D/f)as z:
   for g in z.namelist():assert z.read(g)==(D/g).read_bytes(),g
 log=(D/'Verification32.txt').read_text(encoding='utf8')
 for f in D.glob('*.lean'):
  assert hash(f).upper()in log and 'PASS '+f.name in log
 print('PASS freeze, cold-start hashes, Lean source hashes',sys.version.split()[0],flush=True)
 with tempfile.TemporaryDirectory(dir=Path.cwd())as folder:
  P=Path(folder)
  def copy(name):shutil.copyfile(D/name,P/name)
  def check(name):
   get=lambda f:json.loads((f/name).read_text(encoding='utf8'))
   assert get(P)==get(D),name
  def run(args):
   s=time.perf_counter()
   r=subprocess.run([sys.executable,'-E','-B','-X','utf8',*args.split()],cwd=P,text=True,encoding='utf8',capture_output=True)
   if r.returncode:raise RuntimeError(r.stdout[-450:]+r.stderr)
   print('PASS',args,round(time.perf_counter()-s,3),'s',flush=True)
   return r.stdout
  if not quick:
   for f in ['Cases32.json','Design32.py','Trial32.py','Map32.py']:copy(f)
   run('Trial32.py Cases32.json First32.json');check('First32.json')
  for p in D.glob('*.py'):copy(p.name)
  for f in ['Dev32.json','Mirror32.json','Legacy32.json']:copy(f)
  if not quick:
   for s in ['Generate32.py','Precision32.py','Design32.py Dev32.json Results32.json',
    'Trial32.py Dev32.json Contrast32.json','Cover32.py','Tree32.py','Depth32.py','Ladder32.py','Sharp32.py',
    'Trade32.py','Map32.py','Geometry32.py','Repair32.py','Order32.py','MirrorEval32.py','Receive32.py --make',
    'Wire32.py','Audit32.py','Replay32.py','Interface32.py','Price32.py']:run(s)
   for f in D.glob('*.json'):check(f.name)
   assert (P/'Price32.csv').read_text()==(D/'Price32.csv').read_text()
  else:
   for f in D.glob('*.json'):copy(f.name)
   run('Wire32.py');run('Precision32.py');check('Precision32.json')
  for a,v in [('0','Z'),('0 3','Z'),('0 3 1','pass'),('0 4 2','reject'),('1 2 2 2','review'),('1 2 3 2','reject')]:
   assert v in json.loads(run('Receive32.py '+a)).values()
  print('PASS short'if quick else 'PASS full independent verification')
if __name__=='__main__':main()
