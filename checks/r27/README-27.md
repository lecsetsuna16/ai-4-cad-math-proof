# 第 27 轮复算

从仓库根目录可运行 `python -B tools/replay.py 27`。下文的 Python 命令从 `checks/r27/` 的副本执行。

[中文论文](../../papers/Research-27.md) · [一次完整检查日志](../../evidence/Reproduction-27.txt) · [示例路径与两条最小包](Example-27.json)

## 运行

在本目录的副本中运行。实测 Python 3.12.16，要求 3.11+，仅用标准库，不能关闭断言。

~~~powershell
python -E -B -X utf8 Test27.py --short
python -E -B -X utf8 Test27.py
~~~

短版核对数学常数、已保存的接收包与额外边界。完整版另在临时副本中逐项重建两套随题基线、筛选模板、采集、重验、成本与反例，比较生成内容的散列。忽略文本换行差异和 gzip 容器头。下面各生成脚本若单独运行会重建同名输出，请使用独立副本。搜索首遍曾遇到 p=18 的相邻定位格断言，已改成排除这类候选并单列数量。独立复验初次有分数序列化及 gzip 导入问题，现已修正。

## 最小接收端

只需 [Joint27.py](Joint27.py)、[Plans-27.json](Plans-27.json) 与 [Packets-27.json](Packets-27.json)。执行下列命令，不读取真值或未付费历史。

~~~powershell
python -E -B -X utf8 Joint27.py Packets-27.json
~~~

输入 JSON 数组，每项含 plan 和 packet。plan 为 A 或从 Plans-27.json 选定的单图编号（如 17-10000）。packet 的每条是 [i,j,[X,Y,Z]]。索引分母与物理定位位深由图规定。接收器只接受图的规定采集带地址。A 返回任务平方区间，B 返回 nm 区间。输出为已由外包证明的合法决策集合，可能有多个。冲突与未证成均不放行。此处依赖真实、同源的回执保证。

从头重演第一条 18 问路径，下例没有读取标签或真值。

~~~python
from pathlib import Path
from json import loads
from Wire27 import receive
sample = loads(Path("Example-27.json").read_text(encoding="utf-8"))[0]
header = bytes.fromhex(sample["header_hex"])
decision, log, packet = receive(header, sample["sync"], True)
print(decision, len(log), packet)
~~~

自有测量端可用以下接口。P=Probe27.fetch("15-10000") 获取事先选定的一张图，Probe27.address(P,i,j) 返回定位后的物理参数分数对。Probe27.ask_B(P,read) 每次只调用 read(i,j) 取得实际整数列表。A 用 Project27.ask_A(read) 和 Project27.uv(i,j)。保持完整物理配准和有效资格。不得在一次采集中切换图。程序没有连接物理设备。

## 数据流

| 文件 | 内容 |
|---|---|
| [Public-27.json](Public-27.json)、[Atlas27.py](Atlas27.py) | 仅公开先验与有限候选。试探曲线的行跨度，搜索半格、参数范围、偏移排列、保护宽度和伸缩上限。只支持已列响应族 |
| [Search-27.csv](Search-27.csv)、[Plans-27.json](Plans-27.json) | 每个深度的筛选计数与可核对分数。两项伸缩预算共享同一批候选，不能重复加总 |
| [Probe27.py](Probe27.py)、[Project27.py](Project27.py) | 在线 B 与 A。两者都没有导入仿真真源、后续回答、评测标签或原反例 |
| [Bench27.py](Bench27.py) | 离线仿真和独立压力组。保存 [隐藏来源](Truth-27.json)、[完整回执](History-27.json.gz)、[分项结果](Cases-27.csv) 与无标签短包。holdout 是额外构造的边界检查，不是盲测集 |
| [Audit27.py](Audit27.py) | 另一条计算路线重算控制方向、物理位置、实际取整、全部短包的闭格外界及其子集，结果在 [Intervals-27.csv](Intervals-27.csv)。对 A 用平面交点与垂足，对 B 用整数三平面交点 |
| [Wire27.py](Wire27.py) | 编解码 32 字节头及完整、同步两种位流。B 全部路径同步重放，两份例子双协议重放，A 抽三条显式重放。输出 [费用](Cost-27.csv)、[示例](Example-27.json)与[参数不唯一的完整同答对](Unseen-27.json) |
| [Extra27.py](Extra27.py) | 核对拼缝、代表地址、逆与换裁边的负对照。[Trim-27.json](Trim-27.json)保留混同轨迹 |
| [Theory27.py](Theory27.py) | 有序族计数、几何不等式、216 个多线性行组合。小伸缩存在性构造只复核常数，不会生成十亿位的行表 |
| [R27_mixed.py](R27_mixed.py)、[R27_polygon_check.py](R27_polygon_check.py) | 随题 A 构造和独立检查，生成 R27_mixed.json。包含仿真答案，不供选图使用 |
| [R27_single.py](R27_single.py)、[R27_single_check.py](R27_single_check.py) | 随题 B 三带比较构造和独立检查，生成 R27_single.json。两种 V 带，三次比较，不供新选择器读取 |

完整方案与数据仅为公开或合成材料。单点可行不能外推全域。价格为指定定长协议，JSON 文件大小、token 及仪器成本不作互换。

## Lean

以下 Lean 命令从仓库根目录执行。

[Coupled27.lean](../../proofs/Coupled27.lean) 用 Lean 4.24.0 与 mathlib v4.24.0，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。在已构建相同 mathlib 的项目根目录复制该文件后执行

~~~text
lake env lean -DwarningAsError=true proofs/Coupled27.lean
~~~

全库核验请在仓库根目录运行 `lake env node tools/check-lean.mjs`。本轮的编译记录和各声明的依赖见 [Lean 日志](../../evidence/Verification-27.txt)。
