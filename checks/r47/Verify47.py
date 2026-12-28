"""Independent check for R47. Python 3.10+, no third-party modules. Run next to Frontier.py.
Run without arguments to compare R46 checkpoints and test the counterexample.
Use 'python Frontier.py 0 33' to recompute the general adaptive comparison from scratch.
"""
from fractions import Fraction as F
from functools import cache
from itertools import product
import Frontier
if not __debug__:raise ValueError("Keep assertions on")
for (i,j),lo,hi,rank in [
    ((0,1),F(19,4)*62**2/(16*16),F(21,4)*64**2/(16*15),6),
    ((0,2),F(19,4)*62**2/(16*48),F(21,4)*64**2/(16*47),4),
    ((1,2),F(15,48),F(16,47),-2)]:
    assert F(2)**rank<lo<=hi<F(2)**(rank+1)
    print('slope ratios',i,j,lo,hi)
# Critical margin under the proposed greedy fixed allocation, using the LAST possible
# low-height slot (rather than a root) for testing any smaller candidate margin.
def conflict(plan,num,den,strict):
    i,j,k=plan
    D,m,n=1<<i,1<<j,1<<k
    a=5*den-num;b=5*den+num
    for y in range(m):
        W=(47*m+y)*n
        for z in range(n):
            R=(15*n+z)*m
            # strict == True tests risk > num/den. Otherwise tests risk >= num/den.
            s=max(2*D+1,(16*W*D*den+(0 if strict else -1))//((W+R+m)*a)+1)
            if s<=3*D and 16*(W+n)*D*den >= b*(s-1)*(W+n+R)+int(strict):
                return True
    return False
rows='193/189 71/315 71/315 53/399 253/2457 107/1617 311/4875 191/4851 511/13005 777/26059 449/19341 379/19327 4725/310351 463/38595 2033/206845 601/77125 3773/620199 1517/308535 917/236113 763/247551 8111/3288285 19309/9878967 30585/19720219 6089/4929525 38713/39486629 61099/78865135 24457/39431349 6481/13160925 122413/315439607 16307/52582825 19447/78948555 7651/39447865 4663/30042635 19449/157728155'.split()
p=[0,0,0]
for d,t in enumerate(rows):
    g=F(t)
    assert conflict(p,g.numerator,g.denominator,False)
    assert not conflict(p,g.numerator,g.denominator,True)
    if d<=19:
        assert Frontier.fixed(d)[0]==g and not Frontier.adaptive_test(d,g)[0]
    print(d,tuple(p),g)
    i=max(range(3),key=lambda i:F((80,1,3)[i],1<<p[i]))
    p[i]+=1
# A monotone counterexample. 3+x+y+3xy, threshold 5, margin 15/16.
# No endpoint at the tested depths can straddle a decision due to rounding.
def mixed(a,b):
    k=1<<(a.bit_length()-1);l=1<<(b.bit_length()-1)
    def peak(x,y):return 3+F(x,k)+F(y,l)+F(3*x*y,k*l)
    lo=peak(a-k,b-l);hi=peak(a-k+1,b-l+1)
    assert lo!=5-F(15,16) and hi!=5+F(15,16)
    return lo<5-F(15,16) and hi>5+F(15,16)
@cache
def win(a,b,d):
    if not mixed(a,b):return True
    if d==0:return False
    return (all(win(2*a+k,b,d-1) for k in (0,1)) or all(win(a,2*b+k,d-1) for k in (0,1)))
def static(i,j):
    return not any(mixed(a,b)for a,b in product(range(1<<i,2<<i),range(1<<j,2<<j)))
assert not win(1,1,2) and win(1,1,3)
assert not any(static(i,3-i)for i in range(4)) and static(2,2)
assert all(not mixed(a,b)for a,b in [(4,1),(5,2),(5,3),(3,4),(3,5),(3,3)])
print("PASS. At margin 15/16, adaptive 3 vs fixed 4.")
