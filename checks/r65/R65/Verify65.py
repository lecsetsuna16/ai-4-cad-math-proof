"""Read-only checks. No optimizing flags, downloads, search scripts or external data."""
from pathlib import Path
from time import perf_counter
import json,sys,platform,hashlib
here=Path(__file__).resolve().parent

def verify():
    if not __debug__:raise RuntimeError("Assertions are required")
    print("Python",platform.python_version(),"rational and integer checks",flush=True)
    inventory=here.parent/'SHA256SUMS.txt'
    if inventory.exists():
        names=set()
        for l in inventory.read_text(encoding='ascii').splitlines():
            s,name=l.split("  ",1)
            assert name not in names and (here.parent/name).resolve().is_relative_to(here.parent.resolve())
            assert hashlib.sha256((here.parent/name).read_bytes()).hexdigest()==s
            names.add(name)
        print("SHA256 manifest entries",len(names))
    start=perf_counter()
    def timing(title,f):
        print("BEGIN",title,flush=True)
        t=perf_counter()
        z=f()
        print("PASS",title,round(perf_counter()-t,3),"s",flush=True)
        return z
    import Gauss65, Alt65, Finite65, VerifySquare
    timing("Hermite and exact stencils",Gauss65.hermite)
    timing("five-gap inequality [polar form, packed integers]",Alt65.run)
    try:import numpy
    except ModuleNotFoundError:
        print("No NumPy. Second arithmetic path skipped. Packed proof above is independent.")
    else:
        import Blocks65
        print("NumPy",numpy.__version__,flush=True)
        timing("five-gap inequality [power conversion, int64]",Blocks65.run)
    Z=timing("small finite layers, full facets",Finite65.build)
    assert Z==json.loads((here/'small.json').read_bytes())
    timing("entire square and 154 distinct obstructions",VerifySquare.run)
    print("R65 Python PASS",round(perf_counter()-start,3),"s",flush=True)
if __name__=='__main__':verify()
