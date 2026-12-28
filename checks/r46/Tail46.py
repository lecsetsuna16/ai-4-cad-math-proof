"""Prove away all blocks except certified side rectangles. Source net is never subdivided as data."""
from Rows45 import *
class Tail(Prover):
    def cell(self,i=0,j=0,d=1,path=''):
        if d>=64 and any(64*a<d and 31*d<=64*b<33*d for a,b in ((i,j),(j,i))):
            self.leaves[path]='edge'
            return True
        return super().cell(i,j,d,path)
def pack(k,v):
    Path(k+'.json.gz').write_bytes(gzip.compress(json.dumps(v,default=str,separators=(',',':')).encode(),mtime=0))
def run():
    for a in json.loads(Path('Limits46.json').read_bytes()):
        k=a['name'];h=F(a['bracket_um'][1])
        Z=Tail(menu(k),h if a['k'] else F(0),h,limit=12)
        V=Z.solve();assert V
        assert 'edge'in V['leaves'].values()
        pack(k+'-Tail'+str(a['k']),V)
if __name__=='__main__':run()
