# 第 43 轮复算

[研究稿](../../papers/Research-43.md) · [Lean 源码](../../proofs/Projection43.lean)

检查半开前缀、共享权重投影及带分批限制的 11/12 位策略。

从仓库根目录运行，使用 Python 3.11 或更新版本的标准库并启用断言。脚本在临时目录运行。

~~~sh
python -B tools/replay.py 43
~~~

本轮增加 12 条 Lean 声明。[声明索引](../../DECLARATIONS.md#projection43)标出证明位置。计算程序、几何构造及论文论证的范围彼此独立。全量 Lean 复核见[审计指南](../../AUDIT.md)。

### 本地重放

以下只在独立副本的 checks/r43 目录运行。直接调用生成器可能覆盖副本内的数据。仓库按 Git 提交固定文件内容，运行时不需要另取压缩包。

~~~sh
python -B Read43.py gap
python -B Read43.py vector 0011001101
python -B Read43.py vector 00110011010
python -B Read43.py vector 00110011011
~~~

依次应请求中心残差、请求 mode1、接受、拒收。后两项只在给定双侧承诺时成立。
