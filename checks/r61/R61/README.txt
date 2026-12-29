第 61 轮合成复验说明

在解压后的上级目录运行
python -E -B -X utf8 R61/Verify61.py

标准库验证，不访问网络。程序按以下项目检查
  - 母网张量展开、公共行两种方向、角点与层矩
  - q=2…7 共 254 份实数模型反例方向
  - q=2…4 的全部最短清单，q=5…7 各一个最短清单
  - 1.01 倍的签名表和 50 组下界割
  - 指定位置的后验解码、旧合成读数与微米反查
  - 一元升阶的谱公式和无放回中心矩
每个二分节点为 [i,j,替换i的子树,替换j的子树]，若有第五项 r，分点为 (1-r)T_i+rT_j，否则取中点。叶按重心指数 (i,j,n-i-j) 字典次序。旧双二次 base/fan.json 是原来的顶点顺序，复验器单独处理。所有有理数都是整数或分数字符串。

python -B R61/Query61.py 3 1/7 3/8
python -B R61/Query61.py 3 1/7 3/8 --relax
select(q) 返回预读顺序，estimate(q,u,v,answers) 的 answers 必须按对应顺序给出。以上示例只输出权，不推定隐藏来源。

合成证据与已付表分开。base 下五个 JSON 取自第 57 和 60 轮合成回归。旧三份 star 的校验记录如下，按 24、25、33 的顺序给 SHA-256，不需要访问旧目录。
64B6862E9C5193957A84DFD736613D911DD919A5C58C0538222E6D59FF6C2AC2
0EA2F223103B2ACED45146185F328BE53B60D7A383A518D378ECF47B7165DE35
A7E168ADEA38DFF229837FCBFC01FD63C068B3646634095777D9EB24F77A58AC

可选重搜。请另复制到空的可写目录，避免改动封包证据。使用 Python 3.12，NumPy 2.3.5，SciPy 1.16.3。不同 LP 版本可能提议其他支撑，达限未证不表示更优值不可能。
python -B R61/Seek61.py 2 3 4
python -B R61/Blend61.py 3 4
python -B R61/RebuildMore61.py
python -B R61/Extra61.py 5 6 7
python -B R61/Dual61.py
python -B R61/Cuts101.py
python -B R61/Best101.py
python -B R61/Relax61.py
python -E -B -X utf8 R61/Verify61.py
合成上界只信最后一条程序的精确复核。Verify61 忽略发现器的状态。必要行、下界与渐近常数的证明在正文，不能只靠上述有限计算。

PowerShell 7 独立核 Lean
pwsh -NoProfile -File R61/Verify61.ps1 -ToolRoot <工具目录>
工具目录含 m 及 lean-4.24.0-windows；m 为已编译 Mathlib 4.24.0，实际版本由脚本核对。
