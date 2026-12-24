"""独立设计的第 43 轮合成单元测试。仅检验同参标量残差模型。
长度用微米，权重为无量纲。保留域含中心。四条边的历史精确值均为 4。
连续范围由 B=4u(1-u)v(1-v) 的上界及分式的单调性给出。
"""
from fractions import Fraction as F
from itertools import product


def d(b, c, w):
    return 4 + (c-4)*b/(w*(1-b)+b)


def basis(t):
    return ((1-t)**2, 2*t*(1-t), t*t)


def tensor(u,v,c,w):
    numerator = denominator = 0
    for i,j in product(range(3), repeat=2):
        center = (i,j) == (1,1)
        mass = basis(u)[i]*basis(v)[j]*(1 if center else w)
        numerator += mass*(c if center else 4)
        denominator += mass
    return numerator/denominator


if __name__ == '__main__':
    x = F(1,2)
    w = F(33,64)
    c_good, c_bad, c_pass = F(5), F(63,8), F(25,4)
    assert F(1,2) <= w < F(3,4)
    assert all(4 <= c < 8 for c in (c_good,c_bad,c_pass))
    for c in (c_good,c_bad,c_pass):
        for u,v in product((F(0),F(1,8),x,F(3,4),F(1)),repeat=2):
            b = 4*u*(1-u)*v*(1-v)
            assert tensor(u,v,c,w) == d(b,c,w)
            if b == 0:
                assert tensor(u,v,c,w) == 4
    peaks = [d(F(1,4),c,w) for c in (c_good,c_bad,c_pass)]
    assert peaks[0] <= F(9,2) and peaks[1] >= F(11,2) and F(9,2)<peaks[2]<5
    # 在中心开方块外 B<=7/64。取闭包端点给出严格小于 5 的全域上界。
    outer = d(F(7,64),8,F(1,2))
    low_upper = d(F(1,4),6,F(1,2))
    high_lower = d(F(1,4),6,F(3,4))
    assert outer < 5 and low_upper < 5 and high_lower > F(9,2)
    assert 6 <= c_pass < 8 and 6 <= c_bad < 8
    print("peaks",*[str(p) for p in peaks], "outside upper",outer)
    print("low half peak upper", low_upper, "high half peak lower",high_lower)
