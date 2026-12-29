# 第 65 轮独立复算

[独立审计与文献对照](../../papers/Prior-art-65.zh.md) · [原稿 §8](../../papers/Research-65.md) · [原始证据](../r65/R65/) · [检索记录](searches.tsv)

在仓库根目录执行。采用 Python 3.12.16、NumPy 2.3.5。三个独立脚本均不执行原研究程序。关闭断言会被拒绝。

~~~sh
python -B -E -X utf8 checks/audit65/density.py checks/r65/R65
python -B -E -X utf8 checks/audit65/moments.py checks/r65/R65
python -B -E -X utf8 checks/audit65/square.py checks/r65/R65
python -B -E -X utf8 tools/replay.py 65
~~~

- density.py 只读 shift.json。独立构建校正的移位差形式、区间幂系数、Bernstein 下界和闭盒细分。浮点数只提议候选乘数，全部通过条件都用整数。脚本另核对显式扰动界和有限窗口边界，详见报告第四节。
- moments.py 检查七点正态权、中心多项式和反射抵消，独立枚举有限支撑后与 small.json 对照。区间含重根时若未能证实符号则报错。
- square.py 只读 cover6.json 与 witness6.json。对一组取值点提取对称多仿射系数，逐个核对局部恒等式和必要行。
- results.txt 为三个脚本的复核记录。分割树的叶数、浮点打印的小数末位和运行时间不作验收条件。报告中明确列出的有理不等式和断言决定通过与否。
- tools/replay.py 65 另行重跑封包自身的验算。各项材料均由公开数学问题及合成输入产生。
