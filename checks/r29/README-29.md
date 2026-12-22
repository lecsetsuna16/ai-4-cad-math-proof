# 第 29 轮复算

从仓库根目录可运行 `python -B tools/replay.py 29`。下文的 Python 命令从 `checks/r29/` 的副本执行。

[主文](../../papers/Research-29.md) · [首遍规则](Protocol29.md) · [逐项结果](Table29.csv) · [实测日志](../../evidence/Run29.txt)

在本目录的副本中运行。Python 3.11+ 标准库，保持断言。无需联网、CAS、CAD 内核或模型服务。全流程记录来自 Python 3.12.16。请避开 Python 的优化模式，命令中的 -E 隔离用户配置，-B 避免写缓存。

### 快速核验

~~~text
python -E -B -X utf8 Menu29.py
python -E -B -X utf8 Pair29.py Study29.json 27 2
python -E -B -X utf8 Test29.py
~~~

第一条复核整族反例。第二条只向发现器提供两份公开记录，匿名序号从 0 开始。27 和 2 是两种 C1 写法，预期 equal。换成 27 和 8，预期 different，因为先验变了。换成 27 和 14 得 unproved，具体是修剪协议不匹配。也可传两份独立 JSON 文件名代替列表和序号。第三条在临时目录核对封存及原始字段，使用已封存的批量输出，仍独立重算两份单题，重放 90 条历史并检验余量。

### 完整复算

~~~text
python -E -B -X utf8 Test29.py --full
~~~

使用新临时目录。先只放六份计算库和 Study29.json，从零生成每条的三臂结果。此时没有参考图、来源参数、标签表或其他答案。比较首遍输出后才放入生成器、旧图等复核文件。逐步比较整数日志和 JSON 数值，包括旧程序的两例失败、四张旧图的地址覆盖与三张新协议的真实取整。全程约两分多钟，视机器而定。测试不改首遍源文件与旧轮输出。若浮点提议在不同 Python 或平台上出现最后一位差异，完整字面比对会报错，保留差异另核，短版仍可检验给定归档的有理证明。

### 分工与输入

- [Before29.zip](Before29.zip) 是隔离变体生成前的规则和源代码快照。[First29.zip](First29.zip) 再含匿名输入、首遍输出、计时。封存前只使用 Dev29 系列开发样例。时间从下发给算法算起，不把结论文件喂给生成器。[首遍原日志](FirstRun29.txt)。
- [Make29.py](Make29.py) 从 [First-28.zip](First-28.zip) 只读取公开公式，生成测试输入。带 --hold 是冻结后的第二组。生成器和独立检查器如单独调用会写同名结果，建议默认使用 Test29.py 的隔离目录。
- 从 [Study29.json](Study29.json) 取任意一个对象另存 public.json，可用 python -E -B -X utf8 Cold29.py public.json 在标准输出读完整证书。批量另指定一个新输出名，例如 python -E -B -X utf8 Cold29.py Study29.json Again29.json --all。无 --all 只跑增强法。--rank 仅作选基调试，不给认证图。输入格式限研究稿 §2 的模型，协议字段是约束，不是给定答案。
- 输入中 vertices 是同一先验多面体的全部不同顶点，每个含 m 个变量。patches 的 rect 为原生全局参数矩形的左右下上四值，片内使用局部单位方形。power 中一列为一组 [u 次数,v 次数,有理数]。bern 表为 (a+1)(b+1) 个行向量，v 索引快变，degree 给 a,b。行向量依次为 D、参考点三个分子、裁域函数分子、位移常数项分子与 m 个共享变量的响应分子。参考为 (100U,100V,10UV) nm，裁域函数 V−U/4 非负保留。数据由可信生成器给出，文件格式不面向恶意或任意 CAD 输入。
- [Core29.py](Core29.py) 不读文件名和标签。旧库的 get 入口未在发现中调用。[Identity29.py](Identity29.py) 独立展开原始系数。[Replay29.py](Replay29.py) 按物理点求原生参数，从齐次控制数据生成真实整数回复，并对留存条带签字。独立验图可读 [old/Verify28.py](old/Verify28.py)。[Guard29.py](Guard29.py)、[Carry29.py](Carry29.py)、[RawGuard29.py](RawGuard29.py) 与 [Early29.py](Early29.py) 检查换基、松弛及舍入顺序。old 中所有旧材料仅用于事后审计，R28_equivalence_check.py 与 R29_menu_check.py 为独立合成检查脚本。
- [Equiv29.lean](../../proofs/Equiv29.lean) 在 Lean 4.24.0、mathlib v4.24.0（f897ebcf72cd16f89ab4577d0c826cd14afaafc7）下编译。已有相同版本项目可用 lake env lean -DwarningAsError=true proofs/Equiv29.lean。全库核验请在仓库根目录运行 `lake env node tools/check-lean.mjs`。本轮的编译记录和各声明的依赖见 [Lean 日志](../../evidence/Verification29.txt)。
