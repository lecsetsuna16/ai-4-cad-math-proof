# 第 25 轮复算

从仓库根目录可运行 `python -B tools/replay.py 25`。下文的 Python 命令从 `checks/r24-25/` 的副本执行。

以 Python 3.12.16 完成。主验证仅需 Python 3.11+ 标准库。运行时请保留断言。原第 24 轮文件为依赖副本。所有长度用 nm，另行标明者除外。

## 最短入口

~~~powershell
python -E -B -X utf8 Pair25.py
python -E -B -X utf8 Audit25.py
python -E -B -X utf8 Cross25.py
~~~

第一条只给两包各两条已认证回执、免费精确权重与历史。应得到 5000.041912813、50001.864733840 nm 的拒收下界。不会载入真实原件、其他付费回执或以前的判定结果。程序使用 [Pair-25.json](Pair-25.json)、[Free-25.json.gz](Free-25.json.gz)、[Frames-24.json](Frames-24.json) 和 [Pair25.py](Pair25.py)、[Reject25.py](Reject25.py)、[Pilot24.py](Pilot24.py)、[Grid24.py](Grid24.py)。这七个文件即可单独放在新目录做该项核验。

第二条复核二次场 p=13 全网反例、p=14 临界界、换参几何和 216 条轨迹。第三条从另一路系数计算，证明两个旧池内都不能只发一条，且各自允许池外一个新地址就有拒收证据。第三条需要随包的历史依赖，可能用时约一分钟。

## 一键复验

~~~powershell
python -E -B -X utf8 Test25.py --short
python -E -B -X utf8 Test25.py
~~~

短版复核两条联合证明、合成试验与较大的 LP 建议包。完整版还会在临时副本重建旧池证据、连续上界、N15 重放、六组合成任务、给定的八条删减包及投影基线。输出重新生成后比较内容散列，忽略文本换行和 gzip 容器头。全量通常数分钟。[一次实测日志](../../evidence/Reproduction-25.txt)的 “FAIL certified” 是判为超差的两件原件。验证失败会抛出异常。另行复核第 24 轮基础命题可运行 `python -E -B -X utf8 Test24.py --short`。第 24 轮的原始说明、数据、证书与所需早期脚本随包保留。

## 文件与隔离

| 入口 | 输入、输出和用途 |
|---|---|
| [Research-25.md](../../papers/Research-25.md) | 中文导读、假设、证明和结果表 |
| [Receiver25.py](Receiver25.py) | `python -E -B -X utf8 Receiver25.py Questions-25.json`。文件为题目数组，每题含 kind、p、mode、gamma 和 records。每条记录为 [i,j,[X,Y,Z]]，分母为 $2^p$，回复为整数。mixed 仅支持正文指定的采集线 |
| [Select25.py](Select25.py) | `collect(kind,p,b,oracle)` 使用可见信息及按需回调，返回实际去重记录和轮数。oracle(i,j) 必须按同一真源返回三轴整数。main 是评测器，写出 [Questions-25.json](Questions-25.json)、[Truth-25.json](Truth-25.json) 与 [Synthetic-25.csv](Synthetic-25.csv)。额外类型 rechart 用二次场选址与分片坐标接收 |
| [Uniform25.py](Uniform25.py) | 复算两组 31 节点插值、跨线逆的向外围栏、导数与充分深度。[Constants-25.json](Constants-25.json) 中的分数保留精确值。继承的纵线界见 [Bound24.py](Bound24.py) |
| [Plan25.py](Plan25.py) | 真权和旧网格给定后的采集与反算。按未见回执的前缀逐层决定下一步，无真源导入。候选线整数表固定，不按文件名或真实标签选点 |
| [ReplayN25.py](ReplayN25.py) | 只收免费历史。逐条匹配策略实际请求，拒绝不等或多余的后续回执。[TraceN-25.json.gz](TraceN-25.json.gz) 中另存的结果只用于策略结束后的对账 |
| [RunN25.py](RunN25.py) | 离线评测，向 [Lab24.py](Lab24.py) 的来源服务付费取数。写出完整轨迹和逐题成本。[Realised-25.csv](Realised-25.csv) 中 variable_by_schedule_bits 是逐点实际最小公共深度乘二之和，未付变长长度描述；正文使用固定深度计费 |
| [Pool25.py](Pool25.py) | 离线读既有回执池、构造相反完整源、提取两个最短包。另行搜索池外单问仅供离线证明。[Cross25.py](Cross25.py) 不导入这个构造器、Lab24、Pilot24 或 Verdict24 |
| [Reject25.py](Reject25.py) | 验证 [Reject-25.json](Reject-25.json) 的 40、41 条中间证书，接收端只用标准库。可选 [Extract25.py](Extract25.py) 在安装 NumPy 与 SciPy 的副本中用 HiGHS 重新提议 LP 基行及生成免费输入。数值版本不同可给不同基，不能替代有理验签 |
| [R25_grid.py](R25_grid.py)、[R25_packets.py](R25_packets.py) | 随题提供的合成与删减复核程序副本，用作对照。前者直接运行，后者传入本目录 `.`。输出 [网格基线](R25_grid.json)、[16 位包](R25_packet_local.json)、[174 位包](R25_packet_174.json)。重放借用前轮验收程序 |

默认选测禁止提前查看真值。合成题单独读取的一例写法如下。

~~~python
from Receiver25 import receive
from fractions import Fraction
ans = receive("pow2", 14, [[8192, 8192, [2, 0, 2]]], "review", Fraction(1, 10**7))
print(ans)
~~~

这里仅有一条合法读数，返回 need-more。读完整的测量数组即可按相同函数重判。提交单点、理想真值和量化回执是三种不同操作。

## Lean

以下 Lean 命令从仓库根目录执行。

[Addresses25.lean](../../proofs/Addresses25.lean) 独立于 Python 与其他轮次的 Lean。用 Lean 4.24.0 和 mathlib v4.24.0，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。在仓库根目录执行

~~~text
lake env lean -DwarningAsError=true proofs/Addresses25.lean
~~~

全库核验请在仓库根目录运行 `lake env node tools/check-lean.mjs`。本轮的编译记录和各声明的依赖见 [Lean 日志](../../evidence/Verification-25.txt)。

## 计费与可信边界

演示给接收方的免费精确数据可以很大。本文只计规定接口上的新增询问和固定载荷，JSON 文件大小、运行时内存、精确分数长度、协议认证、离线搜索和 token 不互换。离线证据假定同源可信回执。脚本如需单独运行会重建同名本轮结果，建议使用解压副本。一键复核会自行建立临时副本。
