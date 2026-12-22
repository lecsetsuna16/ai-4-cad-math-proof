"""Self-contained regression runner. The full test can take several minutes.
Scripts that regenerate results only write to a fresh temporary copy.
"""
from pathlib import Path
import csv,hashlib,sys,time,tempfile,shutil,subprocess,gzip,json
P=Path(__file__).resolve().parent
def digest(name):
 data=name.read_bytes()
 if name.suffix=='.gz':data=gzip.decompress(data)
 return hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest()
def main(short):
 if not __debug__ or sys.version_info<(3,11):raise RuntimeError('Python >=3.11, assertions enabled')
 print('Python',sys.version.split()[0],'short'if short else 'full',flush=True)
 with tempfile.TemporaryDirectory(prefix='verify25-')as td:
  tmp=Path(td)
  for f in P.iterdir():
   if f.is_file()and f.suffix in ('.json','.py','.csv','.gz'):shutil.copyfile(f,tmp/f.name)
  def job(script,outputs=(),args=()):
   start=time.perf_counter()
   for name in outputs:
    (tmp/name).unlink(missing_ok=True)
   r=subprocess.run([sys.executable,'-E','-X','utf8','-B',script,*args],cwd=tmp,capture_output=True,encoding='utf8')
   if r.returncode:print(r.stdout,r.stderr);raise RuntimeError(script)
   for name in outputs:assert digest(P/name)==digest(tmp/name),name
   print(r.stdout.strip())
   print('PASS',script,round(time.perf_counter()-start,2),'s',' '.join(outputs),flush=True)
  job('Pair25.py')
  job('Audit25.py')
  job('Reject25.py')
  if not short:
   job('Cross25.py')
   job('Pool25.py',['Pair-25.json','Pool-25.json'])
   job('Uniform25.py',['Constants-25.json','Uniform-25.csv'])
   job('ReplayN25.py')
   job('RunN25.py',['Realised-25.csv','TraceN-25.json.gz'])
   job('Select25.py',['Synthetic-25.csv','Truth-25.json','Questions-25.json'])
   job('R25_grid.py',['R25_grid.json'])
   job('R25_packets.py',['R25_packet_174.json','R25_packet_local.json'],['.'])
  print('PASS selected checks'if short else'PASS full R25. R24 base checks and Lean are separate.')
if __name__=='__main__':main('--short'in sys.argv)
