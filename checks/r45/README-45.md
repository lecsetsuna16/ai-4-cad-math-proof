# R45 · 三轴联合偏移与最少验算行

[研究稿](../../papers/Research-45.md) · [已证与未证](../../papers/Open-45.md) · [Lean 源文件](../../proofs/Coupled45.lean) · [重放记录](../../evidence/Replay45.txt)

从双孔双二次面、真权和保留行出发，重建完整来源网、验乘子上界并核最小击中集。原网位移的单位为 µm。10 nm 摘要不保证无裕量放行。公开版保留数学主算例与合成同码异判例，省去应用侧轴表与对应分片脚本。完整模式重生成 16 份数据。见 [Verify45.py](Verify45.py) 与 [CheckNets45.py](CheckNets45.py)。

在仓库根目录用 Python 3.11+ 运行。入口只用标准库，在独立的临时副本上操作。保留断言。实际运行时间因机器而异。

~~~sh
python -B tools/replay.py 45
python -B tools/replay.py 45 --quick
~~~

对应的 11 项 Lean 声明列在[声明索引](../../DECLARATIONS.md#coupled45)。完整的连续几何推导仍需阅读研究稿。
