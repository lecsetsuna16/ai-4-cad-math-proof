"""核验双权重抛物线题。比较连续域内所有 a，选取的位置限于有限格点。"""
from fractions import Fraction as F
from itertools import combinations

def twice_radius(positions,n):
    # 0 是无需额外保存的切线。给定有序点，最远处要么是中点，要么是右端。
    p=(0,)+positions
    return max([2*(n-p[-1])]+[v-u for u,v in zip(p,p[1:])])

def check():
    total=0
    for n in [1,2,4,8,16]:
        for m in range(n+1):
            best=min(twice_radius(s,n) for s in combinations(range(1,n+1),m))
            total+=1
            t=(2*n+2*m)//(2*m+1)
            assert best==t and m*t+t//2>=n
            assert m*(t-1)+(t-1)//2<n
            x=tuple(range(t,min(n,m*t)+1,t))
            if len(x)<m and x[-1:]!=(n,):
                x=x+(n,)
            assert len(x)<=m and twice_radius(x,n)==t
            assert F(t,2*n)**2>=F(1,(2*m+1)**2)
    print("PASS",total,"grid/budget pairs. 16 subdivisions and m=3:", F(5,32)**2)
if __name__=='__main__':
    check()
