# 第 28 轮复算入口

从仓库根目录可运行 `python -B tools/replay.py 28`。下文的 Python 命令从 `checks/r28/` 的副本执行。

先读[主文](../../papers/Research-28.md)，另有[人工 B 图补遗](../../papers/Addendum-27-in-28.md)。压缩包只含合成数据、算法和核验记录，无需下载数据或外部脚本。在本目录的副本中运行 Python 3.11 以上标准库，保持断言，勿用优化模式。完整测试只在临时子目录写入，不改首遍文件。日志来自 3.12.16。

### 只看接收端

~~~text
python -E -X utf8 -B Wire28.py
python -E -X utf8 -B Test28.py --quick
~~~

第一个命令从 [Wire-28.json](Wire-28.json) 的 6 份图头与回执流逐问还原，不含原件、未来地址表、证明标签。每个对象有 60 字节头的十六进制形式和 12 位一组三轴的位串，JSON 仅作容器，计费按二进制载荷。使用受信的图族、规则和真回执。程序不验证传输身份。第二个命令先从只有公共公式与必要解码代码的目录做这一步，再对留证样例和下界运行短校验。

~~~text
python -E -X utf8 -B Joint28.py
python -E -X utf8 -B Test28.py
~~~

[Joint28.py](Joint28.py) 调用原始四列的有理多面体重签，不导入选图器，输出可签的合同动作和 E 区间。默认输入 [Packets-28.json](Packets-28.json)。替换时用同格式的文件名作为参数，必须是给定图的可信记录。最后一个命令按下述顺序在干净临时目录重跑，并比较 JSON 内容、解压后的逐问日志和逐件表。耗时依硬件而变。参见[运行记录](../../evidence/Reproduction-28.txt)。若候选生成在另一种浮点环境出现末位差，应保留输出诊断。归档图及整数核验可脱离浮点搜索单独检查。

### 顺序和隔离

1. [首遍摘要](First-28.txt) 与 [First-28.zip](First-28.zip) 固定对照解启封前的输入、代码、轨迹和失败记录。首遍两份 C 题从 [R28_public.json](R28_public.json) 读入。B 为 [Public-27.json](Public-27.json)。测试先比摘要。
2. [Discover28.py](Discover28.py) 使用 [Poly28.py](Poly28.py) 做精确基变换、导数界及系数秩检查，输出 [Discovery-28.json](Discovery-28.json)。[Select28.py](Select28.py) 生成 [Plans-28.json](Plans-28.json)。[Chart28.py](Chart28.py) 实现物理地址，[Policy28.py](Policy28.py) 只接收图及询问回调。此时临时目录不含真源和对照键。
3. 再放入 B 合成记录 [Truth-27.json](Truth-27.json)，由 [Bench28.py](Bench28.py) 生成 [Sources-28.json](Sources-28.json) 与 [Log-28.json.gz](Log-28.json.gz)。调用 [R28_cases_key.py](R28_cases_key.py) 只核对展开式，不带写入参数。独立补测的两个命令为 python -B R27_shear15.py Truth-27.json 与 python -B R27_check15.py。直接调用会在当前脚本目录重建结果，建议用 Test28.py 的临时目录方式。
4. [Lower28.py](Lower28.py) 验算困难子族，[Audit28.py](Audit28.py) 检查所有回执和顶点证据，输出 [Cases-28.csv](Cases-28.csv)。表中 e_lo、e_hi 为偏差减 5 的界。运行 [Compare28.py](Compare28.py) 得到 [完整异判路径](Contrast-28.json)，[Wire28.py](Wire28.py) 用 --test 重播全部费用协议。再由 [Promise28.py](Promise28.py) 独立验证[硬承诺](Promise-28.json)，[Stress28.py](Stress28.py) 给出[错误删除反例](Stress-28.json)。
5. [Verify28.py](Verify28.py) 独立检查三角片、伸缩、计费位置的整数舍入与跨表增益。只需 [Plans-28.json](Plans-28.json) 和 [R27_shear15.json](R27_shear15.json)，可在副本单跑。它遍历的是证明中**可用的两段索引表**，未声称遍历任意图或所有 UV。每个被检查位置对整个参数盒使用解析支撑。结果见 [AddressAudit-28.json](AddressAudit-28.json)。

### Lean

以下 Lean 命令从仓库根目录执行。

[Bands28.lean](../../proofs/Bands28.lean) 使用 Lean 4.24.0 与 Mathlib v4.24.0，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。已有该版本依赖的项目中执行下列命令。

~~~text
lake env lean -DwarningAsError=true proofs/Bands28.lean
~~~

全库核验请在仓库根目录运行 `lake env node tools/check-lean.mjs`。本轮的编译记录和各声明的依赖见 [Lean 日志](../../evidence/Verification-28.txt)。
