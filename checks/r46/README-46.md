# R46 · 七处表失效半径与工程去重

[研究稿](../../papers/Research-46.md) · [已证与未证](../../papers/Open-46.md) · [Lean 源文件](../../proofs/Safe46.lean) · [重放记录](../../evidence/Replay46.txt)

复算两套固定清单的代数边界、边带外证、三字段补位上下界与重新选址的界。读 [EdgeCheck46.py](EdgeCheck46.py) 与 [CheckBits46.py](CheckBits46.py)。已知固定表临界点不能作任意表的排除界。完整模式重生成 16 份数据。

在仓库根目录用 Python 3.11+ 运行。入口只用标准库，在独立的临时副本上操作。保留断言。实际运行时间因机器而异。

~~~sh
python -B tools/replay.py 46
python -B tools/replay.py 46 --quick
~~~

对应的 8 项 Lean 声明列在[声明索引](../../DECLARATIONS.md#safe46)。完整的连续几何推导仍需阅读研究稿。
