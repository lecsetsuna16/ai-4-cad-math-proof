"""Full standard-library replay in a temporary subdirectory. No writes to frozen files."""
from pathlib import Path
import tempfile,shutil,subprocess,sys,time,json,zipfile,hashlib
if sys.version_info<(3,11)or not __debug__:raise RuntimeError('Python 3.11+ without -O')
D=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256((D/f).read_bytes()).hexdigest()
def check():
 assert sha('R30-checks.zip')=='74348be8fdffb4c0f7f1ca3a5c2f0ec023e9e39e2e2604d34ce1a6ed45979083'
 assert sha('Before30.zip')=='06ebedd5254db7bb7575c8a6ebbe65cacea7c39a271459ab5dfd74710fa71d5c'
 assert sha('First30.zip')=='90707d3d7b0cd67b06fa3ae5ed7cd2817dc34cfbcf44613ced153316741e2614'
 for f in ('Before30.zip','First30.zip'):
  with zipfile.ZipFile(D/f)as z:
   for p in z.namelist():assert z.read(p)==(D/p).read_bytes(),p
 for s in (D/'Before30.txt').read_text().splitlines():
  a,b=s.split();assert sha(b)==a.lower()
 print('PASS frozen inputs and script hashes',sys.version.split()[0])
def main():
 check()
 quick='--quick'in sys.argv
 with tempfile.TemporaryDirectory(dir=Path.cwd())as d:
  t=Path(d)
  def stage(names):
   for f in names.split():shutil.copyfile(D/f,t/f)
  def compare(names):
   for f in names.split():
    a=(D/f).read_text(encoding='utf-8-sig');b=(t/f).read_text(encoding='utf-8-sig')
    if f.endswith('.json'):assert json.loads(a)==json.loads(b),f
    else:assert a==b,f
  def run(args):
   s=time.perf_counter()
   a=subprocess.run([sys.executable,'-B','-E','-X','utf8',*args.split()],cwd=t,
       text=True,capture_output=True,encoding='utf8')
   if a.returncode:raise ValueError(a.stdout[-400:]+a.stderr)
   print('PASS',args,round(time.perf_counter()-s,3),'s',a.stdout.strip().splitlines()[-1][:100],flush=True)
   return a.stdout
  stage('Exact30.py Shell30.py Judge30.py Input30.json')
  if not quick:
   run('Judge30.py Input30.json Solution30.json');compare('Solution30.json')
  stage('Pair30.py Gates30.py Limits30.py')
  for s,out in [('10 12','equivalent'),('35 10','family differs'),('35 70','trim differs')]:
   r=json.loads(run('Pair30.py Input30.json '+s));assert r['comparison']['result']==out
  run('Gates30.py');run('Limits30.py');compare('Gate30.json Limits30.json')
  if quick:print('PASS short replay');return
  stage('Key30.json Independent30.py Replay30.py Compare30.py Plan30.py Attack30.py Budget30.py')
  for name in ['Compare30','Independent30','Replay30','Plan30','Attack30','Budget30']:run(name+'.py')
  compare('Overlay30.json Panel30.csv Trace30.json Visible30.json Menu30.json Stress30.json Samples30.json')
  stage('Build30.py')
  run('Build30.py --frozen');compare('Input30.json Key30.json')
  # Supplied archived scripts reviewed before running and pinned by SHA256.
  with zipfile.ZipFile(D/'R30-checks.zip')as z:
   for p in z.namelist():
    assert '..'not in p and not p.startswith('/')and '\\'not in p and ':'not in p
    if p.endswith('.py')or p.endswith('.json'):
     dest=t/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(p))
  out=run('R30_trim_probe.py')+run('R29_field_recheck.py R29')
  assert out.strip()==(D/'Supplied30.txt').read_text(encoding='utf8').strip()
  print('PASS all independent R30 checks')
if __name__=='__main__':main()
