"""Search for counterexamples to the two proposed tables, at a larger common radius."""
import Cases45 as W
from Select45 import *
def run():
    out=[]
    for name in ['A','B']:
        for h in [F(1,32),F(1,128)]:
            sel=menu(name);S=[addr(*p)for p in sel];R=problem(S,float(h),0)
            for q in sites(32):
                p=propose(addr(*q),S,h,R,F(1,100),[])
                if p is None:continue
                g=W.complete(p[0],h)
                if W.absCode(g)!=[1,1,1] or any(W.sq(W.check_xyz(g,r))>25 for r in sel):continue
                if W.sq(W.check_xyz(g,q))>F(501,100)**2:
                    out.append([name,h,q,g]);break
            else:raise RuntimeError('undecided')
    save('Attack45',out)
if __name__=='__main__':run()
