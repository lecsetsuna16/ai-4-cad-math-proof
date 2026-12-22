"""Run in an isolated temporary copy. Core, extra, and supplied checks. Python 3.11+."""
import tempfile,shutil,subprocess,hashlib,gzip,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent
if not __debug__ or sys.version_info<(3,11):raise RuntimeError('Python >= 3.11 with assertions required.')
def digest(f):
 data=f.read_bytes()
 if f.suffix=='.gz':data=gzip.decompress(data)
 return hashlib.sha256(data.replace(b'\r\n',b'\n')).digest()
def main(short):
 with tempfile.TemporaryDirectory(prefix='r26-')as root:
  z=Path(root)
  for s in P.glob('*26.py'):shutil.copyfile(s,z/s.name)
  def job(f,files=()):
   t=time.perf_counter()
   x=subprocess.run([sys.executable,'-E','-X','utf8','-B',f+'26.py'],cwd=z,encoding='utf8',capture_output=True)
   print(x.stdout.rstrip(),flush=True)
   if x.returncode:raise RuntimeError(x.stderr)
   for item in files:assert digest(z/item)==digest(P/item),item
   print('PASS',f,round(time.perf_counter()-t,3),'s regenerated',len(files),flush=True)
  print('Python',sys.version.split()[0])
  job('Design',['Plans-26.json']);job('Bounds');job('Obstacles',['Obstacles-26.json'])
  job('Compile',['Nets-26.json'])
  job('Prices',['Costs-26.csv','Amortise-26.csv','ProofCost-26.json'])
  if short:return
  job('Run',['Receipts-26.json.gz','Packets-26.json','Truth-26.json','Results-26.csv','Baselines-26.csv'])
  job('Cert');job('Protocol');job('Addendum');job('Candidate',['Candidate26.json'])
  print('PASS full, Lean checked separately')
if __name__=='__main__':main('--short'in sys.argv)
