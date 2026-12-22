# 第 24 轮复算

从仓库根目录可运行 `python -B tools/replay.py 24`。下文的 Python 命令从 `checks/r24-25/` 的副本执行。

[中文报告](../../papers/Research-24.md) · [合同与地址表](Costs-24.csv) · [通用测点方案](Depth-24.csv) · [16 位实际费用](Runlocal-24.csv) · [深地址实际费用](Run174-24.csv)

本包限于两个 N15 数学工单与构造来源。请在本目录的副本中执行命令。默认核验只用 Python 3.11 或更新版本的标准库，不需要网络、企业数据或其他轮次的 ZIP。不要用 -O，精确断言属于核验内容。

## 复核入口

```powershell
python -E -X utf8 -B Test24.py --short
python -E -X utf8 -B Test24.py
```

任选一个入口。短版约数十秒至两分钟，在空临时目录重建六份常数、几何和成本文件，统一换行后比 SHA-256。完整版另核验四条浅地址、四条深地址实际回执和所有已存的条件分支，需数分钟。若只核验现成轨迹可用

```powershell
python -E -X utf8 -B TraceAudit24.py
```

预期末行为 `PASS 8 trajectories, 3 whole conditional forests`。它不导入 Local24 的浮点选址，依据有理数半空间逐节点验证 16 位条件树，检查每份实际读数并重跑接收端。它与生成器共享若干读入、估计和极值函数。分开的 [Check24.py](Check24.py) 以另一种核与 Bernstein 限制检查固定方案下界和一维求和，未独立重写全部 CAD 求值过程。

## 从头生成

单独执行生成器会写入本轮同名输出，请在解压副本运行。

```powershell
python -E -X utf8 -B Bound24.py
python -E -X utf8 -B Lab24.py
python -E -X utf8 -B Phase24.py
python -E -X utf8 -B Fixed24.py
python -E -X utf8 -B Totals24.py
python -E -X utf8 -B Check24.py
python -E -X utf8 -B Replay24.py 174
```

若要重选 16 位条件树才需 NumPy。测试环境是 NumPy 2.3.5。不同浮点库可能给出其他排序，务必再运行认证。

```powershell
$env:OPENBLAS_NUM_THREADS='1'
python -X utf8 -B Replay24.py local
python -E -X utf8 -B TraceAudit24.py
```

[运行日志](../../evidence/Reproduction-24.txt)给出本次顺序、费用与判定。费用模型是显式全长地址加 84 bit 三分量，只有新增地址计费。脚本不是测量仪器 API 或工业协议报价。

## 文件分工

| 文件 | 含义 |
|---|---|
| [Frames-24.json](Frames-24.json)、[Grid24.py](Grid24.py) | 固定码包、五问、合法旧地址、周期物理基和精确配点。5 µm、50 µm 两档用 5000、50000 nm 标识。权重以来源最大权为 1 |
| [Bound24.py](Bound24.py)、[Proof-24.json](Proof-24.json) | 原 77 个换档区间的审查，改进的每轴 14 个区间、导数和行列式界。小数只作显示，预算用整数和分数比较 |
| [Phase24.py](Phase24.py)、[Phase-24.json](Phase-24.json) | 整个有限网格的同码障碍。参数为存在性证明中的允许区间，非在线变量。obstruction=false 只表示这项充分证明未通过 |
| [Fixed24.py](Fixed24.py)、[Fixed-24.json](Fixed-24.json) | 同一免费历史下的两参数矩形、投影下界和静态方案必要点数。alpha_millionth 除一百万 |
| [Pairs-24.json](Pairs-24.json)、[Lab24.py](Lab24.py)、[Collision-24.json](Collision-24.json) | 四份给定离线方向向量及完整原件生成与重编码核对。times1e8 除一亿，和 L9 的十亿分母分别使用。对照地址只用于评测 |
| [Pilot24.py](Pilot24.py)、[Local24.py](Local24.py)、[Locate24.py](Locate24.py)、[Verdict24.py](Verdict24.py) | 接收侧，只需 Frame、精确真权、289 个理想三维位移和按请求返回整数三元组的函数。咨询方案不需原件候选文件。声明式上界表用于深地址证书 |
| [Replay24.py](Replay24.py)、[Protocol-24.md](Protocol-24.md) | 隔离模拟器与接收端。前 14 个位置固定，16 位方案按已付费回复制树。两份中心是已见题，不作为独立留出 |
| [Tracelocal-24.json.gz](Tracelocal-24.json.gz)、[Trace174-24.json.gz](Trace174-24.json.gz) | 解压为 JSON。每条含 summary、proof、result、log。log 依次是阶段、同步轮、归一 u、归一 v、整数三轴 nm。分数以字符串保存。条件树节点是两个 16 位地址分子、半格左整数、两端界乘一亿、左右子树。空节点表示已到宽度 |
| [Totals24.py](Totals24.py) | 生成 60 行预算。open 和上界空白表示没有统一充分证书，impossible 才有全地址碰撞，inherited 引用第 23 轮。any 为允许连续地址，实际使用的有限深度另列 |

给定自己的合法同协议输入时，调用 Pilot24.start(frame, weights, old, oracle, p)。weights 和 old 为 Fraction 数组，old 按 Frame.addr 顺序，单位 nm。oracle 接受两个归一 Fraction 组成的元组并返回三个整数。深地址先调用 Locate24.locate，再调用 estimate_all。16 位方案可用 Local24.make 和 play，整棵条件树若出现 open 应停止套用该证书。假定有可信合法来源，任意伪造历史的全维一致性判定不在原型功能内。

包中随附 R20–R23 必要公开数据和基础库，作为库使用，不运行旧轮主程序。未修改旧轮封存内容。

## Lean

以下 Lean 命令从仓库根目录执行。

[Brackets24.lean](../../proofs/Brackets24.lean) 使用 Lean 4.24.0 与 Mathlib 提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。在仓库根目录执行

```powershell
lake env lean -DwarningAsError=true proofs/Brackets24.lean
```

全库核验请在仓库根目录运行 `lake env node tools/check-lean.mjs`。本轮的编译记录和各声明的依赖见 [Lean 日志](../../evidence/Verification-24.txt)。
