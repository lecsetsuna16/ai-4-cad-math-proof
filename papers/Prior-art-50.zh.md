# 第 50 轮相关工作与审计边界

## 可以直接借鉴的工作

| 核对对象 | 已有研究或实现 | 本项目还要分别证明 |
|---|---|---|
| 齐次矩形到三角片、修剪弦弧比 | [BRT](https://arxiv.org/abs/2504.07134) 和 [Brep2Shape 附录 D](https://arxiv.org/html/2602.07429v2#A4) 已给分解路线。[公开加载器](https://github.com/thuml/Brep2Shape/blob/ffb578ab532cfaaba85557bc1718d2d869216cb7/datasets/pretraining_dataset.py#L201-L302) 对超长序列抽样 | 有理换基本身有先例。保留方向、旧结点与全表回代检查，区分精确函数恢复和采样后还能否验收。未看到附录 D 完整预处理器，数值对照为独立实现 |
| 弦、多边形、拓扑 | [Bézier 细分与环境同痕](https://arxiv.org/abs/1211.0354)、[剪边内外分类](https://arxiv.org/abs/2510.25159) | 保序弧长匹配上界可由平方距离恒等式推出，不单列为首创。空间近似、内外资格、拓扑等价和任务判定需要不同证书。微米界本身不足以签无裕量工单 |
| 相邻修剪面的水密化 | [Watertightization of Trimmed Surfaces at Intersection Boundary](https://arxiv.org/abs/2402.10216) 直接研究曲面交界处缝合 | 单条边同步更新有明确先例。R50 给的是特定直纹带、登记和固定二分规则下的段数证书。何时能保住两侧一、二阶形状仍需另证 |
| 修剪面 G0/G1/G2 | [Martin 与 Reif 的 ABC-surfaces](https://arxiv.org/abs/2009.02480) 用重参数化边带与底面混合。尤其看[接角的曲率张量与导数条件](https://arxiv.org/pdf/2009.02480#page=10) | 这是后续最直接的先例。优先复用其构造并对照输入假设，考查工差、区间未知量、拒绝错误输入与最少补读。不能把通用光顺拼接概念当新结果 |
| 多面顶点与换参 | [任意拓扑的 G1 样条](https://arxiv.org/abs/1509.03274)、[几何连续样条的代数框架](https://arxiv.org/abs/2305.09096)、[G1 拼接数据](https://arxiv.org/abs/1510.07475) | 借用逐边过渡、顶点相容及按阶复合。区别局部可拼、给定坐标图的过渡相容与全壳无自交。不要把某类参数化的充分条件宣称为任意 G2 必要条件 |
| 内核接口 | OCCT 的 [LocalAnalysis_SurfaceContinuity](https://github.com/Open-Cascade-SAS/OCCT/blob/bac8398664193b20ae1c9d19f9fa7807b725ce0f/src/ModelingAlgorithms/TKGeomAlgo/LocalAnalysis/LocalAnalysis_SurfaceContinuity.hxx#L30-L64) 检查局部点对。[BRep_Tool](https://github.com/Open-Cascade-SAS/OCCT/blob/bac8398664193b20ae1c9d19f9fa7807b725ce0f/src/ModelingData/TKBRep/BRep/BRep_Tool.hxx#L120-L171) 提供曲面参数曲线。[接缝接口](https://github.com/Open-Cascade-SAS/OCCT/blob/bac8398664193b20ae1c9d19f9fa7807b725ce0f/src/ModelingData/TKBRep/BRep/BRep_Tool.hxx#L237-L251) 描述同面双参数曲线 | 可以对照法向角和曲率口径。单个点的结果或已有连续性标志不能独立证明整条边 |

本次查了 arXiv 题录、摘要和部分全文，并在 GitHub 检索、核对公开实现。检索包括 watertight trimmed surfaces、Bezier chord error、isotopy、G1 G2 patch networks、vertex enclosure、transition maps、surface continuity、pcurve、same parameter。没有定位到同时匹配 R50 的生成族、四位合同、整域位置界、固定二分剪边计费和精确翻判例的同题工作。497 是充分上界，384 是必要下界。没有覆盖全量期刊、专利或未公开代码。此记录不作原创性认定。
