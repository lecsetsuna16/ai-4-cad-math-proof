# 第 26 轮复算说明

从仓库根目录可运行 `python -B tools/replay.py 26`。下文的 Python 命令从 `checks/r26/` 的副本执行。

[主文](../../papers/Research-26.md) · [第 25 轮指定图补遗](../../papers/Addendum-25-in-26.md) · [一次完整复算记录](../../evidence/Reproduction-26.txt)

## 快速入口

复制本目录至独立位置，Python 3.11 或以上，无第三方 Python 依赖。实测 Python 3.12.16。不要禁用断言。

~~~powershell
python -E -B -X utf8 Test26.py --short
python -E -B -X utf8 Test26.py
~~~

两条命令均在新建的临时副本中复算。短版生成方案、算术界、反例、正权网和事后证明。完整版还重建全部轨迹、三片图检查、随题候选与费用，比较重建文件与封存结果的内容散列。文本按 LF 规范化，压缩数据比较解压内容。Lean 另行验证。

## 给自己的读数接收端

~~~powershell
python -E -B -X utf8 Policy26.py Packets-26.json
~~~

[示例包](Packets-26.json)中每个对象有名称 name、内部位数 bits，及按 [i,j,[X,Y,Z]] 记录的 packet。地址是整数索引，回复是三个 nm 整数。review 用 p=12，promise 用 p=11，mesh 用 p=12。bits 为 0 表示精确位置，标量图另有 30、32 位，网格另有 32 位。程序用闭格上界给充分判断。包须来自同一件合法真源。保守外包不能识别所有非法包，接收方不能把 need-more 当作拒收或通行。

要按前缀选新点，导入 [Maps26.py](Maps26.py) 和 [Policy26.py](Policy26.py)。以下示例只重放第一条完整轨迹，复用代码时把 read 换成仪器接口即可。

~~~python
import gzip, json
from Maps26 import design
from Policy26 import probe, answer_box
with gzip.open("Receipts-26.json.gz", "rt", encoding="utf8") as f:
    sample = json.load(f)[0]
chart = design(sample["name"])
paid = iter(sample["log"])
def read(i, j):
    turn, u, v, xyz = next(paid)
    assert (u, v) == (i, j)
    return xyz
label, history = probe(chart, read)
print(label, len(history), answer_box(chart, sample["bits"], history, True)[:2])
~~~

选择器收到的只有已锁定的图和当前读取接口。[Protocol26.py](Protocol26.py)也重演每一条历史，并检验同步和显式传输的二进制长度。供货端可由 chart.uv(i,j,bits) 取得物理位置，程序没有连接实际设备。线上不得访问后续回执或 [Truth-26.json](Truth-26.json)。

## 分项检查

| 入口 | 作用 |
|---|---|
| [Design26.py](Design26.py) | 从每轴容量界与保护宽度出发试算 [Plans-26.json](Plans-26.json)。两份标量工单的 p、问数和对应下界在此核对 |
| [Bounds26.py](Bounds26.py) | 逐项核对放大界、导数、有限浮动条带、搜索容量与旧图的 32 位补偿精度 |
| [Compile26.py](Compile26.py) | 生成 [Nets-26.json](Nets-26.json)。控制量按 u 主序、v 次序，四通道为 D、DU、DV、DUV。以共同倍数转成非负整数。真源 x,y 不在该网中 |
| [Run26.py](Run26.py) | 离线仿真器与有价的真源回调，重建 [回执](Receipts-26.json.gz)、[真值](Truth-26.json)、[简包](Packets-26.json)、[新旧结果](Results-26.csv)和[基线](Baselines-26.csv) |
| [Compare26.py](Compare26.py) | 原三片图双搜索、互补搜索和放宽外部位数后的物理网格搜索 |
| [Cert26.py](Cert26.py) | 标准库独立计算四通道恒等式和全部主回执。它不导入其他项目文件。控制网通过有上限的已知次数和完整张量配点核对 |
| [Obstacles26.py](Obstacles26.py) | 独立复核图表失败、物理位深和旧 13 位全菜单。[反例参数](Obstacles-26.json)含精确数值 |
| [Prices26.py](Prices26.py) | [最短证据实例](ProofCost-26.json)、[协议价格](Costs-26.csv)与[摊销](Amortise-26.csv)。cold 估算只计给定的两个模块，另有版本头。未计 Python 运行环境 |
| [Addendum26.py](Addendum26.py)、[Candidate26.py](Candidate26.py) | 提供的独立合成检查脚本改名副本，分别核验原 13 位证据及 [858 次候选回放](Candidate26.json)。本轮新证明和接收器不调用它们 |

单独运行生成器会重写解压副本的同名结果。完整验证建议优先用 Test26.py。表内精度的充足性、最佳深度及叶数下界见正文手证。测量回执和已知历史是合成演示，不把成功次数解释为概率。

## 形式验证

[Signs26.lean](../../proofs/Signs26.lean) 用 Lean 4.24.0 与 mathlib v4.24.0，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。在已构建该版 mathlib 的项目根目录放入文件后运行

~~~text
lake env lean -DwarningAsError=true proofs/Signs26.lean
~~~

全库核验请在仓库根目录运行 `lake env node tools/check-lean.mjs`。本轮的编译记录和各声明的依赖见 [Lean 日志](../../evidence/Verification-26.txt)。
