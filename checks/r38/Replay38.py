"""Rebuild in a clean temporary directory and compare the mathematical outputs.
Python 3.11+, standard library. --quick regenerates the primary geometry and compact proofs."""
from pathlib import Path
from time import perf_counter
from hashlib import sha256
import tempfile,json,subprocess,sys,shutil,platform
if not __debug__:raise RuntimeError('assertions required')
def run(quick=False):
    start=perf_counter()
    src=Path(__file__).resolve().parent
    assert sha256((src/'Plan38.md').read_bytes()).hexdigest()=='92f15e6c77a54c2ae83bbca88bddffdef9033245ddbd59064d6673e84a29ed75'
    print('PASS predeclared inputs',platform.python_version(),flush=True)
    with tempfile.TemporaryDirectory(prefix='theory38-')as name:
        temp=Path(name)
        for p in [*src.glob('*.py'),src/'Base37.json',src/'Shell37.json']:shutil.copyfile(p,temp/p.name)
        def execute(script,*args):
            tic=perf_counter()
            v=subprocess.run([sys.executable,'-B','-E','-X','utf8',script+'.py',*args],
                             cwd=temp,capture_output=True,encoding='utf8')
            if v.returncode:print(v.stdout,v.stderr);raise ValueError(script)
            msg=v.stdout.strip()
            print(script,'%.3fs'%(perf_counter()-tic),msg.splitlines()[-1][:180],flush=True)
            return msg
        for a in ['Drift38','Tight38','Leaves38','Scope38','Stress38','Search38','Demand38','Reduce38','Price38']:
            execute(a)
        for i,args in enumerate([[],['1'],['1','1'],['1','1','5'],['1','1','1'],['2','1']]):
            plus=['--write-example','Example38.json']if i==0 else []
            q=json.loads(execute('Play38','Example38.json',*args,*plus))
            assert q['worst']==3
            assert q.get('next')==['A','B','C',None,None,None][i]
            assert q['decision']==['ask','ask','ask','reject','pass','conflict'][i]
        if not quick:
            execute('Bench38');execute('Verify38')
        outputs=sorted(temp.glob('*38.json'))
        for p in outputs:assert json.loads(p.read_bytes())==json.loads((src/p.name).read_bytes()),p.name
        assert len(outputs)==(11 if quick else 13),[p.name for p in outputs]
        print('PASS',len(outputs),'fresh mathematical files; local times excluded; %.3fs'%(perf_counter()-start))
if __name__=='__main__':run('--quick'in sys.argv)
