# 第十三、十四轮先行工作对照

本次按命题比较研究对象、可见信息、量词和验收目标。检索了 arXiv 的标题、摘要及部分全文，查阅了相关论文、作者公开稿和 GitHub 实现。结果可用于收窄论文主张。没有发现同一组假设下的完整复现，只能说明本次检索未命中，不能据此认定首创或给出发表概率。

## 主要判断

| 位置 | 已有基础 | 本稿仍需单独审查的部分 |
|---|---|---|
| [R13 §3](Research-13.md) | 固定剖分下的区间地形、单纯形插值误差和二次提升 | 剖分未知时，哪些条件保证两张极端面分别能由同一份记录中的一件完整设计实现 |
| R13 §5–6 | 距离函数、球形膨胀、标签计数与探测下界 | 特定仿射编辑中最坏位置的一维化、唯一临界值，以及最近点在自适应路径上保留的条件 |
| [R14 §3–5](Research-14.md) | 单内部点构型、空三角形约束、动态规划、集合交的误差界 | 把带误差曲面片转为有认证区间的距离权值，证明最坏值由一张完整剖分达到，并给出可行与排除证据 |
| R14 §6.2–6.3 | 凸锥投影、正交分解、凸函数在多面体上的最大化 | 等高凸外框与一个精确凸起下的全域化简，以及对合法邻居集合进行投影筛选的正确性 |
| R14 §7 | 有限个相互冲突的设计需要不同标签 | 给定记录、任务和误差时的具体冲突见证。位数、边名和查询次数分别计费 |

## 1. 上下地形与恢复误差

[Gray 等](https://arxiv.org/pdf/1002.2580#page=2) 已讨论固定平面三角剖分、顶点高度区间和上下地形，研究目标是消除局部极值。[Waldron](https://www.math.auckland.ac.nz/~waldron/Preprints/Triangle/triangle.html) 给出单纯形线性插值的尖锐误差界，并讨论最优恢复。[Zhang、Crooks、Orlando](https://arxiv.org/abs/1609.09015) 用补偿凸变换处理离散采样。对照二次项时，需要连同极值方向、样本域和函数光滑性一起核对。

R13 的关键条件是仅有凸单元的极点、逐片相同的二阶导数界、容许折痕、共享边与顶点误差的一致性。若真实高度不能同时取到区间端点，或内部必用点被凸包跳过，就不能直接宣称上下界可达。R14 五点回归专门检查这一点。[Hang Si](https://arxiv.org/abs/1809.09701) 的提升与有向翻边提供相关几何背景，比较时应区分能否移除冗余顶点。

对一条标量查询取可行答案上下端的中点，是最坏绝对误差下的基本结论。即使所有查询都能这样作答，所取的中点函数也未必是一件合法实体的距离场。

## 2. 三次时间来自哪一步

单内部点和一般位置凸外框在计算几何中已有名称 *wheel set*。[Pilz、Welzl、Wettstein](https://arxiv.org/abs/1812.01595) 研究这种点集上的无交叉图与剖分计数。[Randall 等](https://page.mi.fu-berlin.de/rote/Papers/pdf/Counting%2Btriangulations%2Band%2Bpseudo-triangulations%2Bof%2Bwheels.pdf) 已使用内部点被邻居凸包围住的条件。相同的图形组合结构可以对应不同的三维几何权值。

[Hoffmann 与 Okamoto](https://dopal.cs.uec.ac.jp/okamotoy/PDF/2006/trifew.pdf) 讨论少量内部点的最小权剖分。[Grantson Borgelt、Borgelt 与 Levcopoulos 第 7 节](https://borgelt.net/papers/ijcga_08.pdf#page=34) 汇总了固定内部点数时对总点数呈三次增长的算法。其优化目标是总边长。R14 的远端目标是使所选各三角片的最小距离最大。已有子问题分解应先测试能否直接更换代价合并方式。仅有三次阶或把求和换成最小值，不足以主张新算法。

[Marx 与 Miltzow，定理 5](https://arxiv.org/pdf/1603.07340#page=6) 可对允许的空三角形清单做带标注剖分计数。固定距离阈值后，可行性可以归约为计数非零。该归约仍需给出局部几何代价、共享边兼容条件和有误差时的判定规则。单内部点实现的组合代价、局部求距精度、大整数位长要分别报告。

## 3. 交集误差与单峰公式

设 $B$ 是逐个合法实体计算后取到的最大距离，$C$ 是到所有实体交集的距离。$C$ 与 $B$ 的比较属于集合族误差界问题。[Liu 与 Lourenço，式 (1.1)](https://arxiv.org/pdf/2008.12968#page=2) 讨论凸集族的有界线性正则性。R14 的闭材料可以非凸，仍须核对其几何假设。

**一个基础对照。** 在二维取两个半空间 $z\le Lx$ 和 $z\le -Lx$，查询 $(0,h)$，其中 $h>0$。到各半空间的距离均为 $h/\sqrt{1+L^2}$，到交集的距离为 $h$。因此 $\sqrt{1+L^2}$ 这一比例本身很容易出现。R14 §4.2 需要审查的是同一份必用顶点记录所产生的合法曲面族能否逼近这一界，以及该界控制的是最大距离还是最坏误差半径。

[Moreau 锥投影条件](https://arxiv.org/abs/1810.04206) 已给出正交残差的原理。[多面体 Hausdorff 距离研究](https://arxiv.org/abs/1401.1434) 可对照输入表示与维度。R14 §6 的问题还要在所有合法邻居集合上取最坏值。建议优先审查从实体到截断锥的等价、单射线与双射线筛选的完备性、$R$ 的最大化及其复杂度。单独优化 $\min(tH,(1-t)R)$ 很直接。[TerrainRange.profile](../proofs/TerrainRange.lean) 只覆盖这个标量步骤。[FiveGlobal.all_space](../proofs/FiveGlobal.lean) 给出特定五点记录的全域精确值。一般闭式及三次时间筛选仍为手证。

## 4. 编辑临界值、探测与代码

[不确定点集的有向 Hausdorff 距离](https://arxiv.org/abs/0909.4642) 考虑平面圆盘中的不确定点。[楔形探测](https://arxiv.org/abs/1506.02572) 的观测是楔形几何探针。两者的输入与允许操作都和 R13 不同。R13 的临界值只对应具体面带和误差预算。$n$ 个二元连接产生的定长编码下界属于基础计数。允许每次返回实数的探针下界还要证明在基准运行路径上，每次观测至多排除一处单区扰动。见 [CellCost](../proofs/CellCost.lean) 及 R13 §6 的几何实例化。

| GitHub 对照 | 可复用范围 |
|---|---|
| [SageMath 的点配置实现](https://github.com/sagemath/sage/blob/develop/src/sage/geometry/triangulation/point_configuration.py)、[Triangulumancer](https://github.com/ariostas/triangulumancer) | 全点剖分的小规模基线，须核查是否额外限制部分剖分 |
| [Minimum Weight Triangulation](https://github.com/phillip-keldenich/minimum-weight-triangulation) | 总权重优化的实现，可作组合算法比较 |
| [CGAL 网格距离](https://github.com/CGAL/cgal/blob/main/Polygon_mesh_processing/include/CGAL/Polygon_mesh_processing/distance.h)、[ZJUCADGeoSim/Hausdorff](https://github.com/ZJUCADGeoSim/Hausdorff) | 给定网格的有界误差距离。点在闭材料内部时，体距离为零，直接量表面可能得到正数 |
| [Mathlib 的 HausdorffDistance](https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/Topology/MetricSpace/HausdorffDistance.lean) | 点到集合与集合间距离的通用引理，可对照自定义距离的量词 |

对照项目只查阅公开源码或说明，未在本次检索中重跑第三方基准。代码相似度、全文逐句重合和非公开实现没有纳入判断。仓库中的数值复核与 Lean 构建只验证列明的计算及命题。

## 5. 可复查的检索入口

按英文概念交叉检索，包括 *imprecise terrains*, *simplex interpolation sharp bounds*, *wheel sets*, *pointgon*, *annotated triangulations*, *bottleneck triangulation*, *bounded linear regularity*, *distance to intersection*, *Hausdorff distance*, *polyhedral cone projection* 和 *geometric probing*。对两个内部点的后续工作，应先用已有分解核查同一局部几何权值能否直接接入，再考虑提出新的组合算法。
