# 第 30 轮先例核对与边界复验

[研究稿](Research-30.md) · [五面图](../checks/r30/Visible30.json) · [位置检查器](../checks/r30/Boundary30.py) · [核心 Lean 引理](../proofs/Glued30.lean)

本次对照公开的 arXiv 题录与论文、GitHub 项目及源文件。按数学命题和允许的操作比对。没有进行专利查新，也没有训练或运行第三方学习模型。

**结论**　区域合并、用凸集交判断不相容、支撑点个数的维数上界、根据回答调整下一问均有先例。本文中值得独立审计的是一组受限的几何构造，以及人在同一几何上更改测量接口时，最坏成本从无法保证有限停机变成一问或两问的具体条件。检索未发现把这些构造、相同的量化规则与上下界一起给出的工作。不能据此主张一般性首创。

## 1　逐项分清哪些结论来自已有工作

| 命题 | 先例及可复用部分 | 需要检查的具体差别 |
|---|---|---|
| 分面后是否仍是同一物理对象 | [Learn the Solid, Not the File §3–4](https://arxiv.org/html/2609.11573v1#S4) 给出规范区域图、支持的解析曲面分割不变性、积分可加性及操作标签可能丢失的下界。[OCCT 同域合并](https://github.com/Open-Cascade-SAS/OCCT/blob/master/src/ModelingAlgorithms/TKShHealing/ShapeUpgrade/ShapeUpgrade_UnifySameDomain.hxx#L37-L64) 也已有邻接合并和历史接口。 | 第 30 轮 §3 采用已配准的齐次多项式族。按层恢复出一份所有面共用的可行权重集合，验证两边完整来源的双向覆盖。不能用逐面的边际范围相同代替。没有复现上述论文的神经网络或自由曲面识别器。 |
| 面与边怎样送入模型 | [BrepLLM v2 §3.2](https://arxiv.org/html/2512.16413v2#S3.SS2) 和 [BrepEncoder](https://github.com/user-deng/BrepLLM/blob/main/alignment/brep_encoder.py) 对面、边、邻接联合编码。[数据读取器](https://github.com/user-deng/BrepLLM/blob/main/alignment/brep_text_dataset.py#L28-L76) 区分几何可见性与填充掩码。 | [Budget30.py](../checks/r30/Budget30.py) 仅按面积、边长分配采样并比较注册位置。固定采样总量后重分面仍会改变可见点。没有测出原模型准确率的变化。分类、描述分数与全域验收是不同目标。 |
| 孔边和修剪资格 | [周期参数域上的归属判断](https://arxiv.org/abs/2510.25159) 与[三维广义绕数](https://arxiv.org/abs/2504.11435) 分别研究面内和体内查询。[有理 Bernstein 范围界](https://arxiv.org/abs/1906.11037) 给出正性和范围证书的先例。 | 本文只处理明示环族、曲线与方向、正分母和闭域。任意噪声修剪、三维闭体内外、周期别名没有纳入定理。 |
| 最少需要几处证明整壳必超 | [经典 Helly 上界](https://arxiv.org/pdf/1706.05181#page=17) 和 [Helly systems and certificates in optimization](https://arxiv.org/abs/2111.05225) 已有凸集交与不可行证书框架。[不可约不可行子系统](https://arxiv.org/abs/1804.01327) 与 [MathOptIIS.jl](https://github.com/jump-dev/MathOptIIS.jl) 提供相邻问题及实现。 | 每区域的合格约束均由一个同向标量支配，先将任意多点缩成各区最紧点，才得到 $\min(n,d+1)$。$d+1$ 本身直接来自 Helly。新增检查对象是拼接连续有理曲面能否实现紧例。删去一项即恢复可行只保证包含极小，通常不能单凭该性质认定基数最小。 |
| 何时可以有限次零错误判定 | [一位量化阈值设计](https://arxiv.org/abs/1304.1969)、[量化观测下的集合估计](https://arxiv.org/abs/2311.00611) 和[比较器受限量化](https://arxiv.org/abs/2105.14464) 已研究分箱、阈值和误差。 | §6.2 在单一连续未知量、已知域、无灰区、单调响应和最近偶数下，把必要性归结为临界源的有限路径右邻域。只有在正确半格上恰好向右换档的真实地址才有效。仪器不能直接调阈值。 |
| 看回答再问是否更省 | [决策区域判定](https://arxiv.org/abs/1402.5886) 及 [hyperedge_cutting](https://github.com/personalrobotics/hyperedge_cutting)、[最坏与平均决策树成本](https://arxiv.org/abs/1309.2796)、[自适应与非自适应的差距](https://arxiv.org/abs/2208.03810) 已有相应问题。 | 原理上是先识别分支再选择相应比较。这里两种孔位对应两道不同的临界权重，给出一份真实地址表与同接口下的 2 问对 3 问证明。不能将随机输入的期望界直接当作该确定性最坏界。 |

## 2　最容易误读的结论

**两个证明位置与两次新测量不同。** 反向约束 $w_0+w_1=12/5$ 已知时，两个内点同时达标会给出 $w_0+w_1\le 211/171+1<12/5$，无须读取原件。另一例是同权而孔位未知，需从源端取得一次准确的域资格以及一次整微米位移。两者的起始信息不同。

**改变物理地址是关键。** 用面号和局部二进制坐标表达 $(23/88,57/299)$ 依赖精确的公共切线。若原来即可直接询问任意有理注册点，重分面没有省掉那一问。若最终位置只能舍入到有限物理二进制格，零灰区的保证会失败。三位是指定五面图的局部地址位数，还需面号、映射说明和求值精度。

## 3　新增反例核查

我方复核程序 [Boundary30.py](../checks/r30/Boundary30.py) 独立枚举五个面各 $7\times7$ 个内部地址，凹孔参数取 $a=b=d=1/16$。每种孔位有 214 处落在保留域。两组都取同权临界值两侧相差 $1/1000$ 的参数，各自一过一超。

| 圆心横坐标 | 两件整壳峰值，µm | 唯一不同的有效位置 | 读数 | 在圆周上 |
|---|---|---|---|---|
| $1/2$ | 4.996249 与 5.003749 | $(1/2,3/4)$ | 4 与 5 | 是 |
| $3/8$ | 4.995394 与 5.004603 | $(23/88,57/299)$ | 2 与 3 | 否 |

居中案例若禁止读取该圆周位置，其余 213 条位移均相同。两件修剪相同，任意资格查询也无法分开。这不否定原闭域合同。它说明只改一个地址的可用性就足以使原保证失效。反例没有排除其他分面、非原菜单的测点或直接询问权重。

## 4　检索边界

检索涵盖 Helly systems、infeasible subsystems、decision region determination、adaptive versus nonadaptive tests、quantizer threshold design、rational Bernstein bounds、B-rep partition invariance、trimmed surface containment 等关键词和主要论文题名。核查了 arXiv 题录、部分正文和 GitHub 可访问源码。Learn the Solid 的旧仓库地址在检查时返回 404，相关范围依据原文。BrepLLM 的对照只采用公开论文和可读的对齐代码。尚未查证更广泛的半无限优化、测量学和几何内核文献中的所有等价表述。
