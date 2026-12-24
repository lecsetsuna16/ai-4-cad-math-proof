"""第 42 轮独立复核。H=16、量化仪、每轴五位格深。仅用 Python 标准库。
坐标以 1/16 mm 为单位。检验整个矩形的覆盖，不把孔内地址当成合法测点。
下界调用研究主文 §4.4 已复核的同一径向峰模板，半径 0.31 mm。
"""
from fractions import Fraction as F
from itertools import combinations, product


def d2(a, b):
    return sum((x-y)**2 for x, y in zip(a, b))


def outside_holes(p):
    x, y = p
    return all((x-u)**2 + 4*(y-v)**2 > 16 for u,v in [(16,8),(48,24)])


def cover():
    r2 = F(7,80) * 16**2
    rows = [[(x,y) for x in range(4*(i%2),65,8)]
            for i,y in enumerate((2,9,16,23,30))]
    pts = [p for row in rows for p in row]
    assert len(set(pts)) == 43
    assert all(0<=x<=64 and 0<=y<=32 and x%2==0 and outside_holes((x,y))
               for x,y in pts)
    # 上下两条窄带，横向最近差至多 4，纵向差至多 2。
    for row in (rows[0],rows[-1]):
        assert row[0][0]==0 and row[-1][0]==64
        assert all(b[0]-a[0]==8 for a,b in zip(row,row[1:]))
    edge2 = 4**2 + 2**2
    assert edge2 < r2
    # 两排之间按横坐标交替排列，连续三点为一块三角形。
    # 相邻块共边，另补最左、最右的直角三角形。任何三角形内，
    # 到最近顶点距离平方不超过外接半径平方（用重心权重平均）。
    rad2 = set()
    for a,b in zip(rows,rows[1:]):
        z = sorted(a+b)
        assert [x for x,y in z]==list(range(0,65,4))
        assert all(abs(q[1]-p[1])==7 for p,q in zip(z,z[1:]))
        twice_area = 0
        for p,q,t in zip(z,z[1:],z[2:]):
            assert p[1]==t[1] and t[0]-p[0]==8
            double = abs((q[0]-p[0])*(t[1]-p[1])-(q[1]-p[1])*(t[0]-p[0]))
            twice_area += double
            rad2.add(F(d2(p,q)*d2(p,t)*d2(q,t),4*double**2))
        # 两侧缺角的直角顶点不在点表，不能套三顶点公式。
        # 其斜边两端在点表，半径为斜边一半的闭圆盘包含整个直角三角形。
        for p,q in ((z[0],z[1]),(z[-1],z[-2])):
            assert d2(p,q)==65
            twice_area += 4*7
            rad2.add(F(65,4))
        assert twice_area==2*64*7
    assert max(rad2)==F(65,14)**2 < r2
    print("upper",len(pts),"max squared radius (mm^2)",max(rad2)/256,"<",r2/256)


def packing():
    # 28 个可能峰心在保留域内部，彼此大于峰模板同码半径的两倍。
    peaks = [(2+10*i, F(16*(1+16*j),25)) for i,j in product(range(7),range(4))]
    assert all(0<x<64 and 0<y<32 and outside_holes((x,y)) for x,y in peaks)
    sep2 = min(d2(p,q) for p,q in combinations(peaks,2))/F(256)
    assert sep2 == F(5,8)**2 > F(62,100)**2
    print("lower",len(peaks),"min separation (mm) 5/8 > 0.62")


if __name__ == "__main__":
    cover()
    packing()
