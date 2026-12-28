# R48 · 可逆坐标系与最坏读取系数

[研究稿](../../papers/Research-48.md) · [已证与未证](../../papers/Open-48.md) · [Lean 源文件](../../proofs/Basis48.lean) · [重放记录](../../evidence/Replay48.txt)

从展开的合成控制网找因子和可逆坐标，重建 7 份证据，逐一核对 72 条路径。两位方案允许事前校准量程。不能把最少回答位等同于完整存储。见 [基选择](Basis48.py)、[独立审计](Audit48.py) 与 [未决范围](../../papers/Open-48.md)。

在仓库根目录用 Python 3.11+ 运行。入口只用标准库，在独立的临时副本上操作。保留断言。实际运行时间因机器而异。

~~~sh
python -B tools/replay.py 48
~~~

对应的 9 项 Lean 声明列在[声明索引](../../DECLARATIONS.md#basis48)。完整的连续几何推导仍需阅读研究稿。
