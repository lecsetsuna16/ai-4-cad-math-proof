# 第 51 轮复算

[研究稿](../../papers/Research-51.md) · [适用边界](../../papers/Open-51.md) · [方法说明](../../papers/Note-51.md) · [Lean](../../proofs/Jets51.lean) · [声明](../../DECLARATIONS.md#jets51)

仅需 Python 3.11+ 标准库。在仓库根目录运行下列命令。请保留断言。程序在临时目录工作，无需网络或 CAD 软件。

~~~sh
python -B tools/replay.py 51
~~~

核对有向用边、面迹和顶点，再检查两层间距。窄带、横穿与双覆盖分别用独立例子检验。回放包含第 50 轮的修剪边界回归。分数构网、重建证据并重验签名。检查 [Audit51.py](Audit51.py) 和 [Replay51.py](Replay51.py)。

[复算入口](Replay51.py) · [合成证据目录](evidence/) · [Lean 局部验证记录](Lean-51.txt)

全部形式化检查在仓库根目录按 [AUDIT.md](../../AUDIT.md) 执行。Lean 记录只覆盖逐条声明。算例描述和其他数学论证需独立审读。
