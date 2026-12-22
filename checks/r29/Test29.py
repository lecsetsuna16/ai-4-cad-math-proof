"""No changes to original snapshots. Use --full to regenerate the blind run in isolation."""
import hashlib,sys,json,shutil,zipfile,subprocess,tempfile,time,os
from pathlib import Path
if not __debug__ or sys.version_info<(3,11):raise RuntimeError('Python 3.11+ with assertions')
D=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256((D/p).read_bytes()).hexdigest()
def verify():
 assert digest('Before29.zip')=='33484d92974d650b3f658bebbb4afa5549302bb2ba18cdeb7110babf6a66f790'
 assert digest('First29.zip')=='5b71f7924b8dc810e09a96adbc77fc0d20cef62db5669e7a830498c50b64a14f'
 assert digest('First-28.zip')=='0205cd6d8711090c47dfcb6f582b391f686a3e5808e42c6c5825809997f63642'
 for file in ['Before29.zip','First29.zip']:
  with zipfile.ZipFile(D/file)as z:
   for name in z.namelist():assert z.read(name)==(D/name).read_bytes(),name
 for s in (D/'Before29.txt').read_text().splitlines():
  h,f=s.split();assert digest(f)==h.lower()
 print('PASS 3 archives, first-run code and data')
def main():
 verify()
 deep='--full'in sys.argv
 with tempfile.TemporaryDirectory(dir=Path.cwd())as local:
  t=Path(local)
  def stage(words):
   for k in words.split():
    dst=t/k;dst.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(D/k,dst)
  def run(words):
   stamp=time.perf_counter()
   a=subprocess.run([sys.executable,'-E','-B','-X','utf8',*words.split()],cwd=t,
          capture_output=True,text=True,encoding='utf8')
   if a.returncode:raise RuntimeError(a.stderr+a.stdout[-300:])
   print('PASS',words,round(time.perf_counter()-stamp,3),'s',a.stdout.strip().splitlines()[-1][:157]if a.stdout.strip()else '',flush=True)
   return a.stdout
  def compare(files):
   for k in files.split():
    a,b=(D/k).read_text(encoding='utf8'),(t/k).read_text(encoding='utf8')
    if k.endswith('.json'):assert json.loads(a)==json.loads(b),k
    else:assert a==b,k
  print(sys.version.split()[0], 'full'if deep else 'short')
  stage('Poly28.py Chart28.py Discover28.py Select28.py Core29.py Cold29.py Study29.json')
  if deep:
   run('Cold29.py Study29.json Answers29.json --all --quiet')
   compare('Answers29.json')
  else:
   stage('Answers29.json')
  stage('Identity29.py Pair29.py')
  # Only the two public inputs (not prior solutions) are passed to the pair process.
  a=json.loads(run('Pair29.py Study29.json 27 2'))
  assert a['result']=='equal'and a['same_chart']
  stage('StudyKey29.json Policy28.py First-28.zip Make29.py Menu29.py')
  run('Make29.py --hold');compare('Study29.json StudyKey29.json')
  run('Identity29.py');compare('Table29.csv')
  run('Menu29.py')
  stage('old/Plans-28.json old/AddressAudit-28.json Replay29.py Carry29.py Guard29.py RawGuard29.py')
  for test in ['Replay29.py','Carry29.py','Guard29.py','RawGuard29.py']:run(test)
  compare('Pairs29.json Replays29.json Support29.json Guard29.json')
  if deep:
   stage('R28_equivalence_check.py R29_menu_check.py old/R27_shear15.json old/Verify28.py Early29.py')
   result=run('R28_equivalence_check.py First-28.zip')+run('R29_menu_check.py')
   assert result.strip()==(D/'RefRun29.txt').read_text(encoding='utf8').strip()
   run('old/Verify28.py');compare('old/AddressAudit-28.json')
   run('Early29.py');compare('Early29.json')
  print('PASS exact raw-field identities, transport and independent replays')
if __name__=='__main__':main()
