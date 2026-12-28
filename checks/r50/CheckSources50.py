"""Optional read-only verification against a *local* copy of the cited public files. No downloads."""
from pathlib import Path
import sys,hashlib
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Pass a local folder containing 2602.07429v2.pdf and source/')
    root=Path(sys.argv[1])
    sha='77a1e2dd4c0ad5a114ea49b1e0eff86c27829561266a5a51943e9db2fd95cfa1'
    if hashlib.sha256((root/'2602.07429v2.pdf').read_bytes()).hexdigest()!=sha:raise ValueError('PDF')
    n=0
    for row in Path(__file__).with_name('Public-blobs.txt').read_text().splitlines()[1:]:
        if not row:continue
        h,f=row.split();p=Path(f)
        if p.is_absolute() or '..' in p.parts:raise ValueError(f)
        v=(root/'source'/p).read_bytes()
        if hashlib.sha1(b'blob '+str(len(v)).encode()+b'\x00'+v).hexdigest()!=h:raise ValueError(f)
        n+=1
    if n!=31:raise ValueError(n)
    print('PASS: local paper v2 (SHA-256), 31 public Git blobs, no external code executed.')
