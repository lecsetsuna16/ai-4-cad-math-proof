第 64 轮　固定表的五阶矩恢复
本包只含数学及合成数据，独立于历史轮次。解包后在根目录运行，Python 3.11 或更新，保留断言，勿用 -O。

一、复核
  python -B -E -X utf8 R64/Verify64.py

标准库即可。预期末行 PASS 64。核验器职责如下。

Verify64.py  原论文五速度公式和五点中心式，权重错误反例，两个错位登记的共同五点区间，有限表及解码回放。
Prefix64.py  五次左端独立前缀。完整五根直接负证、低阶正交基、主子式和有理界。
VerifyBox.py  沿用第 63 轮双四次盒核验。按精确插值重建控制量，重算 cell.json 中的 19,200 项系数统计。
VerifyLine.py  用 Newton 差分求五根期望，区间端点消去、正系数测试及 Sturm 链独立裁决。主函数 full5 不调用四次错位判据。独立四次枚举只在五次结果产生后比较。对 55 张有限表共查 183,064 项子区间五阶侧面。
VerifySquare.py  独立重建双五次母基。核 26 片、1,716 项向量恒等、108 个逐行漏读对手及通用和专用解码器。单层选表及二维 LP 的发现器均不用于判定这些存档证书。

二、读表及解码
  python -B R64/Design64.py 1/16 1/128

打印双五次 108 行有序清单及该位置的非零权。先购 short_ids() 返回的行，再用 short(u,v) 的编号与权逐项乘读数求和。可直接在 R64 目录用如下 Python 语句检验常值回执。

  import Design64 as d
  rows = d.short_ids()
  replies = dict.fromkeys(rows, 5)
  w = d.short("1/16","1/128")
  print(len(rows), sum(w[i]*replies[i] for i in rows))

一般 q>=5 的充分清单由 C,ids=d.schedules(q) 返回。先按 ids 购买，再调用 d.two(q,C,u,v)。q=5 使用专门 short 才能达到 108。对单层可用 G=d.select(m)，再 d.univariate(m,x,G)。更保守的通用表 d.universal(m) 与档案无关。实数位置的证明看正文。代码输入整数、分数或有理字符串，避免先转浮点。算术操作、比较次数和实际字节均与读数行数分开。

三、文件和可选的重新发现
下列命令只在临时副本运行，会重写同名生成结果。

  python -B R64/Layer64.py
  python -B R64/Design64.py
  python -B R64/Dual64.py
  python -B R64/Blend64.py 5
  python -B -E -X utf8 R64/Verify64.py

Layer64.py  四次错位生成 small.json。含每层的最短支撑 opt、数量 nopt、可行总数 valid、四次对照 four、负根测试 cuts。每个 cut 给出五根、首项符号和有理 x。
Design64.py  无位置参数运行时生成 finite.json 与 bounds.csv。有限候选用五次 Bernstein 细分。深度限制到达只会换候选或回退，不能充当失败证据。
Dual64.py  生成 witness5.json，记录 u、v、u 外层 v 内层的 36 个无量纲母系数、超出 [−1,1] 的行编号。
Blend64.py  仅重新发现二维上证时需要 NumPy 和 SciPy 的 HiGHS 双单纯形求解器。浮点提议支撑，精确消元回填，成败取决于独立验证。不同环境可能提议不同支撑或未证。重生成前先在副本中移走 cover5.json，避免把已有证书当作新生成。

cover5.json 的 S 为统一清单，trees 含两个根。分支 [a,b,left,right,ratio] 在边 ab 上取比例 ratio，省略即 1/2，两个子片分别替换顶点 a 或 b。叶 weights 按 i=0..10、j=0..10−i 排 66 个局部控制行，每行存若干 [原行号,有理权]。全部树服务同一清单。

四、可选 Lean 复核
  pwsh -NoProfile -File R64/Verify64.ps1 -ToolRoot <本地工具根目录>

工具根包含 lean-4.24.0-windows/bin/lean.exe 及已编译的 Mathlib v4.24.0 目录 m，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。脚本仅在工具根 leancheck64 中放本轮编译结果。也可于同版 Mathlib 工程用 lake env lean 编译 Round64.lean。共九条局部引理及公理报告，未形式化完整渐近定理和数值文件。

SHA256SUMS.txt 覆盖除清单自身外的全部包内文件。解包复验记录及 ZIP 摘要在外部 Extract-64.txt。
