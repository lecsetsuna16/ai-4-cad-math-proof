"""第 46 轮独立补测。只用 Python 标准库，默认复核 0 至 14 位，可在命令行传最高预算 20。
前提为正文 §3.2 的硬承诺，三字段只许追加下一位，收端知道询问计划。
输出的是给定最坏预算时可保证正确分类所需的最小双侧裕量（微米）。
不使用原研究包里的结论、协议、反例或决策树。计算量随预算迅速增加。
"""
from functools import lru_cache
from fractions import Fraction as F
import sys

# a,b,c 为三个带前导 1 的二进制前缀。其后缀依次是 h/8、63w-47、63r-15。
# 写 t 为 2^已读位数，a 的区间为 [(a-t)/t, (a-t+1)/t]，其余两轴类似。
# M=16(47+y)/[(62+y+z)(3-x)]，对 x,y 增、对 z 减。
# 峰值区间的两端 l,U 都不可取。一个叶子存在相反判定当且仅当
# gamma < min(5-l, U-5)。因此叶子的最低所需裕量为下式。
@lru_cache(maxsize=220000)
def risk(a,b,c):
    t=1<<(a.bit_length()-1)
    m=1<<(b.bit_length()-1)
    n=1<<(c.bit_length()-1)
    u=(46*m+b)*n
    v=(14*n+c)*m
    x=(4*t-a)*(u+v+m)
    y=(4*t-a-1)*(u+v+n)
    L=5*x-16*u*t
    R=16*(u+n)*t-5*y
    if min(L,R)<=0:
        return F(0)
    return F(min(L*y,R*x),x*y)

# 自适应。取三种首问中最小的最坏子风险。若第一个子树已经不优，跳过第二个。
@lru_cache(maxsize=330000)
def adaptive(a,b,c,d):
    best=risk(a,b,c)
    if not d or not best:
        return best
    for axis in range(3):
        p=[a,b,c]
        p[axis]*=2
        left=adaptive(*p,d-1)
        if left>=best:
            continue
        p[axis]+=1
        best=min(best,max(left,adaptive(*p,d-1)))
        if not best:
            break
    return best

# 固定分配。试遍各字段的位数。每个分配只需一条路径达到当前最优值即可停止该分配。
def fixed(d):
    win=F(10)
    plan=None
    def visit(a,b,c,i,j,k):
        value=risk(a,b,c)
        if not value or not i+j+k:
            return value
        axis=0 if i else 2 if k else 1
        p=[a,b,c,i,j,k]
        p[axis]*=2
        p[axis+3]-=1
        left=visit(*p)
        if left>=win:
            return left
        p[axis]+=1
        return max(left,visit(*p))
    for i in reversed(range(d+1)):
        for j in range(d-i+1):
            k=d-i-j
            value=visit(1,1,1,i,j,k)
            if value<win:
                win=value
                plan=(i,j,k)
    return win,plan

if __name__=='__main__':
    limit=int(sys.argv[1]) if len(sys.argv)>1 else 14
    print('bits,adaptive_um,fixed_um,h_bits,w_bits,r_bits')
    for depth in range(limit+1):
        a=adaptive(1,1,1,depth)
        b,p=fixed(depth)
        assert a<=b
        print(depth,a,b,*p,sep=',',flush=True)
        if depth>=15:
            adaptive.cache_clear()
            risk.cache_clear()
