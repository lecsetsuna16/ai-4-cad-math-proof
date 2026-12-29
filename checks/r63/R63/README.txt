第 63 轮复算说明

全包只有数学与合成证据，无需之前各轮的文件。从解包根目录运行。Python 使用 3.11 以上版本，保留断言，不使用 -O。

必做复核
  python -B -E -X utf8 R63/Verify63.py

只用标准库。预期末行 PASS 63。VerifyLine.py 按普通矩及 Sturm 链独立验证小层、几组失败表与给出的有限候选。VerifyCells.py 以精确插值反求 19,200 个 Bernstein 系数。VerifySquare.py 从母基重建 81 行、24 片、1,080 个向量恒等及 70 个单行对手。主程序另外复核三次链、两步余项、二维下界表以及大层整数网格。候选与独立验证分离。复核一般调用解码器作额外交叉检查，优化器只在重新发现上证时使用。

重放高度例子
  python -B R63/Design63.py 1/12 1/96

列出双四次的 70 行清单和给定位置非零权。先用 short_ids() 固定买入行号，收到位置时取 short(u,v)，高度为各行读数与对应权的内积。程序接受整数字符串或有理字符串作为精确输入。对 q≥4 的通用充分表可在 R63 目录导入 Design63，调用 C,ids=schedules(q)，再调用 two(q,C,u,v)。q=4 用专门的 short 才能压到 70。通用表的每个位置至多取 5(n+1) 个非零项，所有位置共用整张清单。单层可先取 G=universal(m)，再取 locate_weights(m,x,G)。枚举锥时先局部扩窗，失败时最终用全表，未优化最坏的解码时间。半无限的 x 保证靠正文手证、正系数盒或全区间多项式验证，不靠抽查。

数据
  small.json     m=4..20 的最短支撑、数量和排除短表的有理负证。各 cuts 项给四根、首项符号和 x。
  cell.json      五点模板的精确系数统计，核验时从多项式定义重算，不用统计量替代符号检查。
  finite.json    m=21..68 与 8 个较大有限层的预购整数支撑。
  bounds.csv     q=4..64 的二维固定表行数下界、上界。
  witness4.json  每项为 u,v、母网向量、超出一倍的行号。u 外层、v 内层。单位化后对向使用同一向量。
  cover4.json    S 列出购买行，trees 对应低半及高半。各分支 [a,b,left,right,ratio] 在边 ab 上插入比例 ratio 的点，缺省 1/2。两子片分别以此点替换顶点 a 或 b。叶中 weights 依次列出 i=0..8、j=0..8-i 的原行非负权。

可选重生成
请仅在临时工作副本运行。前四个脚本只用标准库。
  python -B R63/Small63.py
  python -B R63/Cells63.py
  python -B R63/Design63.py
  python -B R63/Dual63.py
  python -B R63/Blend63.py 4
  python -B -E -X utf8 R63/Verify63.py

最后的发现器 Blend63.py 需要 NumPy 和 SciPy 的 HiGHS 双单纯形法，LP 仅建议支撑。有理回填、独立全域验证才构成正证。不同优化器可能提出不同支撑。可在副本先把 cover4.json 移到另一目录以免误读旧证书。发现器触及预算时不生成新证书。上证检查和主定理复核不依赖 SciPy。封包外 Extract-63.txt 提供 Python 检查输出及 Lean/Mathlib 版本。

Lean 局部证明
  pwsh -NoProfile -File R63/Verify63.ps1 -ToolRoot <工具根目录>

需本地 Lean 4.24.0 和已编译的 Mathlib v4.24.0，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。工具根下分别为 lean-4.24.0-windows/bin/lean.exe 和 m。中间文件放入 leancheck63。也可在等价的 Mathlib 项目使用 lake env lean 编译 Round63.lean。检查六个引理和公理报告，没有形式化整个结论。

SHA256SUMS.txt 覆盖除自身以外全部包内文件。Extract-63.txt 单列在封包外，记录干净解压中的 Python 和 Lean 实际复验及 ZIP 摘要。
