"""Standalone receiver reads only a trusted input and a claimed answer. Python 3.11+."""
from netcheck import *
from trimcheck import checktrim
from mapcheck import checkatlas,checkreg
def validate(src,out):
    n,P=check(src,out)
    checktrim(src,out)
    t=checkatlas(src,out,P)
    v=checkreg(src,out,P)
    return n,t,v
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Do not use -O')
    src,out=map(read,sys.argv[1:3])
    print('checked emitted positive claims, counts (base, radial, registration)',validate(src,out))
    print('A:',out['A'],'B:',out['B']['status'],'C:',out['C']['status'])
