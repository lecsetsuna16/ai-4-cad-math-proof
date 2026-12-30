# CAD 几何信息恢复与编辑记忆

**给定一种几何表示，哪些测量和设计依赖必须保留，才能在编辑之后仍然答对指定问题？**

本仓库供独立审计使用，收录六十五轮 AI 辅助研究稿、Lean 4 源码和有限算例。论文均为工作稿，未认定首创性，未经过同行评审或工业验证。算例包括解析构造和由公开 CAD 数据派生的曲面记录。

[第 31–38 轮导读](papers/Guide-31-38.zh.md) · [第 38 轮先例](papers/Prior-art-38.zh.md) · [第 24–30 轮导读](papers/Guide-24-30.zh.md) · [第 30 轮先例与复核](papers/Prior-art-30.zh.md) · [第 15–22 轮导读](papers/Guide-15-22.zh.md) · [第 1–14 轮导读与勘误](papers/GUIDE.zh.md) · [English audit guide](AUDIT.md) · [定理索引](DECLARATIONS.md) · [验证记录](evidence/axioms.jsonl)

## F5 · 修剪有理曲面的可证转换与相切障碍

[复算入口](fusion/f5/README.md) · [原稿](fusion/f5/Research-F5.md) · [独立审计与补充证明](fusion/f5/audit/Audit.md) · [适用范围](fusion/f5/Open-F5.md)

独立于下列六十五轮编号的专题。给出原生底面提取、指定圆环的精确分片和相切反例。反例要求精确覆盖同一曲面，有限张解析图在闭域处处满秩。另附 40 组合成算例、默认分带接收器修复、独立复算和降低同步四图次数的备选构造。本专题单独运行，不计入下方主线的索引与验证数。

## 第 55–65 轮 · 全部固定次数的奇偶配对与六次最优密度

[十一轮导读](papers/Guide-55-65.zh.md) · [第 65 轮短报](papers/Note-65.md) · [证明](papers/Research-65.md) · [独立复核和文献对照](papers/Prior-art-65.zh.md) · [独立程序](checks/audit65/README.md) · [适用边界](papers/Open-65.md)

在指定的双三角 Bernstein 表上，提前购买一份标量读数清单，随后任意指定查询位置。各项误差独立有界，逐点解码不得放大最坏误差。固定第一轴次数 $p\ge2$ 并令第二轴次数 $q$ 增长，最少行数的首项为 $C_p(p+q)^{3/2}$。偶数次与后一阶奇数次共享首项常数。一般公式为可从两边逼近的变分表述。六、七次的常数约为 **3.283748382436**，任意非等距表的下界使用计算机辅助证明。

有限双六次例中 169 行恰需 154 行，允许直接读母高度时只需 49 项。第 65 轮的九条 Lean 引理只覆盖部分推理。新增的复核程序从 58 项校正独立构造分割，另给出有限高斯窗口内点数的显式界。

~~~sh
python -B tools/replay.py 65
python -B checks/audit65/density.py checks/r65/R65
node tools/index.mjs
~~~

## 第 51–54 轮 · 复杂曲面的接缝、全局有效性与稳定恢复

[四轮导读](papers/Guide-51-54.zh.md) · [第 54 轮研究稿](papers/Research-54.md) · [已有研究对照](papers/Prior-art-54.zh.md) · [13 组精确结果](checks/r54/evidence/fees.csv) · [独立复核](checks/r54/README-54.md)

同一条空间边可以对应不同的面内轨迹。给定两侧曲面，如何区分走速不一致、必须重画的轨迹，以及即使重画也达不到的误差要求？几何部分从整条缝的导数推进到整壳点对覆盖。稳定恢复部分证明，在七五次矩形网的指定双三角读数中，保留完整表的最优最坏误差放大恰需 **72 行**。若母网可直读，只需 48 行。所有新测试均为合成算例。

~~~sh
python -B tools/replay.py 54
python -B tools/replay.py 51 52 53 54
node tools/index.mjs
~~~

第 53、54 轮的整壳复验需要 NumPy。四轮合计新增 38 条 Lean 声明，均为局部引理。手证、程序验证和形式化范围见各轮文末。

## 第 50 轮 · 修剪面接近到多少，才能共用验收结论？

[第 45–50 轮导读](papers/Guide-45-50.zh.md) · [第 50 轮研究稿](papers/Research-50.md) · [先例与边界](papers/Prior-art-50.zh.md) · [接缝反例](papers/Seam-50.zh.md) · [复算](checks/r50/README-50.md) · [Lean](proofs/Trim50.lean)

在同一个合成面上，52 条弦按固定弦弧比分配时，保留点集误差至少 12.87679 µm。按局部物理误差分配同样的 52 条弦，误差上界降至 4.652054 µm。固定二分规则下，5 µm 目标恰需 52 条。另一个刚好合格的圆孔例中，任意有限内接多边形都会引入超差点。空间近似和判定复用需要分别核验。

![物理误差与分段成本](checks/r50/Figure-50.svg)

~~~sh
python -B tools/replay.py 50
python -B checks/r50/Check-Seam-Jets.py
python -B tools/replay.py 45 46 47 48 49 50
~~~

## 第 44 轮 · 只保留七处验算，能否控制整面漏差？

[第 39–44 轮导读](papers/Guide-39-44.zh.md) · [证明和模型](papers/Research-44.md) · [先例对照](papers/Prior-art-44.zh.md) · [两张改进清单](papers/Seven-44.zh.md) · [Lean](proofs/Summary44.lean) · [复算入口](checks/r44/README-44.md)

一张双孔双二次曲面由两个共享权重和一个角点高度共同决定。在指定前缀和量化历史下，若允许通过摘要的曲面至多漏掉 **10 nm** 超差，连续选址恰需 **7 处**。下界用 56 个真实可行的超差来源排除所有六处方案。摘要保留的是验算条件，无须购买七次仪器读数。允许漏差的摘要仍需安全裕量才能用于严格放行。

| 版本 | 地址分母 | 保留处数 | 最坏漏差上界 |
|---|---:|---:|---:|
| 研究稿 | 64 | 7 | 9.947647 nm |
| 补证 A | 64 | 7 | 9.230996 nm |
| 补证 B | 256 | 7 | 8.965324 nm |

三套清单都已按有理数复核，处数最少与七处内漏差最小是两个问题。一般三维 NURBS 的最小摘要仍未解决。

~~~sh
python -B checks/r44/Check-R44-Seven.py
python -B tools/replay.py 44 --quick
python -B tools/replay.py 39 40 41 42 43 44
~~~

## 第 38 轮 · 每件都能用两问证明，为什么事先要准备三问？

[第 38 轮研究稿](papers/Research-38.md) · [全局充要条件](proofs/Common38.lean) · [反证规模上界](proofs/Width38.lean) · [小型可运行包](checks/r38/Mini-38.zip) · [复算说明](checks/r38/README-38.md)

给每个可能的原件同时选好一组付得起的测试。若任一混合了合格件和超差件的子组都能找到一个大家共同购买、且回答有差异的问题，就可以安排正确的询问顺序。反向也成立。结论限于静态菜单、完整联合回答和单调的集合费用。

每行至多选 $k$ 项时，一套错误分配可由至多 $\max(2,k+1)$ 行反驳。若允许对每个子表重新选分配，反例规模会改变。[待复审补充稿](papers/Global-38.zh.md)给出 10 个位置、72 行和 222 行的两个例子及一般上界。这项补充目前只有手证和独立程序。

~~~sh
python -B checks/r38/Play38.py checks/r38/Example38.json 1 1
python -B tools/replay.py 38
python -B checks/r38/Check-R38-Global.py
~~~

[第 31–38 轮导读](papers/Guide-31-38.zh.md)按问题连接每轮的手证、Lean 和离线核验。请先核对[第 30 轮命题 3 勘误](papers/Erratum-30-31.md)、[双权重曲面的码和补证](papers/Sum-37.md)和[共同漂移的边界](papers/Drift-38.md)。

## 第 30 轮 · 每张面都可能合格，为什么整壳一定超差？

[研究稿](papers/Research-30.md) · [命题 3 正式勘误](papers/Erratum-30-31.md) · [离线交互图](checks/r30/Shell30.html) · [单独核验两份输入](checks/r30/Pair30.py) · [复算说明](checks/r30/README-30.md) · [Lean](proofs/Glued30.lean)

一块 200 × 100 mm 的开壳包含两个支撑面。圆孔居中时，整壳要满足 5 µm 同参位移公差，左右权重之和就不能超过约 2.112。若已知两者之和为 2.4，接收端联合两处位置就能证明整壳必超，单独使用任何一处都不够。这个证明无需新增现场读数。

把同一开壳表示为 2 面、3 面或 5 面，程序从共享的齐次控制状态恢复两个支撑区域及其联合约束。84 份合成输入中，18 份必过、24 份必超、42 份有同记录而结论相反的来源。丢弃跨面关系会漏掉 24 份必超条件。结果限于本文指定的曲面、裁域、共同权重与配准。

另一个同权任务只知道两种可能的圆孔位置。精确边界资格和有理位置可用时，自适应最坏 2 问，固定清单最少 3 问。[边界补测](papers/Prior-art-30.zh.md) 给出剔除一个圆周地址就失去判别能力的具体来源对。交互图请下载后在本地浏览器打开。

~~~sh
python -B tools/replay.py 30
~~~

## 从量化测量到等价表示

[第 24–30 轮导读](papers/Guide-24-30.zh.md) 将最低地址位数、在线测量数和事后证明长度分开。第 28 轮的三参数例 B 在严格复核下恰需 18 问，若来源预先保证远离门槛则恰需 16 问。第 29 轮在三个开发族的 30 份保真改写上重新找回原测量图。它们没有给出任意工业 B-Rep 的通用压缩率。

## 第 23 轮 · 已测 289 个位置，最坏还要补多少？

[空间测点论文](papers/Research-23.md) · [控制坐标补证](papers/Review-23.md) · [全部上下界](checks/Bounds-23.csv) · [复算说明](checks/README-23.md) · [Lean 证明](proofs/Width23.lean)

对两份指定的 N15 工单，假设真实归一权重和原 289 个位置的精确 XYZ 免费可见。当安全裕量为 0.25 nm，分别只开放一种精确读取接口时，固定与确定性自适应策略的最小最坏数量如下。

| 追加信息 | 最小最坏数量 |
|---|---:|
| 任意合法 UV 上的理想三维测量 | 14 个位置 |
| 控制网原始物理极点的完整 XYZ | 14 个控制点 |
| 控制网原始物理极点的单轴坐标 | 42 个分量 |

若新增空间测量只能精确到 1 nm，两个样例都至少需要 14 个位置，充分数量未知。若把两侧承诺裕量分别扩大到 5 nm、50 nm，两题都能用 13 个取整测点完成判类。某些具体历史可直接判类，新增成本为零。这些结论限定于上述数据与接口。

在根目录用 Python 3.11+ 复算九份结果和九条判定，另核对 798 个控制字段反例及两轮连续覆盖证据。

~~~sh
python -B checks/Test23.py
python -B checks/Review23.py
python -B checks/Cross23.py
~~~

## 第 22 轮 · 测完 289 个位置，还能漏掉超差吗？

[第 22 轮工作稿](papers/Research-22.md)研究两种测量盲区。两份原件的微小差异可能被取整抹掉，也可能在所有可测位置都精确抵消。在 N15 的 5 µm 工单上，构造的一张面整面误差至多 4.999750 µm，另一张面在保留区域内至少有一处误差达 5.000707 µm。它们在 17 × 17 个指定位置的理想三维坐标完全相同，真实权重也相同。

同一工作稿分别讨论区分给定两件、凭一份历史给整面签字，以及保证所有来源都能定案的代价。固定接口下的最少控制点数、有限候选库的最低 bit 数和连续族的充分预算分开列示。没有把这些边界外推到任意 CAD 零件。

[验算指南](checks/README-22.md) · [六条基础引理](proofs/Cut22.lean) · [五条路径与复核引理](proofs/Bridge22.lean) · [连续证书](checks/Kernel-22.json) · [有限库与全族的界](checks/BitRange-22.csv) · [样面来源](checks/SOURCES.md)

只验证第 22 轮的数值结果，在仓库根目录用 Python 3.11+ 执行下列命令。无需额外安装 Python 包。第一条命令在临时目录重建并比对 16 份结果。第二条核验半格修正、独立重放和 1,064 个新增反例。

```sh
python -B checks/Test22.py
python -B checks/Review22.py
```

## 第 13–14 轮 · 未知的三角形连接会改变什么？

[第十三轮](papers/Research-13.md)研究只保留单元角点时，多少编辑行程仍可保证测距精度。示例的误差目标为 ±0.05 mm。只读取顶点，放平 10% 时全部距离查询有保证，放平 12% 时已存在反例。分界依赖示例的斜率、片内二阶导数界、顶点误差和编辑定义。[补证和勘误](papers/Errata-13.md)另行复核了第十至十二轮的假设。

[第十四轮](papers/Research-14.md)加入一个必须参与剖分的内部点。五点例子只有三张合法网格，在指定点的距离为 0、0.08 和 0.08 mm。共同回答 0.04 mm 即可满足 ±0.05 mm。若要回答每个空间位置，最小最坏误差上升到 2/7 mm。选择一张完整合法网格的限制会改变误差界。

[第十三轮交互图](checks/Transfer-13.html) · [第十四轮交互图](checks/FivePoints-14.html) · [先行工作与待核验问题](papers/Prior-art-13-14.zh.md)

在仓库根目录使用 Node.js 复算两轮的代表性案例。前两条分别核验临界值与五点证书，最后两条分别求单点和全域结果。

```sh
node checks/Phase-13.mjs --check checks/Phase-13.json
node checks/Verify-14.mjs
node checks/Solve-14.mjs --query regression 0 0 0 10.24
node checks/Solve-14.mjs --pyramid regression
```

## 第十二轮 · 曲面选测

在边界固定、内部仅有六个独立样条系数的斜板上，三条平行测线各取两个点，就能从误差不超过 ±0.01 mm 的点到材料距离读数，恢复一张近似曲面。对任意空间点，恢复前后的材料距离差不超过 0.04172 mm。改变结点位置和间距后，重新选测的上界为 0.04492 mm。

在规定的扫描平面内，即使允许根据上一次读数选择下一点，五次仍不足以保证 ±0.05 mm。最少次数的结论依赖已知样条空间和误差模型。放宽起伏尺度后，两个深度不同的凹坑可以在整个扫描平面上给出相同的距离读数。详见[第十二轮 §5、§7、§9](papers/Research-12.md)。

[下载交互示例后离线打开](checks/Sections-12.html) · [几何先验](checks/Sections-12.json) · [选测方案](checks/SectionProof-12.json) · [回放与误差界](evidence/Decoder-12.jsonl)

在仓库根目录使用 Node.js 即可复核这一轮的计算部分。

```sh
node checks/VerifySections.mjs
node checks/DecodeSections.mjs base 2.446,2.567,2.427,2.450,2.559,2.410
```

## 编辑依赖为何重要

两份设计的 Bézier 控制网可以逐点相同。下压 0.400 mm 后，一份设计允许中心高度在 10.050–10.070 mm 内变化，另一份因驱动尺寸锁定而无解。增加当前曲面测点无法恢复已经丢失的驱动角色。[第九轮 §4](papers/Research-09.md) 给出方程。审计时要区分无合法解、合法解之间差异过大和观察者信息不足。

## 阅读顺序

| 轮次 | 原稿与审计对象 | Lean 声明数 |
|---|---|---:|
| 01 | [固定基函数与可辨识性](papers/Research-01.md) · 依据原推导重整，只有手证 | 0 |
| 02 | [转换损失与带误差补测](papers/Research-02.md) · 标量判据、模型不确定性 | 33 |
| 03 | [编辑后的持久记忆](papers/Research-03.md) · 乘积条件与可逆编辑 | 56 |
| 04 | [两分支精确计费与独立重证](papers/Research-04.md) · 定理 B 的文献归属修订 | 52 |
| 05 | [幂等编辑与集合覆盖](papers/Research-05.md) · 单个固定读数的可解性 | 45 |
| 06 | [两个读数与顶点覆盖](papers/Research-06.md) · 检查几何构造如何实现归约 | 29 |
| 07 | [两片连续回缩](papers/Research-07.md) · 多对一时的匹配竞争 | 35 |
| 08 | [表示、补测与编辑记忆](papers/Research-08.md) · 非平面曲面族的联合冲突 | 33 |
| 09 | [约束可行性与有限读出](papers/Research-09.md) · 一次命令、全部合法后继和分档刚性 | 25 |
| 10 | [编辑后的三维距离与编码成本](papers/Research-10.md) · 命令可见、导出字段与临界公差 | 27 |
| 11 | [自动选择有噪声的几何测量](papers/Research-11.md) · 圆柱开口、两次预定测量的最优误差 | 32 |
| 12 | [B 样条内部起伏与漏检](papers/Research-12.md) · 物理距离、测量下界、曲面解码 | 24 |
| 13 | [角点、未知连接与编辑分界](papers/Research-13.md) · [第十至十二轮勘误及补证](papers/Errata-13.md) | 21 |
| 14 | [内部必用点与整件误差](papers/Research-14.md) · 合法剖分、单查询与全域恢复 | 21 |
| 15 | [表示不足时的最少补问与测距价格](papers/Research-15.md) | 22 |
| 16 | [带孔壁历史样点的下一次选测](papers/Research-16.md) | 18 |
| 17 | [带修剪边界的 NURBS 外壳](papers/Research-17.md) | 11 |
| 18 | [共同历史与验收盲区](papers/Research-18.md) | 11 |
| 19 | [连续上界与合格件早停](papers/Research-19.md) | 6 |
| 20 | [未知权重的三维回执与联合证明](papers/Research-20.md) | 7 |
| 21 | [同历史异判件与自适应选点](papers/Research-21.md) | 6 |
| 22 | [理想测量的盲区、量化与补充信息](papers/Research-22.md) | 11 |
| 23 | [安全裕量与最少新增测点](papers/Research-23.md) · [控制字段补证](papers/Review-23.md) | 6 |
| 24 | [自适应与固定测点的最坏成本分离](papers/Research-24.md) | 8 |
| 25 | [参数化对寻址和保留证据的影响](papers/Research-25.md) · [指定图补遗](papers/Addendum-25-in-26.md) | 8 |
| 26 | [事前设计测量图](papers/Research-26.md) | 8 |
| 27 | [三个耦合参数的最坏问数](papers/Research-27.md) · [15 位 18 问补遗](papers/Addendum-27-in-28.md) | 11 |
| 28 | [两条测量带共同校正干扰](papers/Research-28.md) | 13 |
| 29 | [等价改写与舍入顺序](papers/Research-29.md) | 10 |
| 30 | [带孔开壳的整域联合验收](papers/Research-30.md) · [先例与边界](papers/Prior-art-30.zh.md) | 10 |
| 31 | [带定位误差的安全测点](papers/Research-31.md) · [重放](checks/r31/README-31.md) | 44 |
| 32 | [双通道测量与公共干扰](papers/Research-32.md) · [重放](checks/r32/README-32.md) | 13 |
| 33 | [多干扰的区间投影](papers/Research-33.md) · [重放](checks/r33/README-33.md) | 19 |
| 34 | [关联先验与分块](papers/Research-34.md) · [重放](checks/r34/README-34.md) | 13 |
| 35 | [闭环约束与投影缺口](papers/Research-35.md) · [重放](checks/r35/README-35.md) | 11 |
| 36 | [变矩阵与双权重曲面](papers/Research-36.md) · [重放](checks/r36/README-36.md) | 12 |
| 37 | [未知修剪与联合选测](papers/Research-37.md) · [重放](checks/r37/README-37.md) | 18 |
| 38 | [预算相容性与反证规模](papers/Research-38.md) · [重放](checks/r38/README-38.md) | 9 |
| 39 | [连续来源与有限决策证据](papers/Research-39.md) · [重放](checks/r39/README-39.md) | 5 |
| 40 | [误差、未知裁域和位置资格](papers/Research-40.md) · [重放](checks/r40/README-40.md) | 9 |
| 41 | [共同平移与周期曲面](papers/Research-41.md) · [重放](checks/r41/README-41.md) | 7 |
| 42 | [未知峰位的二维覆盖](papers/Research-42.md) · [重放](checks/r42/README-42.md) | 8 |
| 43 | [共享权重与分批查询](papers/Research-43.md) · [重放](checks/r43/README-43.md) | 12 |
| 44 | [双孔有理曲面的最小验算摘要](papers/Research-44.md) · [重放](checks/r44/README-44.md) | 10 |
| 45 | [三轴联合偏移与最少验算行](papers/Research-45.md) · [重放](checks/r45/README-45.md) | 11 |
| 46 | [七处表失效半径与工程去重](papers/Research-46.md) · [重放](checks/r46/README-46.md) | 8 |
| 47 | [逐位查询的交换定理和信息成本](papers/Research-47.md) · [重放](checks/r47/README-47.md) | 18 |
| 48 | [可逆坐标系与最坏读取系数](papers/Research-48.md) · [重放](checks/r48/README-48.md) | 9 |
| 49 | [带孔曲面的整面还原与误差包络](papers/Research-49.md) · [重放](checks/r49/README-49.md) | 8 |
| 50 | [精确底网、修剪误差与共享边](papers/Research-50.md) · [重放](checks/r50/README-50.md) | 10 |
| 51 | [共享拓扑、整边导数与闭壳反例](papers/Research-51.md) · [重放](checks/r51/README-51.md) | 11 |
| 52 | [全域分离与有限精度下的稳定恢复](papers/Research-52.md) · [重放](checks/r52/README-52.md) | 10 |
| 53 | [不给空间逆的全点对覆盖与删行证书](papers/Research-53.md) · [重放](checks/r53/README-53.md) | 10 |
| 54 | [保序重登记、受限修复与最少观测](papers/Research-54.md) · [重放](checks/r54/README-54.md) | 7 |
| 55 | [锚点与共同修正代价](papers/Research-55.md) · [短报](papers/Note-55.md) · [核验](checks/r55/R55/Verify55.py) | 3 |
| 56 | [局部可行与整环约束](papers/Research-56.md) · [短报](papers/Note-56.md) · [核验](checks/r56/R56/Verify56.py) | 3 |
| 57 | [固定字节预算与复验](papers/Research-57.md) · [短报](papers/Note-57.md) · [核验](checks/r57/R57/Verify57.py) | 3 |
| 58 | [控制网恢复的尺度](papers/Research-58.md) · [短报](papers/Note-58.md) · [核验](checks/r58/R58/Verify58.py) | 3 |
| 59 | [有效维数与验收任务](papers/Research-59.md) · [短报](papers/Note-59.md) · [核验](checks/r59/R59/Verify59.py) | 4 |
| 60 | [位置恢复与必要行](papers/Research-60.md) · [短报](papers/Note-60.md) · [核验](checks/r60/R60/Verify60.py) | 6 |
| 61 | [二次的统一选行](papers/Research-61.md) · [短报](papers/Note-61.md) · [核验](checks/r61/R61/Verify61.py) | 7 |
| 62 | [三次的错位支撑](papers/Research-62.md) · [短报](papers/Note-62.md) · [核验](checks/r62/R62/Verify62.py) | 6 |
| 63 | [四次的首项改变](papers/Research-63.md) · [短报](papers/Note-63.md) · [核验](checks/r63/R63/Verify63.py) | 6 |
| 64 | [五次共用内点](papers/Research-64.md) · [短报](papers/Note-64.md) · [核验](checks/r64/R64/Verify64.py) | 9 |
| 65 | [一般配对与六次最优密度](papers/Research-65.md) · [短报](papers/Note-65.md) · [核验](checks/r65/R65/Verify65.py) | 9 |

共 **120 份 Lean 主源文件、950 条具名定理声明**，包含辅助引理和特例。按文件只计一次。各轮旧日志会重编部分依赖，不能相加。每条 Lean 声明只保证在其所列假设下的结论。完整的复杂度归约、连续模型与证书之间的对应仍有手证步骤。

## 外部审计从哪里开始

1. 先看 [AUDIT.md](AUDIT.md)、[第 55–65 轮导读](papers/Guide-55-65.zh.md) 和[第 65 轮独立复算说明](checks/audit65/README.md)，选取一条可证伪的命题。
2. 对照 [Lean 声明及位置](DECLARATIONS.md) 逐项检查量词、必要假设、手证和形式化之间的连接。
3. 重点复核第八轮 §5.3 的中心高度漏项和第九轮 §6.4 的嵌套区间问题。保留了原说法与[勘误和手写补证](papers/GUIDE.zh.md)，欢迎检验补证是否充分。
4. 下载 [交互示例](checks/Pairing-08.html) 后可离线打开。示例仅展示第八轮的精确初始采样模型。

## 复现

全量核验需要 Lean 4.24.0、Git、Node.js 22+、Python 3.11+、NumPy 和 Z3。Lean 工具链由 elan 选择，Mathlib 与传递依赖锁定在 [lake-manifest.json](lake-manifest.json)。首次准备需联网取得公开依赖。请在仓库根目录执行。

```sh
lake exe cache get
lake env node tools/check-lean.mjs
node tools/check-examples.mjs
python -B tools/check-recent.py
python -B tools/replay.py
```

第一项准备 Mathlib 缓存。第二项在新的输出目录逐个编译所有项目模块，检查公理并比对记录。第三项复核第 1–14 轮的存档算例。第四项在临时副本中检查第 15–23 轮的代表性证据。第五项用 Python 重放第 24–65 轮的主要计算，运行时间较长。可在命令末尾追加指定轮次。`--quick` 在有短版的轮次上生效。版本、替代命令和各轮验收范围见[复现说明](AUDIT.md)。

## 资料范围

仓库保留研究稿中对先行工作的引用。第三方论文、原始 STEP 分片、私有 CAD 数据和编译器二进制均不随仓库分发。公开几何派生数据和上游许可见[来源说明](checks/SOURCES.md)。公开这些草稿是为了便于审查。审计结果请注明所用提交、具体文件、命题和可复核的证据。
