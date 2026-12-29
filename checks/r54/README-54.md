# 第 54 轮复算

[研究稿](../../papers/Research-54.md) · [适用边界](../../papers/Open-54.md) · [方法说明](../../papers/Note-54.md) · [Lean](../../proofs/Repair54.lean) · [声明](../../DECLARATIONS.md#repair54)

需要 Python 3.11+ 和 NumPy，已用 Python 3.12.16、NumPy 2.3.5 复验。在仓库根目录运行下列命令。请保留断言。程序在临时目录工作，无需网络或 CAD 软件。

~~~sh
python -B tools/replay.py 54
~~~

八组合成圆柱案例、共同保序和斜率限制、13 组最少观测、72 行报文的闭壳验证。详见 [Audit54.py](Audit54.py)、[Proof54.py](Proof54.py)、[计价表](evidence/fees.csv) 和 [72 行证书](input/Proof72.json)。证书核验从归档的原始解和对偶开始。可选搜索脚本 Select54.py 另需 SciPy，若要尝试请在新副本中执行。

[复算入口](Replay54.py) · [合成证据目录](evidence/) · [Lean 局部验证记录](Lean-54.txt)

全部形式化检查在仓库根目录按 [AUDIT.md](../../AUDIT.md) 执行。Lean 记录只覆盖逐条声明。算例描述和其他数学论证需独立审读。
