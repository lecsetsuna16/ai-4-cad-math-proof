# R47 · 逐位查询的交换定理和信息成本

[研究稿](../../papers/Research-47.md) · [已证与未证](../../papers/Open-47.md) · [Lean 源文件](../../proofs/Exchange47.lean) · [重放记录](../../evidence/Replay47.txt)

验固定预算与裕量、谱系和曲面构造。0 至 33 位数表是回归，任意预算依赖独立的交换证明。模型中查询器只能购买下一位。一次读取整个字段或允许更改工单会改变费用。完整模式重生成 11 份数据。见 [独立检查](Audit47.py) 和 [四种价格](CheckPanels47.py)。

在仓库根目录用 Python 3.11+ 运行。入口只用标准库，在独立的临时副本上操作。保留断言。实际运行时间因机器而异。

~~~sh
python -B tools/replay.py 47
python -B tools/replay.py 47 --quick
python -B checks/r47/Receiver47.py 1/20 100100
~~~

对应的 18 项 Lean 声明列在[声明索引](../../DECLARATIONS.md#exchange47)。完整的连续几何推导仍需阅读研究稿。
