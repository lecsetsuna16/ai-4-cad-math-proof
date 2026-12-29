"""Run within an independent copy. NumPy is required for the final shell replay. No model, external call or CAD files."""
import subprocess,sys,time,json
from pathlib import Path
if not __debug__:raise RuntimeError("Use assertions")
root=Path(__file__).resolve().parent
def do(f):
    print('checking',f,flush=True);start=time.perf_counter()
    subprocess.run([sys.executable,'-E','-B','-X','utf8',*f.split()],cwd=root,check=True)
    print('elapsed %.3fs'%(time.perf_counter()-start),flush=True)
from Cylinder54 import classify,samples,save
payload=json.loads((root/'evidence/cylinders.json').read_bytes())
assert save([dict(net=d,result=classify(d)) for d in samples()])==save(payload)
assert len(list((root/'evidence').glob('row-*.json')))==12
for f in ['Audit54.py','Order54.py','input/Normal53.py','input/OneLinear54.py','input/Validate72.py','Proof54.py','Fees54.py','input/Shell72.py input/R53']:do(f)
print('R54 public replay PASS')
