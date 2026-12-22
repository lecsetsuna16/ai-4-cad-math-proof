# 第 20 轮复算包

先读 [Research-20.md](../papers/Research-20.md)。N 系列为 20 张公开开发面。本文的金额字段以指定 Qwen token 数计，不折算货币。包内包含每条工单已冻结的公开输入、实测回执和专门隔离的离线反例。

## 1　只用 Python 标准库审核数学证据

解压到空目录并进入该目录。测试环境为 Python 3.12.16。请勿以 -O 关闭断言。

```powershell
python -B Audit20.py
python -B Opposite20.py
python -B Lower20.py
python -B Ring20.py
```

- [Audit20.py](Audit20.py) 不导入接收器、优化器或选点器。用 [Certificate-20.json](Certificate-20.json) 和公开题面检查结点抽取、编码、外裁条件、区域覆盖和逐项证书。预期输出三份上界 49987、4998、4995 nm。第一份覆盖 N09 的两个周期片，后两份分别给 N01 的 B 和 C。证书只存最终叶；路径中 0 表示下半，1 表示上半，先 u 再 v 交替。每条 [系数号,乘子清单] 中，系数按行展开，乘子以 65536 为分母，历史索引从零计。没有列出的系数用零乘子。
- [Opposite20.py](Opposite20.py) 读取离线 Witness，检查 3 个工单的真实源网全母面上界、N01 删问反例和同一处严格分界、N15 旧例与新增四权重反例。按公开码复算半格竞争、最近偶数及同码声明。记录中的原始单点反例地址来自已用原协议验过的回归。检查器没有重写任意修剪环的归属内核。
- [Lower20.py](Lower20.py) 复核 13 条进一步的异判证据。AC=12 表示同一对源件同时通过两套历史，A=1 和 C=1 是同一工单的两份不同反例。
- [Ring20.py](Ring20.py) 给出独立合成内环算例，上界 4706 nm。它不属于开发面账单。

## 2　复现实际决定和传输

本部分另需 NumPy，验证版本 2.3.5。请在副本中操作，下面的命令会重写统计结果。计时字段随机器变化，价格、证明状态和已用次数应保持一致。

```powershell
$env:OPENBLAS_NUM_THREADS='1'
python -B Bench20.py
python -B Emit20.py
python -B Reasons20.py
python -B Fees20.py
python -B Audit20.py
```

四问档 A、Z、B、C 的增量分别为 304111、297543、295991、296075。三份新增证书的双倍次数系数数目为 3360、125、125。决策单独执行时只读 Public 和已给回执。例如

```powershell
$h='5485b1b589aea9def98a660e22e11539635ffd55cee2ac2b80c57ce91d8b448e'
python -B Receiver20.py $h
python -B Receiver20.py $h '[[21416,5347],[-1381,-807,1234]]'
python -B Receiver20.py $h '[[21416,5347],[-1381,-807,1234]]' '[[21416,60184],[-1381,-808,-1233]]'
```

默认输出 C 的下一问，也允许传入 B 采得的地址和回执。手输回执没有真实来源保证，因此控制台只给 conditional-pass、conditional-fail、open、conflict 或不支持。条件放行需要另有同源存在性保证。历史任意编造时，非空外包络不足以证明真实可行。程序只接受冻结题面中有合法性依据的地址。未提供通用 CAD 阅读器。

- Public-20.json.gz 仅有 G、W、T、随包 D、原初筛、公共分片和公开地址。选择和检查模块为 Select20、Blind20、Gate20、Transfer20、Joint20、Receiver20。
- Receipts-20.json.gz 给两个方案逐条实际回执与诊断地址。A 是原顺序，C 是新顺序。Bench20 按顺序再生成策略，逐项比对地址才喂入该回执。预筛和条件证书会截短实际付费前缀。它不能给任意重排的问题虚构回执。
- Invoice-20.json.gz、Witness-20.json.gz、Obstacles-20.json.gz 是离线评测数据。真值、反例及核算字段不进入选点器。Log-20.json.gz 保存逐步状态和未证块。Jobs-20.csv 有 120×4×4 行，Reasons-20.csv 对 60 个初筛未决题单列最后原因。所有 .gz 都可用 gzip.open(路径,'rt',encoding='utf8') 与 json.load 读取。
- 复现单回执转移消融，在新的解压副本中设置环境变量 ROUND20_SINGLE=yes 后运行 Bench20.py，并与 Single-20.json 对照。主要结果要求不设置该变量。该消融仍用全部回执的必要权重约束，只限制每个系数可用的转移数。与主文式 (4) 区分。
- 新地址计费可把官方 tokenizer.json 路径作为 Fees20.py 的第一个参数。它先校验 SHA-256，再核对本帧语言的每种词元。若另有原独立复核包，第二个参数给 Review19-cost.json 与 Review19-jobs.csv 所在目录。未给参数时只用已验证的帧长度规则。

## 3　可选的原始面板重取

主包已能独立审核结果。以下可选的来源重建需要另备上游 mathcad 工程、评测侧材料及 N 系列面板，均未随仓库发布，不能用其他面板代替。所有脚本从本包目录运行，参数以只读路径传入，在本包目录写结果。请使用 Python -B。未打包其他项目源码和工具链。

```powershell
python -B Export20.py $mathcad
python -B Evaluate20.py $mathcad
python -B Worlds20.py $mathcad $review
python -B Bench20.py
python -B Obstacles20.py $mathcad
python -B Reasons20.py
python -B Emit20.py
```

Export20 只读公开题面和声明，重算 24+36 道预筛。Evaluate20 为隔离的源端，原服务只回应给定地址。冻结轨迹后再接入计费和真值。Worlds20 的第二参数是已有 Review19-witness.json 所在目录，它从原面重编码全部目标反例。Obstacles20 是事后反例搜索，不能参与决策。浮点只提案，分数检验决定证据是否成立。不同 BLAS 的候选可能不同，出包所用实际反例已冻结。

## 4　Lean 复核

在仓库根目录运行 `lake env node tools/check-lean.mjs`，使用锁定的 Lean 4.24.0 和 Mathlib 核验[证明源码](../proofs/)。历史日志见 [Verification-20.txt](../evidence/Verification-20.txt)。没有使用 PVS 或 Lean 代替具体曲面上逐条数值证据的复算。
