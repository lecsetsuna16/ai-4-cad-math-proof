# 第 23 轮复现说明

[研究报告](../papers/Research-23.md) · [全部点数区间](Bounds-23.csv) · [候选点集与连续误差界](Plan-23.json) · [实际判定](Decision-23.json)

本包只处理两份公开 N15 记录与数学构造。所有演示保持交付网不动。默认运行不访问网络，无需 CAD 软件或原始零件。以下 Python 命令均在仓库的 checks 目录运行。

## 标准库复算

推荐 CPython 3.12，程序要求 3.11 及以上。请勿用 -O，程序依赖精确断言。

```powershell
python -E -B -X utf8 Test23.py
```

在临时空目录复制输入和源代码，重新制作 9 份结果并核对 SHA-256。文本统一换行，压缩 JSON 比较解压内容。接收端在另一隔离目录重放。预期末行是 `PASS all 9 regenerated files, 9 receiver decisions`。本机一次实测合计约 176 秒，包含构造、复验、读写和启动，见 [日志](../evidence/Reproduction-23.txt)。测试不调用浮点搜索，归档的候选数值仍需重新通过所有几何与区间检查。

只检查现成证明文件，可运行

```powershell
python -E -B -X utf8 Audit23.py
python -E -B -X utf8 NormAudit23.py
```

第一项审核 5 组下界，输出的维数按顺序是 14、14、8、6、3。第二项另做配点逆和逐块二项式限制，检查 6 套点集在两份工单上的上界。重算三方向下界用 `python -E -B -X utf8 Triad23.py`。单独执行生成器会写同名 R23 结果，建议在临时副本运行。

## 两项额外复核

~~~sh
python -E -B -X utf8 Review23.py
python -E -B -X utf8 Cross23.py
~~~

[控制字段补证](../papers/Review-23.md)与[数据](Review-23.json)由第一条命令检查。它重建两张中心及 798 个坏件，确认每个控制行、每个轴、每个保留列都有可翻转验收的合法替代件。两份工单共 91 个覆盖叶块、3,990 次历史重放。见[运行记录](../evidence/Review-23.txt)。

第二条命令调用同一独立实现的结点递推和多项式插值。它重新检查第 22 轮原始 420 个与新增 244 个合格中心覆盖叶块，以及本轮 195 个叶块和 45 行见证。见[交叉核验记录](../evidence/Cross-23.txt)。这两步是封存九份结果以外的补充核验，不涉及重新寻找中心。原版与补充版共享公开原始输入。

## 接收与离线生成分开

只复制 Receiver23.py、Check21.py、Public-20.json.gz、Plan-23.json、History-23.json.gz 到空目录后也可运行

```powershell
python -E -B -X utf8 Receiver23.py
```

[接收端](Receiver23.py)以合法同源为前提。读取预先写好的实际路径，每份计划都在读取新增回执前固定，不把替代件参数、反例位置、未来回执或真假标签用于选点。History 是多条回放的容器，不是将全部回执预先提供给单条策略。初始资料包含已认证的真实归一权重、旧 289 个三维位移和五问。以 nm 计位移，归一 UV 用整数除以 65536。精确数以分数字符串保存，取整回复是三个整数。每条 run 指定点集、合同、裕量和该组回答。alternate14 存放另一合法来源的末次回复，独立代入同一前缀。它不参与第一条决定。

预计依次为以下几组。

1. 5 µm 和 50 µm 的两对 14 点理想历史，每对先通过再拒收。
2. 三条 13 点取整历史，均在各自承诺下通过。
3. 两条仅用已有理想位置和真权的历史，不依赖安全承诺，直接通过。

数值检查器的 numeric-open 是程序预算未证，bound-inconclusive 是充分宽度不够。都不能作失败见证。一般复核合同的数学判据见正文，演示程序执行的是上述九条路径，不是任意外来记录的认证服务。

## 文件与单位

| 程序或数据 | 用途 |
|---|---|
| [Triad23.py](Triad23.py) · [Triad-23.json](Triad-23.json) | 重新实现三角回代，不导入外部三方向脚本 |
| [FindLP23.py](FindLP23.py) · [Hints-23.json](Hints-23.json) | 离线提出近门槛中心及线性扰动，供精确检查。搜索过程可以读证明设计参数，不能据此声称盲选收益 |
| [Build23.py](Build23.py) · [Cubes-23.json](Cubes-23.json) · [Centre-23.csv](Centre-23.csv) | 极点第一个整数除 $10^{17}$ 得归一权，其余三项除 $10^{15}$ 得相对交付点的 mm 残差。L9 除 $10^9$，单位 nm。下界有时以有理分数记录。树路径首位为母片编号，随后 u0、u1、v0、v1 表示二分方向与半区 |
| [Upper23.py](Upper23.py) · [Upper-23.csv](Upper-23.csv) | 计算四层限制后的直径上界，gain 是带量化项的系数放大诊断，extra_column 为消元所用物理列，没读取源极点 |
| [Results23.py](Results23.py) · [Bounds-23.csv](Bounds-23.csv) | 56 行按合同、精度、位置范围和裕量展开。lower_adaptive 是自适应下界，upper_universal 是通用固定集合上界。空上界表示没有证到 |
| [Walk23.py](Walk23.py) · [Walk-23.json](Walk-23.json) · [History-23.json.gz](History-23.json.gz) | 生成真实同源路径。paired14 的第二件确实超差。trim13 的极小变化只证恢复不唯一，两个来源均满足通过承诺 |
| [Audit23.py](Audit23.py) · [NormAudit23.py](NormAudit23.py) | 与主生成器分开的下界和上界核验 |

基础读取、编码与分片沿用随包的少量 R20–R22 模块和公开资料。旧模块作为库，不要求其独立主程序在本包运行。制作时还用原公开编码实现逐一交叉检查 5 组新中心和重放中的第二件。该可选桥接依赖原公开工程，不属于便携复算的必要环节。

## 可选浮点搜索

已测试 NumPy 2.3.5、SciPy 1.16.3。建议单线程。

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -B -X utf8 FindLP23.py
```

默认只比较提议与存档。若再加一个尚不存在的输出文件名则另存提议，不修改 Hints。HiGHS 的 run_crossover 参数由 SciPy 透传，测试环境会显示一次 OptimizeWarning。测试机得到 `proposal comparison True`。换版本可能产生不同可行点，不能用浮点最优状态代替 Build、Audit 和 NormAudit 的核验。

## Lean

本轮 [Width23.lean](../proofs/Width23.lean) 不依赖早期 Lean 文件。已在 Lean 4.24.0 与 Mathlib f897ebcf72cd16f89ab4577d0c826cd14afaafc7 运行。在已配置依赖的仓库根目录运行

~~~sh
lake env node tools/check-lean.mjs
node tools/index.mjs
~~~

[核验记录](../evidence/Verification-23.txt)列出六条公开定理的依赖。另见 [Bridge22.lean](../proofs/Bridge22.lean) 的路径引理与[具名声明索引](../DECLARATIONS.md)。几何矩阵、具体地址和码格的核验由有理数程序与数学手证承担。
