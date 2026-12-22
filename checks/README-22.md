# 理论第 22 轮复算

先读 [Research-22.md](../papers/Research-22.md)。本包只有公开几何题面、数学构造、离线回执及程序。接收端示例可只用 Line22.py、Decide22.py 和 LineCosts-22.csv，独立于 N15 反例。运行 Python 复算无需其他轮次压缩包。默认流程不访问网络。

## 运行

解压到空目录，进入含本文的目录，用 Python 3.11 或更新版本。已测试 CPython 3.12，标准库即可。不要用 -O，精确断言是证书检查的一部分。

```powershell
python -E -X utf8 -B Test22.py
```

程序将输入与脚本复制到空临时目录，**不复制结果表**，依次重新生成并比较 16 份 CSV / JSON 的 SHA-256，换行统一成 LF。成功时末行是 `PASS reproducible tables and certificates 16`。[实测日志](../evidence/Reproduction-22.txt)中十个进程合计约 106 秒，含精确分数运算、脚本启动和复核。与厂家求值、取数、传输及 token 费用无关。

只审核现成证书可运行

```powershell
python -E -X utf8 -B Audit22.py
python -E -X utf8 -B AuditCost22.py
```

第一项单独核验码格和权重、曲面分片与周期列、连续覆盖以及替代原件。第二项读取核与费用文件，复算分离阈值、排除更便宜的计划，另生成 [恰开 14 个极点的最优费](Fewest-22.csv)。单独运行生成类脚本会写同名 R22 结果，建议在解压副本内运行。

## 复核补充

在本目录运行 `python -E -X utf8 -B Review22.py`。全部写入均隔离在临时目录，见[复核记录](../evidence/Review-22.txt)。

- [分箱与路径](LineReplay22.py)用有理区间复核解析面上的 87 组端点和 90 行固定、自适应价格。回归测试包含 164.5 nm 恰落半格的合法输入。
- [点值重放](NetReplay22.py)直接读取公开数据，从结点向量重建基函数与每张齐次网，不导入原求值器。它重放 1,598 个原坏件和五问历史，另直接比较两对 wide 的 578 个理想三维向量。
- [新增构造](Strengthen22.py)生成[四组证书](Strengthened.json)，另对 1,064 个坏件运行同一套独立重放。它按控制点和单轴分开给出可证裕量，不优化最大裕量。
- [后续补证](../papers/Review-23.md)把两题的两种控制字段结果都推到 0.25 nm。见[第 23 轮复算](README-23.md)，其中 Cross23.py 从结点重建并核对两轮的全域证书。

## 一个只接收报告的判定示例

本例只支持正文第 7 节的有理面族。原有第 0 点报告已内置。输入依次为合同、裕量 nm、有序历史 JSON。每次补点或加位给出 [位置序号,层数,[原码 XYZ],[子格编号 XYZ]]。归一权重写 [4,层数,子格编号]。追加动作需要同时保留之前的回执。以下各条命令是分别运行的例子。

```powershell
python -E -X utf8 -B Decide22.py promise 1/10
python -E -X utf8 -B Decide22.py promise 1/10 '[[2,1,[0,294,3639],[1,0,0]]]'
python -E -X utf8 -B Decide22.py promise 1/10 '[[2,1,[0,294,3639],[1,0,1]]]'
python -E -X utf8 -B Decide22.py review 1/10 '[[2,1,[0,294,3639],[1,0,0]]]'
python -E -X utf8 -B Decide22.py review 1/10 '[[1,4,[0,335,4989],[8,15,3]]]'
```

预期依次为 ambiguous、pass、fail、need-more、review。矛盾与承诺冲突另见 [Decisions-22.json](Decisions-22.json)。initial_plan 只列原有第 0 点历史之后的最低价计划，动作是 [通道,深度]，仅对表内九个裕量返回。它不会自动给任意新历史重新求条件最优。s_interval 和 included 表示施加承诺前的原始相容区间、左右端是否包含。灰区内的复核不可代替两侧的必答义务。

## 输入、输出及核验边界

| 实现 | 用途及结果 |
|---|---|
| [Cases22.py](Cases22.py) | 离线读取两份 N15 输入，重建物理量、基矩阵和覆盖。META 仅为指定旧对和已知见证，不用于在线选点 |
| [Precision22.py](Precision22.py) 与 [PairCost22.py](PairCost22.py) | [两对源件](Regression-22.json)、[逐地址整数比较](Original-22.csv)、[首次分离](Channels-22.csv)、[曲线](Precision-22.csv)、[指定对费用](PairCost-22.csv)。replaced 列为首次，后续档不一定仍分开 |
| [Kernel22.py](Kernel22.py) 与 [Outside22.py](Outside22.py) | [新异判件压缩证书](Kernel-22.json)、[假设接口的外部地址与模拟回执](Outside-22.json)。一个候选由物理行、保持不动列、轴、步长及公共锚点重建 |
| [Cost22.py](Cost22.py) 与 [AuditCost22.py](AuditCost22.py) | [阈值矩阵](Slots-22.csv)、[各行计划](SlotCosts-22.json)、[位数范围](BitRange-22.csv)。空阈值表示该字段不变。Fewest 表内每个五元组依次为行成本、第一列、深度、第二列、深度 |
| [Finite22.py](Finite22.py) | [插值常数](Interpolation-22.json)、[全族充分预算](Finite-22.csv)。精确有理数决定是否达标，显示用的小数未用于分支 |
| [Line22.py](Line22.py) 与 [Decide22.py](Decide22.py) | [新面与代数端点分组](Line-22.json)、[两种合同逐档最低价格](LineCosts-22.csv)。空价格为该菜单无解。masks 的通道 0 到 3 为测点，4 为权重，位 1 表示下端与临界点分离，位 2 表示临界点与上端分离 |
| [Audit22.py](Audit22.py) | 独立重建覆盖与核。预期为 1598 个新坏端、420 个叶块、578 个直接零差检验。核价预期为 90 行方案、30324 个字段阈值、140 个最优值 |

回归数据沿用 Public-20、Extra-21、Ledger-21，复用 Audit20、Exact20、Opposite20、Check21、Replay21 和导入依赖的 Witness-20、Receipts-20。旧模块仅作库，运行它们各自的主程序需要相应旧轮完整附件。默认复核直接使用本地精确编码、分片与重放逻辑。制作时另以原公开协议实现核过第 3 节四个来源、每组新锚点及最低见证端、扩展地址归属和模拟回执，和指定的 578 行地址及 52 行层数数据交叉对账。该额外适配器需原公开工程，便携流程不依赖它。没有调用新实测，也不把给定反例的坐标作为在线选择器输入。

## Lean

在仓库根目录运行 `lake env node tools/check-lean.mjs`，使用锁定的 Lean 4.24.0 和 Mathlib 核验[证明源码](../proofs/)。本轮原始证明见 [Cut22](../proofs/Cut22.lean)，依赖 [Ray21](../proofs/Ray21.lean)。[核验记录](../evidence/Verification-22.txt)列有源码哈希和公理清单。六条新定理涉及判别条件与计数，未形式化具体样条、码字、全域极值或全部 Python 计算。

复核增加 [Bridge22](../proofs/Bridge22.lean) 的五条引理，涵盖复核区间严格上侧、双侧条件以及良基确定性查询树上沿中心路径的区分、分组、切界。见[公理清单](../evidence/axioms.jsonl)。
