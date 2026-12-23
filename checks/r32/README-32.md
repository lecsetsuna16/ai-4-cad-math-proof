# 第 32 轮复算

从仓库根目录执行 `python -B tools/replay.py 32`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r32/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[主文](../../papers/Research-32.md) · [原始记录](../../evidence/Run32.txt) · [Lean 编译和公理日志](../../evidence/Verification32.txt)

只需 Python 3.11+ 标准库，本轮用 3.12.16。请启用断言，勿加 -O。复算时无需联网或下载其他项目。全量测试在临时子目录生成，当前目录需可写。

## 快速入口

~~~text
python -E -B ../../tools/replay.py 32 --quick
python -E -B Receive32.py 0
python -E -B Receive32.py 0 3
python -E -B Receive32.py 0 3 1
python -E -B Receive32.py 1 2 2 2
python -E -B ../../tools/replay.py 32
~~~

接收命令中首个参数是合同 0 硬承诺、1 严格复核。后面只填已返回的整微米有符号码。无历史时输出第一处请求，已有历史时输出下一问或决定。以上第三次调用通过，最后一条接收示例复核。在线读取 [Packet32.json](Packet32.json)，两条二进制字符串保留前导零。只对已验证协议和真实合法回复负责。未知资格、伪造报文、越界误差禁止直接交给该简化决策树。需要判定一串数值记录是否真的相容时调用 Audit32.status。

短测试核校首遍散列、解码、旧题回归与接收器。全量测试先只复制三份算法和六条公开输入做冷启动，再生成原控制网、穷举、构造与重验。桌面单次约 40 秒，机器负载会影响时间。末行应为 PASS full independent verification。Python 只比对 Lean 文件散列，编译另做。

## 最小输入输出

- [Dev32.json](Dev32.json) 为公开解析模板和两份合同，[Net32.json](Net32.json) 为共享控制网。几何及支持的输入范围详见论文 §3。仅适用于这套域与单调性，G、H、s、t 不接受任意 CAD 数据。参数 s、D、T、gamma、limit 按 µm，rho_um 与 reserve_um 按 µm，eta_nm 按 nm，两个归一坐标每单位 100 mm。外部双分区短地址 p 与最终物理档 b 不同。
- [Interface32.json](Interface32.json) 保存四类前缀状态与单侧资格反例。可调用下例从现有读数恢复每个相容类别的**一份完整**来源。返回键 0、1、2、3 顺次为必过、可过可复核、可拒可复核、必拒。硬承诺仅保留 0、3。无键表示矛盾。此函数的输入位置必须预先检查物理网、资格和误差，限不跨峰线的本族测点。
- [Mirror32.json](Mirror32.json) 只给公开重签起点和预算，[Orders32.json](Orders32.json) 是各策略可读顺序，[MirrorResults32.json](MirrorResults32.json) 为隔离评测输出。新任务在没有整盒资格保证时不能用 J=0 推断剪外。

~~~python
from fractions import Fraction as F
from Audit32 import read, status, legal
d = read("Dev32.json")[0]
p = (F(3,8), F(1,8))
q = (F(15,8), F(1,8))
assert legal(d,*p) and legal(d,*q)
print(status(d, [(p,3)]))
print(status(d, [(p,3),(q,1)]))
~~~

## 各步骤

请在副本中单独运行生成器，避免改写同名结果。Test32.py 列出了准确顺序和参数。主要入口如下。

| 脚本 | 产物与职责 |
|---|---|
| [Precision32.py](Precision32.py) | 不用旧求解器重建 0.3 nm 的回归和原表误差 |
| [Design32.py](Design32.py) Dev32.json Results32.json | 用端点干扰区间搜索异栏两处。review 若无点对还须运行 Cover32，不得据此称整题无解 |
| [Cover32.py](Cover32.py)、[Tree32.py](Tree32.py) | 干扰区域覆盖、加回未覆盖位置、按前缀构造策略。三处以上的候选界仅作充分检验 |
| [Depth32.py](Depth32.py)、[Ladder32.py](Ladder32.py)、[Sharp32.py](Sharp32.py)、[Trade32.py](Trade32.py) | 复核合同有限下界、1 pm 夹逼、精确半格与整网对抗表、定位误差对照 |
| [Map32.py](Map32.py)、[Repair32.py](Repair32.py) | 无翻转地标插入，主例、旧 9 位短图。后者只读带旧模型参数的 Legacy32.json |
| [Geometry32.py](Geometry32.py)、[Receive32.py](Receive32.py) --make | 生成真实控制网、图和策略的可部署比特串 |
| [Wire32.py](Wire32.py)、[Audit32.py](Audit32.py) | 不导入选点器，按头重建地图、复验落点、开闭条带联合消元、完整下界和临界码。详见 [Actual32](Actual32.json) |
| [Replay32.py](Replay32.py)、[Interface32.py](Interface32.py) | 独立张量求值、接收器回放、冻结对照和接口边界。另用 Price32.py 出 [费用表](Price32.csv) |
| [Order32.py](Order32.py)、[MirrorEval32.py](MirrorEval32.py) | 先形成顺序，再用不可见裁剪检查整盒资格 |

冻结仅覆盖 [Protocol32](Protocol32.md) 登记的硬合同排名对照。Freeze32.zip 的 SHA256 为 e0a3206b6889a3409574579b345413de93917abe9aef21d46e0d64384efe220d。Cold32.zip 为 605bdbcd4e408118c14bcfe078caa1de386e531f24610950088e827247a9d26d。冷目录仅含 Design32.py、Trial32.py、Map32.py 和 Cases32.json，然后输出 First32.json。可直接执行以下命令，输出须与该首遍一致。

~~~text
python -E -B Trial32.py Cases32.json another.json
~~~

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 32 轮原始公理记录](../../evidence/Verification32.txt)。
