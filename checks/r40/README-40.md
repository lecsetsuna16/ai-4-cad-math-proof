# 第 40 轮复算

[研究稿](../../papers/Research-40.md) · [Lean 源码](../../proofs/Cover40.lean)

检查已知域、未知修剪、资格询问与量化边界的合成算例。

从仓库根目录运行，使用 Python 3.11 或更新版本的标准库并启用断言。脚本在临时目录运行。

~~~sh
python -B tools/replay.py 40
~~~

本轮增加 9 条 Lean 声明。[声明索引](../../DECLARATIONS.md#cover40)标出证明位置。计算程序、几何构造及论文论证的范围彼此独立。全量 Lean 复核见[审计指南](../../AUDIT.md)。
