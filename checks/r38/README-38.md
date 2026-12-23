# 第 38 轮复算

从仓库根目录执行 `python -B tools/replay.py 38`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r38/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[研究稿](../../papers/Research-38.md)　[漂移补遗](../../papers/Drift-38.md)　[最小可运行包](Mini-38.zip)

查阅[先行工作](../../papers/Prior-art-38.zh.md)和[整体预算补充稿](../../papers/Global-38.zh.md)。从仓库根目录另行运行 `python -B checks/r38/Check-R38-Global.py`，检查 72 行和 222 行的删行例子及小表上界。这份补充不在原始 13 份复算输出内，也没有 Lean 证明。

## 一分钟重放

需要 Python 3.11 或更新版本的标准库，已测 3.12.16。打开断言，不要用 -O。解压小包后在其根目录运行，仓库内请进入 `checks/r38/`。

```text
python -B Play38.py Example38.json --tree
python -B Play38.py Example38.json 1
python -B Play38.py Example38.json 1 1
python -B Play38.py Example38.json 1 1 5
python -B Play38.py Example38.json 1 1 1
python -B Play38.py Example38.json 1 2
python -B Play38.py bands 1
python -B Play38.py high --budget 7
```

前三条应分别安排 A、B、C。接下来依次拒收、签过、报告冲突。bands 展示双带标定模型第一条回答为 1 后的下一问，high 报整体预算不足。--budget 对全局最坏路径计价。每个位置参数表示已经取得的上一问回复，按程序建议顺序重放。U 表示带保护的测高未确认。若改动顺序，应从新历史重建相容集和已付前缀，不能把另一棵树的相同字符串当成同一历史。

[九行题面](Example38.json) 仅含所有可能回答、标签及行动费。未给真实行身份。读者可替换成任意小型静态、正整数独立行动价的 JSON 表，行动名互异，首字母不取 X 或 Y，答复用整数或 U，reject 取 0/1。重复同答且相反标签的行必须保留。内置模型另有权重前缀缓存。仅在公开模型完整时，表上策略才保证覆盖所有物理件。最小包只以 Play38.py 为入口，其他文件作为依赖。

## 完整复验

从仓库根目录运行。脚本写入独立临时目录，不改发布结果、不需联网。第二条比对 13 份数学输出，包含独立重建、各预算反证和全部上界树重放。时间和内存不要求逐次相等。

```text
python -B tools/replay.py 38 --quick
python -B tools/replay.py 38
```

已归档 [实际日志](../../evidence/Replay38.txt)。若在副本内分项复核，进入本轮目录后可以用下列入口。

| 入口 | 内容 |
|---|---|
| [Plan38.md](Plan38.md)、[Table38.py](Table38.py) | 冻结变体和公开模型。base、bands、low、mid、high、pure、maj4–7、V1–5 共 15 题 |
| [Drift38.py](Drift38.py)、[Tight38.py](Tight38.py) | 漂移阈值、七件与十三件，锐界曲面和任意位置资格 |
| [Leaves38.py](Leaves38.py) | 精确完整叶和分歧阻碍。[删除证据](Elimination38.json) 每项依次为测试掩码、代表行、删除轮、外部阻碍行 |
| [Demand38.py](Demand38.py)、[Reduce38.py](Reduce38.py) | 掩码按需构造、日志依赖回溯。[精简证据](Local38.json) 针对极大可买集合 |
| [Cuts38.py](Cuts38.py)、[Search38.py](Search38.py) | 按失败组改选、按子状态反证。Pilot38.py 是未优化试作，单独执行较慢，不进入正式复验 |
| [Price38.py](Price38.py)、[Play38.py](Play38.py) | 只求最小动作费，独立接收端 |
| [Verify38.py](Verify38.py) | 不导入求解器，重建世界和测试，核验下界有向图、局部记录、全局冲突及所有正树。可直接读取已给的结果单独运行 |
| [Scope38.py](Scope38.py)、[Stress38.py](Stress38.py) | 固定前瞻、终止叶删减风险、同答冲突、应用签名的逻辑核验、随机小表与朴素递推对账 |
| [Bench38.py](Bench38.py)、[Measure38.py](Measure38.py) | 预算对照、带生成和复核的计时 |

## 数字与计费

[完整价格探测表](Bench38.csv) 里 R37、new-unpriced 的预算 0 是该行未向程序提供测试预算的占位，R37pair 以实际价为扫描上限。其余探测已给目标预算。NO 为预算被排除，YES 有可执行树，OPEN 为仍未证明，LOWER 是下界值，EXACT 是最小费用。leaves 为显式构造数。states 对回填指主问题调用，对策略树指混合状态展开。actions 为实际试选，不含列预检查。最大内存是单次 Python 分配峰值，不包括工具链、物理设备或系统进程。

计时建议在本轮目录的独立副本中进行。以下会更新副本中的本机计时记录，最后建议再运行 Verify38.py。

```text
python -B Bench38.py --time
python -B Price38.py --time
python -B Measure38.py
python -B Verify38.py
```

原始 [动作费专用求解器对照](Price38.csv) 和 [反证生成与核验](Measure38.csv) 分表记录。OPEN 的验算时间 0 表示无拒绝证据可验。计时含公开表生成，重放、一次性加载与计时方法见代码。几何方案的单位、价格表和同源要求见两篇正文。没有使用留出标签作为程序输入。

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 38 轮原始公理记录](../../evidence/Verification38.txt)。
