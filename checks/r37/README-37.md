# 复算第 37 轮

从仓库根目录执行 `python -B tools/replay.py 37`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r37/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[主文](../../papers/Research-37.md)　[码和补遗](../../papers/Sum-37.md)　[只含公开输入和接收程序的小包](Mini-37.zip)

## 只看一件怎么签

Python 3.11+ 标准库。已测 Python 3.12.16。不要用 -O。小包在解压根目录运行。以下各条命令独立执行，不会自动发请求或读取真件。

```text
python -B Ask37.py Shell37.json --left 2
python -B Ask37.py Shell37.json J1=1 --left 1
python -B Ask37.py Shell37.json J1=1 M4=5,X1=0,R=1 --left 0
python -B Ask37.py Shell37.json J1=1 M4=5,X1=0 --left 1
python -B Ask37.py Shell37.json M1=5,M4=-1
python -B Ask37.py Shell37.json X1=0 X2=2
python -B Ask37.py Shell37.json --drift 41/100
python -B Ask37.py Shell37.json --drift 0.4100000001
python -B Ask37.py Base37.json --left 3 --delay 1/4
```

依次应首问 J1、再问 M4/X1/R、直接通过、缺 R 时建议买 R、仅靠两项联合拒收、历史矛盾、最坏费 5、最坏费 8、原题含等待费 19/4。Shell 默认双带标定，--drift D 改用公共区间漂移，D 以 µm 计。使用精确十进制或有理数字符串。输入文件的参数与题型限主文给出的模板，程序不作通用外部数据校验。

- 每个空格隔开的历史参数代表已付的一批，批内用英文逗号列行动和答复。U 表示保护检查未确认。X2、Y2 输入重组成的完整两位整数 0–3，升级后的线上报文只传尾位。权前缀缓存分别对应 X、Y。F 的 6 位按 a、b、两位 X 档、两位 Y 档连接。
- --left 是未来批数上限，--serial 要求后续逐问，--delay 给每批定价，--budget 限未来总价。actions_paid 为已付动作费，previous_total 含已付等待，worst_new 含未来等待。low 与 high 统计联合回答行数。该数不能当成原件概率。
- ask 给出下一批，pass 与 reject 可定案。conflict 表示无来源支持当前前缀。budget_limit 与 round_limit 分别表示额度与批数受限。unproved 标记模板证明条件未通过，inseparable 仅用于已完整枚举且无分离树的菜单。invalid input 为无效命令。重复已问地址直接使用原回执。此命令不自动购买真实字段。

## 完整复验

从仓库根目录执行。脚本将代码、输入和旧表对照复制到独立临时目录，按顺序重新生成 14 个文件并与归档比对。发布目录不写入。全程不联网。除冻结文件比对和重建结果核验外，旧表只给码和审计，不供策略选择。

```text
python -B tools/replay.py 37
```

最后应出现 PASS 14 regenerated results compared。原记录见 [Replay37.txt](../../evidence/Replay37.txt)。所有公开输入与精确数在本目录。若要分项调试，可在本目录的副本按下表顺序用 python -B 加程序名运行。单独重跑各生成器会覆盖副本中同名派生文件。

| 文件 | 职责 |
|---|---|
| [Plan37.md](Plan37.md)、[Frozen37.zip](Frozen37.zip) | 首遍主策略、原输入和变体规则留档。SHA256 为 0ce1ec64fec8c5b75cdf1f761c8cb47a763af657ae64e6f8983894f7ac3fdb48。连续漂移追加解、首分歧下界和后续核验单列 |
| [Sum37.py](Sum37.py) | 重算前轮临界。Panel36、Sheet35 为旧输入，Sharp36 只作事后对照 |
| [Geometry37.py](Geometry37.py)、[Policy37.py](Policy37.py) | 原四区、双带标定受限题面，给出上下界树的候选，在线无需读树文件 |
| [Variants37.py](Variants37.py)、[Drift37.py](Drift37.py) | 变体、价格反例与追加的连续区间反演 |
| [Audit37.py](Audit37.py) | 不导入主求解器，重建回答行、验树并反驳更低价格 |
| [Meter37.py](Meter37.py) | 实际二进制计价、贪心基线与所有叶路径。以此文件的明确编码为准 |
| [CheckShell37.py](CheckShell37.py)、[Core37.py](Core37.py) | 不导入主求解器，直接用物理来源重放，再删减下界证据 |
| [FirstSplit37.py](FirstSplit37.py) | 计算事后证据和首次分歧下界 |
| [Receive37.py](Receive37.py) | 18 个接收端测试、独立报文解码、七行与形式化输入逐列核对 |

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 37 轮原始公理记录](../../evidence/Verification37.txt)。
