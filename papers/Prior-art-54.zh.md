# 第 54 轮已有研究对照

本次按数学任务和误差模型查找近邻工作。查阅范围包括 arXiv、论文作者页面和 GitHub 的公开文章或代码。下述对照区分摘要、源文件和本仓库中的复验。未在此处重新运行第三方软件或复现第三方实验。检索命中与缺失均不能单独证明新颖性。

## 共同登记与接缝

[Conradi、Driemel 和 Kolbe](https://arxiv.org/abs/2401.03339) 研究分段光滑曲线的 Fréchet 距离及自由空间分解。[带速度限制的 Fréchet 距离](https://people.scs.carleton.ca/~maheshwa/papers/frechet-speed.pdf) 讨论多边形曲线上的受限运动。[frechet-queries](https://github.com/japfeifer/frechet-queries/tree/e745916e5c0acf0137bdb45962a479ce07a0cb0e) 以轨迹查询为目标。顺序、停顿和速度限制早有研究。

本文的两侧共同对应可将两条面迹叠成一个有序对，将空间边复制两份，配以分块最大范数。取自由空间交集是此建模的直接结果。需要复查的是端点、严格单调与允许停顿的区别，给定离散网格的外包误差，以及用同一空间站点推出的上下界。程序使用分数证据，未沿用其他度量下的运行时间界。[Order54](../checks/r54/Order54.py)

[OCCT 7.9.3 的投影实现](https://github.com/Open-Cascade-SAS/OCCT/blob/V7_9_3/src/ShapeConstruct/ShapeConstruct_ProjectCurveOnSurface.cxx#L215-L395) 已考虑样条跨度、参数速度比、替代投影和插值。[Li 等](https://arxiv.org/abs/2402.10216) 研究修剪交界水密化。核验问题需分别声明空间边、底面、二维参数曲线和端点哪些可变。本文的合成案例区分保持原轨迹、独立重登记、共同重登记及重画后另查整体有效性。仅证明某个空间站点离整张原生底面过远，就足够排除所有需要覆盖该站点的原生参数轨迹。这个逻辑不排除改动几何后的新解。

## 稳定性与最少观测

|已有工作|重合点|本轮需另查的限定|
|---|---|---|
|[Dokmanić 与 Gribonval](https://arxiv.org/abs/1706.08349) 及 [altginv](https://github.com/doksa/altginv/blob/67e823c1c828ae0f08990460b08f943b054f9d46/ginvadmm.m#L1-L46)|转置后最小诱导 1 范数广义逆对应最小最大绝对行和|数值迭代提名与精确恢复证书要分开|
|[Ponte 等](https://arxiv.org/abs/2401.17540) 与[前期工作](https://arxiv.org/abs/2309.10913)|广义逆的行稀疏、结构约束与最小范数|非零元素、非零行、混合范数和最优放大不变的观测子集各有不同可行集|
|[Ettehad 与 Foucart](https://arxiv.org/abs/2004.00192)|有界观测误差、最坏恢复和线性泛函|零历史下界依赖相反源和向量噪声均可实现；不迁移到相关误差、平均费用或只判一个阈值|
|[Chandrasekaran 等](https://arxiv.org/abs/1102.1472)|用反例生成必要组，反复求最小击中集|逐组给出分离向量，重建分母与不等式；另以有理左逆证明同一规模可达|

固定双三角表、同尺度、独立等幅有界误差下，一方向一次可由一次升阶关系的交替二项和回代，中央项给出奇偶简式。双高次目前报告 [13 组具体结果](../checks/r54/evidence/fees.csv)。本次没有检出给出相同七五次矩阵、最坏放大目标和 72 行精确上下界的论文或开源证书。建议将可审查的增量限在所列构造、具体矩阵和可重放的联合证据。一般广义逆、最优恢复、击中集和升阶恒等式均作为已有工具使用。

## 如何复查

检索词包括 piecewise smooth Fréchet distance、speed limits、surface trimming、projection pcurve、joint registration、degree elevation Bernstein inverse conditioning、row-sparse generalized inverses、optimal recovery bounded errors、implicit hitting sets。具体数字只作补充检索线索。若发现变量换序、两半转置、行列稀疏互换或噪声单位改变的相近结果，请写出一一对应，再判断是否为同一定理。

[研究正文](Research-54.md) · [未闭合项](Open-54.md) · [复算入口](../checks/r54/README-54.md)
