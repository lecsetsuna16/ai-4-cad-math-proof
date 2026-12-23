"""Self-contained recheck under Python 3.11+. Run in a fresh unpacked folder."""
import os,sys,zipfile,subprocess,json
from pathlib import Path
from time import perf_counter
if not __debug__:raise RuntimeError("Enable assertions")
os.chdir(Path(__file__).resolve().parent)
with zipfile.ZipFile('Frozen36.zip') as z:
    for name in z.namelist():assert z.read(name)==Path(name).read_bytes()
t=perf_counter()
for call in ('Audit35in36','Normals36','Root36','Trap36','Cases36','Bench36','Check36','Sharp36','Second36'):
    b=perf_counter()
    x=subprocess.run([sys.executable,'-E','-B','-X','utf8',call+'.py'],capture_output=True,encoding='utf8')
    if x.returncode:print(x.stdout,x.stderr);raise RuntimeError(call)
    print('PASS',call,round(perf_counter()-b,3),'seconds',flush=True)
    print(x.stdout.strip(),flush=True)
print('elapsed',round(perf_counter()-t,2))
