# R49 · 带孔曲面的整面还原与误差包络

[研究稿](../../papers/Research-49.md) · [已证与未证](../../papers/Open-49.md) · [Lean 源文件](../../proofs/Atlas49.lean) · [重放记录](../../evidence/Replay49.txt)

从底网和修剪环重建 9 份数据与 UV 图。验证 5+4 张分离网、共同参数盒、一阶界和 100 条路径。所有离线来源都是解析合成网，calibration/private_oracle.json 为测试端真值，禁止作解码器输入。见 [局部核验](AuditTube49.py)、[解码器](Restore49.py) 与 [示意图](Map-49.svg)。

在仓库根目录用 Python 3.11+ 运行。入口只用标准库，在独立的临时副本上操作。保留断言。实际运行时间因机器而异。

~~~sh
python -B tools/replay.py 49
python -B checks/r49/Restore49.py 0100 1/8 1/4
python -B checks/r49/Restore49.py 1100 1/8 1/4
~~~

对应的 8 项 Lean 声明列在[声明索引](../../DECLARATIONS.md#atlas49)。完整的连续几何推导仍需阅读研究稿。
