# 第 53 轮复算

[研究稿](../../papers/Research-53.md) · [适用边界](../../papers/Open-53.md) · [方法说明](../../papers/Note-53.md) · [Lean](../../proofs/Atlas53.lean) · [声明](../../DECLARATIONS.md#atlas53)

需要 Python 3.11+ 和 NumPy，已用 Python 3.12.16、NumPy 2.3.5 复验。在仓库根目录运行下列命令。请保留断言。程序在临时目录工作，无需网络或 CAD 软件。

~~~sh
python -B tools/replay.py 53
~~~

从给定有向矩形格、环形图册恢复路径证明。回放 [Check53.py](Check53.py) 和 [Blind53.py](Blind53.py)，隔离收端不提供原始端面或生成用空间逆。先检查 16 面网和 4 面壳的图册适用性，再看 423 个基线未决盒和 96 行可行清单。

[复算入口](Replay53.py) · [合成证据目录](evidence/) · [Lean 局部验证记录](Lean-53.txt)

全部形式化检查在仓库根目录按 [AUDIT.md](../../AUDIT.md) 执行。Lean 记录只覆盖逐条声明。算例描述和其他数学论证需独立审读。
