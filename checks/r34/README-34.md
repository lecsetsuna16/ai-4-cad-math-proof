# 第 34 轮复算

从仓库根目录执行 `python -B tools/replay.py 34`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r34/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[主文](../../papers/Research-34.md) · [前轮临界值补遗](../../papers/Critical-34.md)

建议解压到新目录。Python 3.11 或更高，仅标准库，启用断言。无需外部目录、原件、外部脚本或网络。各脚本读相对路径。

~~~text
python -B Choose34.py Sheet34.json
python -B Choose34.py Choice34.json 3 4
python -B Check34.py
python -B Critical34.py
python -B ../../tools/replay.py 34
~~~

第二步应回 pass。第三步使用已附的全路径证书。最后一行从头重算全部 Python 数学结果，写回当前副本中的 JSON、压缩表及计时表，数学结果确定，计时和 gzip 封装字节可能因环境而变。原封存的 [Replay34.txt](../../evidence/Replay34.txt) 是一次记录。若只拿到 Mini-34.zip，进入含脚本的目录执行前三步。包内裁剪和宽条带案例也由 Check34 验证。

## 文件和接口

- Sheet34.json 中每行先给 x 中心，再给按 $1,s,s^2,u,v,uv$ 排列的系数。单位 µm 的 scale 与 step_um 分别给物理幅度及量化步长。角缺以两轴下界给出。prior.sign 表示 $|u-\sigma v|\le w$ 中的 $\sigma$。支持平台内测量，定位盒不得横跨过渡带，见主文。修改输入请另用新副本，先验与硬件限制检查不通过时停止。若无两行证书，selected 为 null，不能调用其解码器。返回 conflict 只覆盖门限之间的矛盾，在外部接入时仍需验证输入来源。程序无原件训练接口。
- [Rules34.md](Rules34.md)记录首遍规则。[Generate34.py](Generate34.py)生成 [Inputs34.json](Inputs34.json)，[Choose34.py](Choose34.py)只看题面。[Lab34.py](Lab34.py)按每个题面先选、后造验证来源。不要给选测端路径及真值表。Tests34.json 的 open 标识首遍空缺。wide 已由后续 [Extra34.py](Extra34.py) 与 [Paths34.py](Paths34.py) 闭合为三问。计时见 [Cost34.csv](Cost34.csv)。[Tickets34.py](Tickets34.py)复算正文中的有符号测量和不同合同反例。
- [Unify34.py](Unify34.py) 实现任意列的方向补齐与小型精确混合违例消元。前者还在 Lab34 与直接配对枚举逐个比对。[Weights34.py](Weights34.py) 重建权重分支与开闭端点。
- [Project34.py](Project34.py) 输出每个代表组的区间并，存为 Intervals34-*.json.gz，键依次是点组、整码，r(A,B,C,±1) 表示本原二次式 $Ax^2+Bx+C$ 的较小或较大无理根。单点存为两个相同端点的闭区间。不存在的键在已枚举组内表示无来源。[Circuits34.py](Circuits34.py) 使用正依赖另算全部区间和端点，不依赖投影程序。只验基础组可运行 python -B Circuits34.py base。
- [Check34.py](Check34.py) 不导入生成程序。重建菜单、带内极值、配对一致性、上界、逐地址下界、反例与全二问路径。不据此证明所有未选地址永远无效。首遍计数与程序用时各列明。旧数据 Dev33.json 与 Obstacles33.json 只供 [Critical34.py](Critical34.py) 离线复核。

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 34 轮原始公理记录](../../evidence/Verification34.txt)。
