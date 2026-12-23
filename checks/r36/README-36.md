# 第 36 轮复算

从仓库根目录执行 `python -B tools/replay.py 36`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r36/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[主文](../../papers/Research-36.md) · [旧面板审计](../../papers/Audit-36.md)

仅 Python 3.11 以上标准库，断言必须启用。小包 Mini-36.zip 直接在其解压目录执行前四条，无评测来源和已存答案。

~~~text
python -B Quick36.py Panel36.json
python -B Quick36.py --use -1 -1 -1
python -B Quick36.py --use 1 1 1
python -B Panel36.py Panel36.json
python -B Check36.py
python -B Sharp36.py
python -B Second36.py
python -B ../../tools/replay.py 36
~~~

第二、三步依次为 pass 和 reject，适用基础 ±50 nm 合同。第四步是可选的完整区间计算。最后一步重建全部数学产物到当前副本，不调用外部求解器，包含约三万项局部支撑，一次本机运行约 68 秒，内存可能达到数百 MB。小包只运行第一步一般就能得到有保证的结果。完整运行用 [Frozen36.zip](Frozen36.zip) 核验规则与核心程序字节。修改变体测试请复制出另一目录直接运行单个脚本，不要擅自覆盖冻结基线。核查计时须容许环境差异。

## 数据和脚本

- [Panel36.json](Panel36.json) 是无答案输入。按文中模板定义三次过渡、四条混合响应、共享系数及其有理分母，profiles 每列给中心和两个权系数的整数分子。输入不是任意 NURBS 解析接口。Quick36 尝试定长符号方向和零码原件。仅对能签的条件输出结论。Panel36 针对同一输入运行精确支撑覆盖和前缀搜索，执行 python -B Panel36.py --use 可以从空历史得到推荐位置，后接空格分隔整数表示已读前缀。
- [Param36.py](Param36.py) 表示干扰维数 1 或 2 的严格半空间族。多项式按常数至最高次排列。[Root36.py](Root36.py) 用本原多项式及有理隔离区间表示实根，root(...) 不是舍入近似。多个证书使用不同的根包围时，[Bench36.py](Bench36.py) 按多项式和根序号对齐所有失败位图。Choice36.json 保存区间、候选、路径、解码及四处的缺口例。Choice、Short 和 Sharp 是不同的签收规则。
- [Trap36.py](Trap36.py) 重算原一权比题、不可交换量词和掉秩反例，输出 Trap36.json 与 Interior36.json。Cases36 生成公开变体并记录首次快筛结果，near 的 open 保留，后续余量另在 Post36.json。Check36 不导入发现程序，重建两张真实齐次网及正反例，输出 [Nets36.json](Nets36.json)。每个齐次点是 (wX,wY,wZ,w)，长度 µm。按主文恢复裁域。
- [Sharp36.py](Sharp36.py) 为基础面、原三地址和指定误差范围生成临界查表。多项式按升幂保存。解码例为 python -B Sharp36.py 1 1 -2。仅对承诺、合法来源及已证半宽保证。Second36 重新用整数顶点和六项行列式交叉核验。
- [Audit35in36.py](Audit35in36.py) 从旧题面重建所有位置，输出 Audit36.json。Normals36 需在它之后运行，给出附加模板方向与两组同和异判例。小包不含此旧面板。所有历史回放脚本只在观测能力冻结后使用。
- [Replay36.txt](../../evidence/Replay36.txt) 是完整实测记录。单次计时见 Bench36.json。剪枝前后的可行域事件数量不同，所有 2,281 个非空掩码经细分对齐后相同。它们是同一求解器的两种模式，独立几何与临界检查有不同的入口。

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 36 轮原始公理记录](../../evidence/Verification36.txt)。
