第 65 轮复核说明

在解压根目录执行。Python 3.12.16 实测，验证无需联网。保持 assert 开启。
    python -B -E -X utf8 R65/Verify65.py
    python -B -E -X utf8 R65/Decode65.py 1/20 1/160

总核验先查 SHA256SUMS.txt（若存在），随后顺序执行
    Gauss65.py       用有理等式和控制系数验证五点、七点、Hermite 和两个周期失败例。
    Alt65.py         标准库，按极化、Schur 补、96 位分块整数重验五间距证明。
    Blocks65.py      若有 NumPy 则另用 Core65.py 和 int64 从头复验。实测 NumPy 2.3.5。
    Finite65.py      224 个奇阶比较，单层六次 m=6～20 侧面全检和支撑枚举。
    VerifySquare.py  从重心坐标重建行矩阵，验 48 个三角叶、4,368 个局部恒等、
                     154 张母网的逐行对抗和开篇示例，再验六个解码位置。
仅用标准库时仍会完整执行 Alt65 的证明。两条五间距验证路径无需 LP 求解器。
同一份归档中的程序和合成证据可交叉核验。手证条件、取整边界和解码顺序见 Research-65.md。

文件含义
    shift.json  每项为 [整数分子, 正单项式下标, 负单项式下标]，分母 1000，
                加入所有下标 j 变成 4-j 的反射项。只读取这 58 项定义校正。
    blocks.json 五维证明树，先序。码值小于 -2 为轴 -3-code 的二分。
                -2 为中心引理，-1 为严格排除，0 为直接通过，正数为乘数分子，
                分母 2^24。每个节点覆盖闭盒。多项式符号见正文第 8 节。
    small.json  各行依次为层号、最少行数、最优集数、可行集数、一组最优索引。
    cover6.json q=6，S 为预选表，trees 为低半和反向高半的二叉树。
                [a,b,left,right,ratio] 在顶点 a,b 间从 a 起按 ratio 插点。
                缺省为 1/2，左右子叶分别替换 a、b。权按 i 外层、j 内层升序，
                i+j 不超过 12。每个非零权保存 [控制行号,有理数]。
    witness6.json 每项为 [u,v,z,违规行号表]，z 为 49 个张量母高度，u 索引在外。
                测试网为 5±z/10 微米，已认证的违规号表都是单项且互异。
    Decode65.py short_ids() 给预购行。收到位置后 short(u,v) 求权。
                只传整数、分数字符串或 Fraction 可避免十进小数的二进近似。

候选生成与验收分开
    仅在另建的实验副本中操作发现器。它们不属于核验依赖。
    Discover65.py 用 NumPy、SciPy 数值提议多项式，最后与 shift.json 作比较。
    Blocks65.py --generate 用已给 shift.json 重新分割并写 blocks.json。
    Blend65.py 6 用 SciPy 及有理消元重新生成双六次充分表，写 cover6.json。
    Dual65.py 用纯分数生成逐行反例，写 witness6.json。
    Finite65.py 在 small.json 缺席时可生成，存在时只核验。
    重跑浮点发现阶段可能得到其他候选。对任何新候选仍需独立验证。
    原清单校验保护封包，故改动副本后应直接调用相应独立核验器。
    正文的一般变分算法是实闭域意义的可计算性证明，未提供高阶通用消元器。

形式化核验
    PowerShell 7，工作工具目录含 lean-4.24.0-windows/bin/lean.exe 和
    m/ 下已构建的 Mathlib v4.24.0（f897ebcf72cd16f89ab4577d0c826cd14afaafc7）。
    pwsh -NoProfile -File R65/Verify65.ps1 -ToolRoot <工具目录>
    脚本编译 Round65.lean 并检查九条公理报告。也可在对应版本的 Mathlib
    工程中以 lake env lean -DwarningAsError=true 传入该文件。形式化边界见正文。
    完整性、Python、Lean 的干净目录复验日志另置于封包旁的 Extract-65.txt。
