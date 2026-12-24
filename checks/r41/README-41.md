# 第 41 轮复算

[研究稿](../../papers/Research-41.md) · [Lean 源码](../../proofs/Shell41.lean)

检查周期有理曲面、共同平移与逐次偏移的区别，以及二阶界下的见证。

从仓库根目录运行，使用 Python 3.11 或更新版本的标准库并启用断言。脚本在临时目录运行。

~~~sh
python -B tools/replay.py 41
~~~

本轮增加 7 条 Lean 声明。[声明索引](../../DECLARATIONS.md#shell41)标出证明位置。计算程序、几何构造及论文论证的范围彼此独立。全量 Lean 复核见[审计指南](../../AUDIT.md)。
