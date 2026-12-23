# 第 38 轮的文献与实现对照

2026 年 12 月 23 日。对照[第 38 轮主文](Research-38.md)中的全局相容性、固定选集的反证规模与[整体不可行性补充稿](Global-38.zh.md)。查阅了 arXiv 题录及全文、原论文、GitHub 的相关实现。没有运行第三方项目。本文记录可核查的先例和当前判断，不作首创性声明。

## 1　三个量词不同的问题

| 问题 | 现有文献的覆盖 | 本稿的定位 |
|---|---|---|
| 每件事后都有便宜证据，能否事前对所有件都便宜？ | [Grossman 等，ITCS 2020](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2020.56)讨论实例成本与证据。[Cicalese 等](https://arxiv.org/abs/1309.2796)研究有限测试下的最坏费用与期望费用。 | 区别本身已有研究。第 37、38 轮的对象为具有共同几何约束的完整回答表，价格允许前缀缓存，优化零错误最坏路径。 |
| 固定每行所选测试，一套分配何时能排成一棵树？ | [Kothari、Racicot-Desloges、Santha](https://arxiv.org/pdf/1504.01339#page=3)给出 4-MAJ 的划分与确定性查询深度分离。[子立方划分与决策树的更大分离](https://arxiv.org/abs/1512.00661)说明便宜划分可与查询深度有很大差距。[Janota 和 Morgado](https://arxiv.org/pdf/2609.27874#page=4)用显式路径编码处理共享前缀。 | 第 38 轮同时给各行选无序测试集，要求每个混合子组都有可共同使用的非常量列，以此构造询问顺序。4-MAJ 基例沿用先例。未找到同时给出该组量词、固定分配的 $\max(2,k+1)$ 上界及本稿几何取等构造的来源。该检索结果不保证命题或证明此前没有出现。 |
| 允许重新选全部测试，要保留多少行才能证明所有低预算树都失败？ | [Bousquet、Hanneke、Moran、Zhivotovskiy，定义 2–3](https://arxiv.org/pdf/2005.11818#page=5)讨论对偶 Helly 数和空星数。 | 对深度受限的分类树类，这正是有限不可实现样本的证书问题。应使用既有术语。72 行例和 222 行例是特定几何表的极小不可实现集，不能用第 38 轮定理 3 替它们设全局上限。 |

**空星的对应。** 用查询的完整回答向量作输入，正确验收动作作二元标签，允许的深度 k 分类树作假设类。若删去任一行后都可实现，原表却不可实现，则拟合其余行的树在被删行上必误判，故单独翻转该标签可实现。反向同样直接。这里得到的是一份有限空星见证。对整个类取上确界才得到空星数。若存在物理限制，不能把任意重标记的表都当成可实现的曲面。

## 2　上界来自哪里

[低次多项式与决策树的关系](https://arxiv.org/pdf/2010.07405#page=1)已有明确表述。每条深度 k 的路径都是至多 k 个回答指示量的乘积。对删去任一行都可解的带标签表，分别拟合每个删行问题，把所得树的预测相减，可得到 N−1 个线性无关向量。若 N 大于 2，利用出现次数较多的标签还可恢复全部 N 个单位向量。这是[补充稿 §3](Global-38.zh.md)的维数上界。它是利用既有方法的短推论，尚未检到能确立该有限菜单计数式首发归属的直接文献。不能把多项式表示、矩阵秩或空星概念本身列为新发现。

固定选集版本的 k+1 则来自一个不同的注入。极小失败组内，删去一个仍保持混合的成员后新出现的公共分歧列，只可能被该成员漏掉。取某个枢轴行，其他这些成员需要不同的列，全部计入其最多 k 项的配额。这里 k 是选集大小，不能把总位数、树结点数或物理价格直接代入。

**与经典集合对不等式的关系。** 设极小失败组有 $n>2$ 行。若删任何一行仍混合，对每个 i 任选删行后出现的公共分歧列 $q_i$。则 $q_i\notin P_i$ 且 $q_i\in P_j$ 对所有 $j\ne i$ 成立。集合对 $(\{q_i\},P_i)$ 正好满足 [Bollobás 集合对不等式](https://arxiv.org/pdf/2307.14704#page=2) 的条件。因此 $\sum_i 1/(1+|P_i|)\le1$，从而 $n\le k+1$。这里每对的第一项是单元素集合，直接数不同列也能得到这个界。若有一行 z 是唯一的少数标签，删除 z 不再混合。对其余 $n-1$ 行得到的列两两不同，全属于 $P_z$，仍有 $n-1\le k$。这解释了为何计数步骤有经典先例，也说明将它用于带标签的判据时还需处理删行后变纯的情形。Lean 使用直接计数。

## 3　公开实现与可复用技术

- [AIMA 的 AC-3 和 revise](https://github.com/aimacode/aima-python/blob/master/aima/csp.py#L225-L259)给出失去支持即删去取值的传播模式。R38 将同一份完整回答的纯组打包，以位图检查每个外部行是否仍能共同分开。局部幸存不能保证全局可行。
- [STreeD 论文](https://arxiv.org/abs/2305.19706)与[缓存实现](https://github.com/AlgTUDelft/pystreed/blob/11cdc8d029242fda7fc0142e628c3a602c3328a9/src/solver/cache.cpp#L6-L57)表明分支、数据子集缓存和下界存储已有成熟先例。[BRANCHES](https://arxiv.org/abs/2406.02175)和[它的分支实现](https://github.com/Chaoukia/branches/blob/140e4de0aa5ed80979aa4902383a8ac190b37eb1/src/branch_binary.py)提供了 AND/OR 搜索的另一种参照。R38 没有复现全部外部优化器，计时比较的是同仓库的程序。
- [BooFun 的证书复杂度实现](https://github.com/GabbyTab/boofun/blob/ab26bfac1c04fa0e8b08b0ac93dfd277477e74d1/src/boofun/analysis/complexity.py#L324-L385)可用于布尔输入的逐件基准。连续来源压缩、未确认位置及共用标定需要额外证明。

检索主题覆盖 decision tree instance complexity、DFEP、common test and shared prefix、subcube partition、unambiguous certificates、hollow star number、dual Helly number、coVC dimension、minimal unrealizable samples、polynomial degree、bounded-depth tree consistency、Bollobás set pairs 和 cost-sensitive decision tree caching。相关方向存在不同术语；未穷尽所有期刊、预印本、专利和私有代码。
