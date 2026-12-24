"""双二次残差算例中，对称安全裕量和最少追加前缀位的关系。
只用 Python 标准库，输入是单片题面的半开区间。独立于第 43 轮求解器。
"""
from fractions import Fraction as F
from functools import cache

ROOT = (F(4), F(8), F(1,2), F(3,4))

def peak(c,w):
    return 4 + (c-4)/(1+3*w)

def split(box,i):
    lo,hi=box[i:i+2]
    a,b=list(box),list(box)
    a[i+1]=b[i]=(lo+hi)/2
    return tuple(a),tuple(b)

@cache
def cut(box,d):
    # 在 0<g<3/5 内，此盒存在同码异判对恰好对应 g < cut(box,0)。
    # 最大值需要 c 的开上端，最小值需要 w 的开上端或 c=4。
    # c=4 时最低值为 4，对本范围内所有 g 都是严格好端。
    c0,c1,w0,w1=box
    if d==0:
        return min(5-peak(c0,w1),peak(c1,w0)-5)
    return min(max(cut(child,d-1) for child in split(box,i)) for i in (0,2))

def fixed(box,fields):
    if not fields:
        return cut(box,0)
    return max(fixed(child,fields[1:]) for child in split(box,fields[0]))

if __name__ == '__main__':
    assert [cut(ROOT,d) for d in range(3)]==[F(3,5),F(5,13),F(1,5)]
    assert fixed(ROOT,(0,))==F(5,13)
    assert fixed(ROOT,(0,0))==F(1,5)
    assert fixed(ROOT,(2,))==F(3,5)
    for g in [F(1,2),F(5,13),F(7,20),F(1,5),F(19,100)]:
        print('margin',g,'minimum bits',next((d for d in range(3) if g>=cut(ROOT,d)), '>=3'))
    assert peak(6,F(47,64))==F(948,205)<5-F(7,20)
    assert peak(F(31,4),F(1,2))==F(11,2)>5+F(7,20)
    print("critical margins", *(str(cut(ROOT,d)) for d in range(3)))
