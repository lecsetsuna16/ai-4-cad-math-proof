"""Cold start, whole archive audit and deterministic replay. No network or package installs."""
import hashlib,sys,json,zipfile,subprocess,shutil,time,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(name):return hashlib.sha256((D/name).read_bytes()).hexdigest()
def main():
 if not __debug__ or sys.version_info<(3,11):raise RuntimeError('Python 3.11+ with assertions required')
 for name,h in [('Freeze33.zip','28abe7b04a79d74af42041be2f238c346370a6125d8526d8a25965fb83f53460'),
     ('Cold33.zip','8349b1f29c3d7e810d12f33ea5281cd742eed6f4a70b72ca165efe0dbc6fd580')]:
  assert sha(name)==h
  with zipfile.ZipFile(D/name)as z:
   for k in z.namelist():assert z.read(k)==(D/k).read_bytes(),k
 log=(D/'Verification33.txt').read_text(encoding='utf8')
 for f in D.glob('*.lean'):
  assert sha(f.name).upper()in log and 'PASS '+f.name in log
 print('PASS hashes, Lean files and cold-start artifacts',sys.version.split()[0],flush=True)
 quick='--quick'in sys.argv
 with tempfile.TemporaryDirectory(dir=Path.cwd())as stage:
  P=Path(stage)
  def cp(n):shutil.copyfile(D/n,P/n)
  def run(cmd):
   a=time.perf_counter()
   w=subprocess.run([sys.executable,'-E','-X','utf8','-B',*cmd.split()],cwd=P,capture_output=True,text=True,encoding='utf8')
   if w.returncode:raise RuntimeError(w.stdout[-320:]+w.stderr)
   print('PASS',cmd,round(time.perf_counter()-a,3),'s',flush=True)
   return w.stdout
  def compare(n):
   load=lambda a:json.loads((a/n).read_text(encoding='utf8'))
   assert load(P)==load(D),n
  if not quick:
   for f in ['Discover33.py','Cases33.json']:cp(f)
   run('Discover33.py Cases33.json First33.json');compare('First33.json')
  for k in D.glob('*.py'):cp(k.name)
  if quick:
   for k in D.glob('*.json'):cp(k.name)
   for f in ['Examples33.py','Weights33.py','CheckWeights33.py','PolicyCheck33.py','Lower33.py']:run(f)
  else:
   for k in ['Dev33.json','Sharp32.json']:cp(k)
   for s in ['Variants33.py','Legacy33.py','Examples33.py','Discover33.py Dev33.json Choice33.json',
     'Compare33.py','Net33.py','Audit33.py','Obstacles33.py','Lower33.py','Boundary33.py',
     'Plan33.py','Chart33.py','Receive33.py --make','PolicyCheck33.py','Wire33.py','Replay33.py','Weights33.py','CheckWeights33.py']:
    run(s)
   for k in D.glob('*.json'):compare(k.name)
   assert (P/'Cost33.csv').read_bytes()==(D/'Cost33.csv').read_bytes()
  for r,v in [('1','Z'),('1 1 1','Z'),('1 1 1 3','pass'),('1 2 2 2','reject'),('1 4 3','reject'),('0 1 1 1','pass')]:
   assert v in json.loads(run('Receive33.py '+r)).values()
 print('PASS quick'if quick else 'PASS full replay with all regenerated data')
if __name__=='__main__':main()
