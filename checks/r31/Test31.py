"""Fresh-directory replay. Never modifies frozen material. Standard library, Python 3.11+."""
from pathlib import Path
import json,zipfile,hashlib,tempfile,time,sys,shutil,subprocess
D=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256((D/f).read_bytes()).hexdigest()
def main():
 assert sys.version_info>=(3,11)
 assert sha('Freeze31.zip')=='10b6966e59773b4d8e53fa9bd18dedcc6b83b7569b6e6b834d08800bdc01ead4'
 assert sha('First31.zip')=='b91b729dd64133f1d2a787d6e885f25a692fbdcb605bbaa958ac9db36434059a'
 for name in ['Freeze31.zip','First31.zip']:
  with zipfile.ZipFile(D/name)as z:
   for f in z.namelist():assert z.read(f)==(D/f).read_bytes(),f
 for l in (D/'Freeze31.txt').read_text(encoding='ascii').splitlines():
  h,n=l.split()
  assert h.lower()==sha(n)
 print('PASS first-run hashes',sys.version.split()[0],flush=True)
 quick='--quick'in sys.argv
 with tempfile.TemporaryDirectory(dir=Path.cwd())as folder:
  T=Path(folder)
  def stage(words):
   for name in words.split():shutil.copyfile(D/name,T/name)
  def same(words):
   for name in words.split():
    a,b=[(t/name).read_text(encoding='utf8')for t in [D,T]]
    assert (json.loads(a)==json.loads(b)if name.endswith('.json')else a==b),name
  def run(words):
   s=time.perf_counter();a=subprocess.run([sys.executable,'-E','-B','-X','utf8',*words.split()],
      cwd=folder,encoding='utf8',text=True,capture_output=True)
   if a.returncode:raise RuntimeError(a.stdout[-500:]+a.stderr)
   print('PASS',words,round(time.perf_counter()-s,3),'s',a.stdout.strip().splitlines()[-1][:130]if a.stdout.strip()else'',flush=True)
   return a.stdout
  stage('Robust31.py Atlas31.py Public31.json')
  if not quick:
   run('Robust31.py Public31.json NewSol31.json')
   run('Atlas31.py Public31.json NewSol31.json NewChart31.json')
   same('NewSol31.json NewChart31.json')
  stage('Use31.py Deploy31.json')
  for args,expect in [('0','J'),('0 0','Z'),('0 0 4','reject'),('0 1 3','pass'),('1 0 3 4','review'),('2','pass'),('3','reject')]:
   assert expect in json.loads(run('Use31.py '+args)).values()
  if quick:
   stage('NewChart31.json DevChart31.json Dev31.json CheckCharts31.py Integer31.py')
   run('CheckCharts31.py');same('Prices31.csv')
   print('PASS short');return
  stage('Joint31.py Make31.py Audit31.py Integer31.py CheckCharts31.py Baselines31.py Replay31.py Conflict31.py Build31.py Exact30.py CheckShell31.py')
  for r in ('Make31.py --frozen','Make31.py','Robust31.py Dev31.json DevSol31.json',
   'Atlas31.py Dev31.json DevSol31.json DevChart31.json','Use31.py --prepare','Audit31.py','Build31.py','CheckShell31.py',
   'Integer31.py','CheckCharts31.py','Conflict31.py','Baselines31.py','Joint31.py','Replay31.py'):run(r)
  same('Public31.json Dev31.json DevSol31.json DevChart31.json Deploy31.json Audit31.json Shells31.json GridProof31.json Prices31.csv Conflict31.json Baseline31.json Joint31.json Trace31.json Counts31.json')
  print('PASS full independent audit and replay')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 main()
