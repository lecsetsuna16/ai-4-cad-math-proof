# 第 35 轮复算指南

从仓库根目录执行 `python -B tools/replay.py 35`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r35/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[研究主文](../../papers/Research-35.md) · [前轮临界补遗](../../papers/Width-35.md)

只含公开方法和自建模型。Python 3.11 以上，标准库，启用断言。解压到新目录再运行。小包 Mini-35.zip 只含公开输入与程序，不含评测结果。其解压目录直接运行下列前四步。

~~~text
python -B Locate35.py Sheet35.json
python -B Locate35.py Choice35.json 1 1 1
python -B Locate35.py Choice35.json 3 3 3
python -B Width35.py
python -B Reuse35.py 2 2 2
python -B Check35.py
python -B ../../tools/replay.py 35
~~~

第二、三步依次为 pass、reject。第五步只针对 ±70 nm 的同址合同，应回 pass。第六步是几何和路径的简查。第七步重建全部结果、调用独立消元并核对完整码表，覆盖当前副本的生成物，耗时通常为分钟量级。程序不下载文件。计时和 gzip 文件头可能因环境有差异。封存原始记录见 [Replay35.txt](../../evidence/Replay35.txt)。

## 如何读程序和结果

- [Sheet35.json](Sheet35.json) 的 features 先给横向地址分子，再给 $(1,s,s^2,u,v,w)$ 六系数。长度用 µm，固定三种行族、盒及同一最大定位误差。该入口是限定模板，不能用它解释任意 CAD 文件。选点只看这些公开输入，未读取原件与回执。解码器以回执来自合法来源为前提。conflict 表示已违反相应门限模型，其他无法确定的输入须另验全历史。unproved 不能签字。
- [Core35.py](Core35.py) 重建正依赖与曲率和局部码界，[Intervals35.py](Intervals35.py) 精确投影和寻找顶点缺口。Full35-*.json.gz 的键是完整回执，值是区间列表。r(A,B,C,±1) 表示本原二次式的左、右无理根。括号开闭照录。目录中的正依赖项号从 0 开始，先列三坐标、三差、三项先验，每项按正负次序展开，再以每问上、下两行排列。
- [Locate35.py](Locate35.py) 搜索位置和签收，[Batch35.py](Batch35.py) 执行变体，[Transfer35.py](Transfer35.py) 根据每个真实地址的局部切口筛选整组，[Lift35.py](Lift35.py) 按投影反代可重放来源。弱化恒定增益的反例在 [Graph35.py](Graph35.py)，同时重验差分图和退化行。
- [Eliminate35.py](Eliminate35.py) 不依赖正依赖目录，单独对理想三行五题重算。实际位置五题和四个解码表可运行 python -B Check35.py --full。部分代数根与实线性反代例程沿用第 34 轮代码并改为本轮区间，原文件未改。
- [Post35.py](Post35.py) 是冻结后的端点法，选择字典序首个已证无洞且端点分离的代表组，生成 Decoder35-*.json。[Reuse35.py](Reuse35.py) 保持基础地址，另存 Same35.json。记录未使用这一合同的地址与增益时不能套表。
- [Rules35.md](Rules35.md)、Design35.zip 和 First35.zip 保留开发规则和首版。旧版的整带增益外包推理已撤回，不应拿首版统计验收。完整复算只检查旧规则、几何、原始数学内核的哈希一致性，执行修订程序。修正后原选择位置和码和上界未变。变体不构成未见工业评估。

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 35 轮原始公理记录](../../evidence/Verification35.txt)。
