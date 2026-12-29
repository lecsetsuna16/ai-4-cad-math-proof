第 62 轮　双三角 Bernstein 控制行的一倍点值恢复

目录内均为数学计算及合成证据。以下在解包根目录运行，Python 3.11 或更新，不用 -O。复算不需要网络或优化器。

1. python -B -E -X utf8 R62/Verify62.py

核心有限核验独立于发现器和旧包。按三根多项式直接检验每个小支撑，再与错位条件及 Chain62 的整数表对照。重建二维换基，独立验证五套覆盖、五组下界文件和行 16 反例。之后对照 Decode62。期望得到 32,752 个小支撑、227 个可行集、五档精确 40、54、66、80、94 和 PASS 62。先前的 252 在此只检查 audit61.json 记录，完整旧包另有下列可选命令。

2. python -B R62/Decode62.py 3 3/4 1/64 --short
   python -B R62/Decode62.py 64 2/3 3/5

第一条展示双三次 40 行有序清单与该位置的非零权。第二条展示 q=64 的通用充分表。直接在 R62 目录导入 Decode62，先用 select(q,mode) 取得固定行号列表，再用 estimate(q,u,v,readings,mode) 按相同顺序放入读数。位置及读数可给整数、分数或精确有理字符串。mode 为 general 或 short，后者仅 q=3…7。程序从不以位置选表。控制行地址为 (n+1)i+j，i,j 从零开始，n=q+3。

3. 可选旧档案审计
   python -B R62/Recheck61.py <旧包的路径>
只读原封包 Round-61.zip。校验 ZIP 和六份 dual 的 SHA256，再复验 252 组。独立于本轮的三次表证明，另存日志 audit61.log。

4. 可选重新生成，只在工作副本运行
   python -B R62/Chain62.py
   python -B R62/Dual62.py 3 4 5 6 7
   python -B R62/Blend62.py 3 4 5 6 7
   python -B -E -X utf8 R62/Verify62.py
前两条用标准库。第三条提议上界支撑时使用 NumPy、SciPy 的 HiGHS 双单纯形求解器。不同环境可能提出不同的支撑，应以最后一条有理复核为准。达到预算或发现器失败要记未证。若测试重生成，将 cover*.json 另存到别处后再跑第三条，以免旧文件被误认为新成果。

5. 可选 Lean
   pwsh -NoProfile -File R62/Verify62.ps1 -ToolRoot <本地工具根目录>
工具根下须有 lean-4.24.0-windows/bin/lean.exe 与已编译的 m，即 Mathlib v4.24.0，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。脚本在工具根的 leancheck62 生成中间文件，检查 6 个定理及公理报告。也可在相同 Mathlib 工程用 lake env lean 编译 Round62.lean。未形式化部分见正文第 8 节。

文件协议
- counts.csv 和 chains.json 给整数上下界、三次最短链、前一阶二次链与中心拼链。Chain62.tables 的第一列表是试探下界表，只有附覆盖证明的次数可认定它充分。第二列表为全 q≥3 通用表。
- witnessQ.json 每项为 [u,v,母网无量纲系数,超出一倍的行号]。母网按 u 外层、v 内层展平。符号相反的两张网在超出组之外可以返回同一读数。
- coverQ.json 记录 S 和两棵覆盖树。内部节点 [a,b,left,right,ratio] 在第 a、b 个顶点间取比例 ratio，省略即 1/2。两个子片分别以该点替换 a、b。叶 weights 依 i=0…n，j=0…n-i 排列，每个局部三角行存若干 [原行号,有理权]。所有树共享 S。
- SHA256SUMS.txt 校验包内除该表自身以外的文件。封包外的 Extract-62.txt 给实际解包运行记录和 ZIP 摘要。
