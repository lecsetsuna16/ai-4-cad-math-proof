# 第 52 轮复算

[研究稿](../../papers/Research-52.md) · [适用边界](../../papers/Open-52.md) · [方法说明](../../papers/Note-52.md) · [Lean](../../proofs/Clearance52.lean) · [声明](../../DECLARATIONS.md#clearance52)

仅需 Python 3.11+ 标准库。在仓库根目录运行下列命令。请保留断言。程序在临时目录工作，无需网络或 CAD 软件。

~~~sh
python -B tools/replay.py 52
~~~

从既有底网重新计算非邻面距离、共同参数带、矩阵最坏放大及端面扰动。复核 [Audit52.py](Audit52.py) 与 [Read52.py](Read52.py)。[候选](input/Proposed52.json) 中浮点优化只用于提名，整数与分数核验无需再次安装优化器。

[复算入口](Replay52.py) · [合成证据目录](evidence/) · [Lean 局部验证记录](Lean-52.txt)

全部形式化检查在仓库根目录按 [AUDIT.md](../../AUDIT.md) 执行。Lean 记录只覆盖逐条声明。算例描述和其他数学论证需独立审读。
