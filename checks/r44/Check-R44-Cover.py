"""R43 已核对的连续族真网库。单位代价为一对真权相同的完整相反来源。
在命令行可传 R43 目录。默认只读验证 R44-Cover-46.json，另加 --search 可重新找解。
不会更改原库或运行几何搜索器。仅导入原归档的几何验算器。"""
import json,gzip,itertools
from collections import Counter
from pathlib import Path
import sys
if not __debug__: raise RuntimeError('Please enable assertions')
args=[s for s in sys.argv[1:] if s!='--search']
r=Path(args[0]) if args else Path(__file__).resolve().parent
sys.path.insert(0,str(r.resolve()))
import os
os.chdir(r)
import CheckContinuous43 as audit
D=json.load(gzip.open('Continuous43.json.gz'))
assert D['weightUnit']==4096 and D['unit']==5120
L=D['library'];M=D['unit']
plans=list((a,b,c,11-a-b-c)for a in range(12)for b in range(12-a)for c in range(12-a-b))
def mask(g,b):
    pref=tuple(11-(((x+2*M)*128//M)^((y+2*M)*128//M)).bit_length() for x,y in zip(L[g][0],L[b][0]))
    return sum(1<<k for k,(e,f,h,i) in enumerate(plans) if e<=pref[0] and f<=pref[1] and h<=pref[2] and i<=pref[3]),pref
def maximal(rs):
    fam={}
    for x in sorted(rs,key=int.bit_count,reverse=True):
        if x and not any(x&y==x for y in fam):fam[x]=rs[x]
    return fam

G=[i for i,v in enumerate(L) if v[1:4]==[4032,9,-1]]
B=[i for i,v in enumerate(L) if v[1:4]==[4032,11,1]]
from functools import lru_cache
@lru_cache(None)
def bit(i):return tuple((x+2*M)*128//M for x in L[i][0])
def candidates():
    # 相同的四个公共前缀长度覆盖同一组分配，只保留一个代表。
    cs={}
    for g,b in itertools.product(G,B):
        v=tuple(11-(x^y).bit_length() for x,y in zip(bit(g),bit(b)))
        if sum(v)>=11:cs[v]=(g,b)
    ex={}
    for v,(g,b) in cs.items():
        x,v2=mask(g,b)
        assert v2==v
        ex[x]=(g,b,v)
    print('coverage patterns',len(ex),'maximal patterns',len(maximal(ex)))
    return ex

def solve(rs):
    from functools import cache,reduce
    fam=list(maximal(rs))
    @cache
    def dp(v):
        if not v:return ()
        cols=[]
        for x in fam:
            if v&x and not any((v&x)&~y==0 for y in cols):cols.append(x)
        cols=[x for x in cols if not any(y!=x and ((v&x)&~y)==0 for y in cols)]
        opt=min(([x for x in cols if x>>i&1] for i in range(len(plans)) if v>>i&1), key=len)
        return min(((x,)+dp(v&~x) for x in opt),key=len)
    v=(1<<len(plans))-1
    ans=dp(v)
    print('answer',len(ans),dp.cache_info())
    assert reduce(int.__or__,ans)==v
    return [rs[x]for x in ans]

def pack(rs):
    fam=list(maximal(rs))
    rows={sum(1<<j for j,c in enumerate(fam) if c>>i &1):i for i in range(364)}
    rows={x:i for x,i in rows.items() if not any(y!=x and y&x==y for y in rows)}
    A=list(rows);n=len(A);N=[sum(1<<j for j,y in enumerate(A) if x&y) for x in A]
    print(n,Counter(x.bit_count()for x in A))
    @lru_cache(None)
    def best(v):
        if not v:return ()
        I=[j for j in range(n) if (v>>j)&1]
        b=min(I,key=lambda i:(v&N[i]).bit_count())
        sol=(b,)+best(v&~N[b])
        if (N[b]&v).bit_count()<=2:return sol
        return max(sol,best(v&~(1<<b)),key=len)
    out=best((1<<n)-1)
    print('pack lower',len(out),best.cache_info())
    return [rows[A[i]] for i in out]

# 独立的证书检查。用整除直接计算前缀，避免复用搜索时的位掩码逻辑。
def code(i,depth):
    return tuple(((a+2*M)*(1<<k))//(16*M) for a,k in zip(L[i][0],depth))

def verify(rows,tests):
    assert len(rows)==len(tests)==len(set(tests))==46
    assert all(j in plans for j in tests)
    assert all(i in G and j in B for i,j in rows)
    for i in G+B:
        audit.verify(L[i])
    for j in plans:
        assert any(code(g,j)==code(b,j) for g,b in rows)
    # 两种分配复用同一对原网，必在逐字段较深的合并分配下仍同码。
    merges={tuple(map(max,x,y)) for x,y in itertools.combinations(tests,2)}
    for q in merges:
        assert {code(i,q) for i in G}.isdisjoint(code(i,q) for i in B)
    print('PASS',len(G),len(B),'pairs',len(G)*len(B),'plans',len(plans),
          'selected',len(rows),'packing',len(tests),'distinct joins',len(merges))

cert=Path(__file__).resolve().with_name('R44-Cover-46.json')
if '--search' in sys.argv:
    ex=candidates()
    rows=[(i,j) for i,j,_ in solve(ex)]
    tests=[plans[k] for k in pack(ex)]
    verify(rows,tests)
    result=dict(unit='ordered good/bad pair at w=63/64, zero-based library indices',pairs=rows,allocations=tests)
    if not cert.exists():cert.write_text(json.dumps(result,indent=1),encoding='utf8')
else:
    doc=json.loads(cert.read_text(encoding='utf8'))
    verify(doc['pairs'],[tuple(v) for v in doc['allocations']])
