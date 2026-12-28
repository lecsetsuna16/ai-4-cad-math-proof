# R50 · 精确底网、修剪误差与共享边

[研究稿](../../papers/Research-50.md) · [已证与未证](../../papers/Open-50.md) · [Lean 源文件](../../proofs/Trim50.lean) · [重放记录](../../evidence/Replay50.txt)

以 R49 合成网为输入，验证原弧与弦、两向有理换基、位置误差、拼接、内外包和有限段数上下界。完整运行重建 12 份数据及图，核 34 张三角片和 30 组修剪树。见 [核验](Audit50.py)、[共边](AuditSeam50.py)、[数据表](evidence/Costs50.csv) 及 [图](Figure-50.svg)。

在仓库根目录用 Python 3.11+ 运行。入口只用标准库，在独立的临时副本上操作。保留断言。实际运行时间因机器而异。

~~~sh
python -B tools/replay.py 50
python -B checks/r50/Check-Seam-Jets.py
~~~

对应的 10 项 Lean 声明列在[声明索引](../../DECLARATIONS.md#trim50)。完整的连续几何推导仍需阅读研究稿。

[独立接缝压力测试](../../papers/Seam-50.zh.md) 为发布时补充。可选的 CheckSources50.py 只对照读者另行保有的外部论文与源码，不是主检查的依赖。
