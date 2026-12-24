# 第 42 轮复算

[研究稿](../../papers/Research-42.md) · [Lean 源码](../../proofs/Surface42.lean)

检查七位地址、二维插值、带孔覆盖、同码曲面与连续域下界。后续五位格的 28 至 43 问补证见第 43 轮。

从仓库根目录运行，使用 Python 3.11 或更新版本的标准库并启用断言。脚本在临时目录运行。

~~~sh
python -B tools/replay.py 42
~~~

本轮增加 8 条 Lean 声明。[声明索引](../../DECLARATIONS.md#surface42)标出证明位置。计算程序、几何构造及论文论证的范围彼此独立。全量 Lean 复核见[审计指南](../../AUDIT.md)。
