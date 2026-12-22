# R18　快速复核

先读 [第十八轮主文](../papers/Research-18.md) 的导读、§2、§4 和 §7。材料为合成数据，所有长度为 mm。建议在本目录使用 Node.js 24，PowerShell 7 或 UTF-8 终端。没有 npm 依赖。

## 最小公开文件集

只复制下面的文件到一个空目录即可规划下一问，后台不必在场。

- SectionMath.mjs、Shell-17.mjs、Net-17.json、Public-17.json
- Public-18.json、Domain-18.mjs、Poly-18.mjs、Field-18.mjs、Judge-18.mjs
- Select-18.mjs、Exchange-18.mjs、Mirror-18.mjs、Ask-18.mjs

~~~powershell
node Ask-18.mjs double
node Ask-18.mjs double '[11.094626]'
node Ask-18.mjs double '[11.111038]'
node Ask-18.mjs double '[]' L
node Ask-18.mjs capCollision
node Ask-18.mjs weak
node Ask-18.mjs weak '[]' plain
node Ask-18.mjs twin '[11.095,11.11]'
~~~

next 给出精确 UV 分数、登记的 XY、仪器、误差和绝对 Z 门。approxUV 和 thresholdApprox 只便于阅读。若现有记录两类都可能，请把新读数按顺序加入第二参数。spent 为已用的新增测量价，sourcePrice 单列。prior 是计划开始时的下界与上界，数组中 null 表示该次搜索没有相应上界。

Public-18.json 中 sites 是可动点清单，range 是局部位移半宽。take 使用公共观测列表的前若干条，extra 追加真实报告。默认所有列独立，atMost 是最多几列非零。sourceSame 在两列间加入有来源的精确等式。普通程序只支持第 18 轮主文规定的负象限块内部点，twin 另用对径稀疏分支。不要把未建模输入当成相容。案例名称是查表键，选点分支读取几何、历史、可动集合及约束。test1 至 test8 是留出题。

## 生成与检查

以下顺序保留包内原证书，把新结果放在新文件。若要改题后联动重建，请在自己的副本中，把 Plans、Propose 的标准输出分别改存为 Proof-18.json 和 Choices-18.json。标准错误流是计时或审计摘要。

~~~powershell
node Plans-18.mjs > proof-again.json
node Propose-18.mjs > choices-again.json
node Check-18.mjs > examples-again.json
node Independent-18.mjs > independent-again.json
node Audit-18.mjs
node Grade-18.mjs > comparison-again.json
node Replay-18.mjs > trace-again.json
node Diagram-18.mjs > figure-again.svg
~~~

- Proof 是公开求解器产生的价格、连续证书及自动候选。Audit 逐条回放反例并检查少问一项的排除证据。Independent 不调用主求解器，独立枚举和直接二维检查可能需要约一分钟。
- Sealed-18.json 只给后台使用。Check 与 Replay 通过 Cox-18.mjs 从原控制网读取。Examples 是给定反例及额外反例。Choices 在读取留出题真值前生成，Comparison 记录两种误差报告路径，Trace 记录在线过程。
- Research-17.md 只作为公式来源，上一轮全套文件另见原交付。新 Lean 文件独立编译，工具链说明见主文 §9。
