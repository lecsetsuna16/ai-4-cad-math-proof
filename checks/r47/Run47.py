"""A clean, offline replay. All scripts use the Python standard library."""
from pathlib import Path
import sys,subprocess,time,hashlib,shutil,tempfile
def run():
    if sys.version_info<(3,11)or not __debug__:raise RuntimeError('Python >= 3.11; keep assertions on')
    t=time.perf_counter();base=Path(__file__).resolve().parent
    manifest=base.parent/'SHA256SUMS.txt'
    if manifest.exists():
        for line in manifest.read_text('utf-8').splitlines():
            h,k=line.split('  ',1)
            assert hashlib.sha256((base.parent/k).read_bytes()).hexdigest()==h,k
    assert hashlib.sha256((base.parents[1]/'proofs'/'Exchange47.lean').read_bytes()).hexdigest() == 'ae5faf9729eea1295519e095348b6e67fda2ad0bf441a60de3c4e39071a6a488'
    mode=sys.argv[1] if len(sys.argv)>1 else '--full'
    check=['Audit47','CheckFactors47','CheckLimits47','CheckPanels47','CheckBlocks47','Playback47']
    short=['Audit47','CheckFactors47','CheckLimits47','CheckBlocks47']
    gen=['Front47','Make47','Bands47','BlockProof47','Faces47','Factor47']
    jobs={'--mini':short,'--check':check,'--full':gen+check+['Verify47']}[mode]
    outputs=dict(Audit47=['Bounds47.json'],Front47=['Budget47.csv'],Playback47=['Example47.json'],
         CheckPanels47=['Adversary47.json'],Make47=['Panels47.json','Price47.csv'],BlockProof47=['Blocks47.json'],
         CheckFactors47=['FactorWitness47.json'],Faces47=['Faces47.json'],Bands47=['Bands47.json'],Factor47=['Supports47.json'])
    generated={f for j in jobs for f in outputs.get(j,[])}
    print(sys.version.split()[0],mode,flush=True)
    def normal(p):return p.read_bytes().replace(b'\r\n',b'\n')
    with tempfile.TemporaryDirectory()as d:
        root=Path(d)
        for p in base.iterdir():
            if p.is_file() and p.suffix in ('.py','.json','.csv') and p.name not in generated:shutil.copyfile(p,root/p.name)
        # Copy the independent checkpoints only after the fast generator.
        for j in jobs:
            if j=='Audit47':shutil.copyfile(base/'Origin47.txt',root/'Origin47.txt')
            s=time.perf_counter()
            r=subprocess.run([sys.executable,'-B','-S','-E','-X','utf8',j+'.py'],cwd=d,stdout=subprocess.PIPE,check=True)
            text=r.stdout.decode().replace('\r','').strip()
            if j=='Verify47':
                assert text==(base/'Origin47.txt').read_text().strip()
            print(j,'%.3f s'%(time.perf_counter()-s),text,flush=True)
        for p in generated:assert normal(root/p)==normal(base/p),p
    print('PASS',len(jobs),'programs',len(generated),'regenerated data objects, %.3f s'%(time.perf_counter()-t))
if __name__=='__main__':run()
