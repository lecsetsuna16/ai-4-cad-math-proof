"""Reproduce all claims that are executable in Python 3.11+. Never overwrites the frozen run.
A scratch directory is created under cwd and cleaned automatically.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import sys,subprocess,shutil,hashlib,json,gzip,zipfile,csv
if not __debug__:raise RuntimeError('enable assertions')
base=Path(__file__).resolve().parent
def sha(s):return hashlib.sha256(s).hexdigest()
def run(root,words):
 print('Run',words,flush=True);t=perf_counter()
 z=subprocess.run([sys.executable,'-E','-X','utf8','-B',*words.split()],cwd=root,text=True,
                    encoding='utf8',capture_output=True)
 if z.returncode:raise RuntimeError(z.stdout+z.stderr)
 print('PASS %.3fs'% (perf_counter()-t),z.stdout.strip().splitlines()[-1][:150],flush=True)
def same(root,files):
 for f in files.split():
  def load(p):
   s=(p/f).read_bytes()
   if f.endswith('.gz'):s=gzip.decompress(s)
   if f.endswith(('.gz','.json')):return json.loads(s)
   return s.decode('utf-8-sig').splitlines()
  assert load(root)==load(base),f
def main():
 assert sys.version_info>=(3,11)
 print('Python',sys.version.split()[0])
 cold=(base/'First-28.zip').read_bytes()
 assert sha(cold)=='0205cd6d8711090c47dfcb6f582b391f686a3e5808e42c6c5825809997f63642'
 with zipfile.ZipFile(base/'First-28.zip')as z:
  for line in (base/'First-28.txt').read_text(encoding='utf-8-sig').splitlines()[1:]:
   if not line:continue
   dig,f=line.split()
   assert sha(z.read(f))==dig.lower()==sha((base/f).read_bytes()),f
 print('PASS first-run snapshots')
 with TemporaryDirectory(dir=Path.cwd())as where:
  target=Path(where)
  def stage(s):
   for f in s.split():shutil.copyfile(base/f,target/f)
  stage('Public-27.json R28_public.json Poly28.py Discover28.py Policy28.py Chart28.py Wire28.py Wire-28.json')
  run(target,'Wire28.py')
  if '--quick'in sys.argv:
   stage('Joint28.py Plans-28.json Packets-28.json Lower28.py')
   run(target,'Joint28.py');run(target,'Lower28.py')
   print('PASS quick receiver');return
  stage('Select28.py')
  run(target,'Discover28.py');run(target,'Select28.py')
  same(target,'Discovery-28.json Plans-28.json')
  stage('Bench28.py Truth-27.json')
  run(target,'Bench28.py')
  same(target,'Sources-28.json Log-28.json.gz')
  stage('R27_check15.py R27_shear15.py R28_cases_key.py')
  for cmd in ['R28_cases_key.py','R27_shear15.py Truth-27.json','R27_check15.py']:run(target,cmd)
  same(target,'R27_shear15.json')
  stage('Verify28.py Lower28.py Joint28.py Audit28.py Compare28.py Promise28.py Stress28.py')
  for cmd in ['Lower28.py','Audit28.py','Joint28.py','Compare28.py','Wire28.py --test','Promise28.py','Stress28.py','Verify28.py']:
   run(target,cmd)
  same(target,'Lower-28.json Packets-28.json Cases-28.csv Contrast-28.json Wire-28.json Promise-28.json Stress-28.json AddressAudit-28.json')
  print('PASS full replay, certificates and negative controls')
if __name__=='__main__':main()
