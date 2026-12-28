"""Restricted, honest next-bit receiver. This module has no source data or certificate answers as inputs."""
from fractions import Fraction as F
from itertools import product
import sys
def cone_margin(p,j):
    # This registered cap applies only after the two near-quarter weight records.
    # Interval width in the datum Z00 [4,5) um is 2^-k. c=5-Z00.
    t=int(j,2);c=1-F(t+1,2**len(j))
    A=F(1,4)+F(1,2**p);h=F(3,50);s0=F(9,16)
    e=F(1,1000)
    B=(2+h+e)*A+2*h*(1-s0/2)**3
    return B*B/2-c+h+e-h*((1-s0/2)**4+2*s0*(1-s0/2)**3)
def decide(p,tail=''):
    if p not in (6,7)or tail not in ('','0','1'):return {'result':'outside_demo'}
    # Nominal code c in (1/8,1/4], W20,W02 in [5/4,5/4+2^-p).
    # Assumes Step45 manifest and a nonempty underlying history.
    if tail:
        S=cone_margin(p,'110'+tail)
        return dict(result='pass' if S<0 else 'review',signed_bound=str(S))
    choices=['W20','W02','Z00']
    # Only an upper bound is needed for this one-sided certificate search.
    A=F(1,4)+F(1,2**p)
    caps=[(i,d,cone_margin(p,'110'+d if i=='Z00'else '110'))for i,d in product(choices,'01')]
    eligible=[(m,i,d)for i,d,m in caps if m<0]
    if eligible:
        m,i,d=min(eligible);return dict(result='ask',field=i,level=4,may_certify=d)
    return {'result':'review'}
if __name__=='__main__':print(decide(int(sys.argv[1]),sys.argv[2]if len(sys.argv)>2 else ''))
