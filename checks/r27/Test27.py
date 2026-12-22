"""Self-contained checks. A new temporary copy is used for all generated artifacts."""
import sys,time,tempfile,hashlib,shutil,subprocess,gzip
from pathlib import Path
D=Path(__file__).resolve().parent
def digest(f):
 data=f.read_bytes()
 if f.suffix=='.gz':data=gzip.decompress(data)
 return hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest()
def main(short):
 if not __debug__ or sys.version_info<(3,11):raise ValueError('use Python 3.11+ with assertions')
 with tempfile.TemporaryDirectory(prefix='atlas27-')as tmp:
  out=Path(tmp)
  for p in D.iterdir():
   if p.suffix in ['.py','.json','.csv','.gz']and (p.name.startswith('R27_') or '27.'in p.name):shutil.copyfile(p,out/p.name)
  def job(name,*files):
   for item in files:(out/item).unlink(missing_ok=True)
   t=time.perf_counter()
   r=subprocess.run([sys.executable,'-E','-B','-X','utf8',name+'.py'],cwd=tmp,encoding='utf8',capture_output=True)
   print(r.stdout.strip())
   if r.returncode:raise ValueError(r.stderr)
   for item in files:assert digest(out/item)==digest(D/item),item
   print('PASS',name,round(time.perf_counter()-t,3),'s files',len(files),flush=True)
  print('Python',sys.version.split()[0])
  job('Theory27')
  if short:
   job('Joint27');job('Extra27');return
  job('R27_mixed','R27_mixed.json');job('R27_polygon_check')
  job('R27_single','R27_single.json');job('R27_single_check')
  job('Atlas27','Plans-27.json','Search-27.csv')
  job('Bench27','History-27.json.gz','Cases-27.csv','Packets-27.json','Truth-27.json')
  job('Audit27','Intervals-27.csv')
  job('Wire27','Cost-27.csv','Example-27.json','Unseen-27.json')
  job('Extra27','Trim-27.json')
  print('PASS all requested checks. Lean is separate.')
if __name__=='__main__':main('--short'in sys.argv)
