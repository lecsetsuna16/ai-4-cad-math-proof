# 第十九轮复算

[主文](../papers/Research-19.md)和[逐几何结果](Groups-19.md)均为 UTF-8。所有命令在本目录的独立副本中运行。Node.js 24.24.0，无 npm 依赖。计算仅使用这里的公开模型及合成数据。若想保留原始计时和哈希，请先复制解压目录再重算。

## 最小重放

```powershell
node Ask-19.mjs overlap
node Ask-19.mjs overlap 11.088879
node Ask-19.mjs overlap 11.088879 11.089663 --proof
node Ask-19.mjs tiny
node Ask-19.mjs test4 --guard
node Ask-19.mjs contradiction
```

前两次输出 both 及下一问，第三次 pass，后面依次为 pass、pass、conflict。传给命令行的数是按公开顺序返回的绝对 Z，单位 mm，最多六位小数。旧三问等初始记录已在题面。默认无承诺。只有来源确保真值在两侧承诺区时才可给 --guard。--budget=2 限制新增问数，不能输入早已终止后的报告。--proof 输出额外的二维证书尝试，若它超出细分上限，另一个已完成的解析证明不受影响。CLI 默认不生成任何评测真值。不支持把不明点云、任意 NURBS 文件或隐藏原件交给它。

### 题面

--public=文件名 允许替换 [Public-19.json](Public-19.json) 的题面。族名 R19-Z，长度 mm，参数域及网固定。每题用 base 引用 Public-18 的无镜像题，或给定以下字段。

- sites 是从零开始的 [i,j] 清单，两个下标在 9 到 15，最多四项。range 是对称移动幅度，0 至 0.30。atMost 可限制同时移动的点数。sourceSame 仅用于两局部量已证明相等的题。
- global 给 a、b 各自的已知闭区间。prior 还要求二者范数不超过 0.24。当前程序的多面体裁剪要求有效历史已使该圆盘约束冗余，否则数值未决。
- trim 取 0 至小于 1。history 是 [u,v,Z,仪器] 数组。L、H 误差含舍入，位置精确。anchor 为公开的完整参考向量，用于预排问题和候选验证。本包新题参考是全局盒中心及零局部值。它不约束原件，建议给一个在初始分支内的参考。十进制请写普通小数字符串带前导零，分数用 p/q。
- 默认输出中 upper 为全体剩余设计的保守上界，strict 表示开端点。good、bad 为找到的完整见证，outer 是主文 §2.3 的未改动对径点。非圆环沿主文 §2.1 定义，所有输出 UV 和界尽量用有理数。前缀 both 表示确有异判，numeric 表示计算不足，outside-promise 表示承诺已被排除。预算用尽与数学不可辨别分开。

## 证书、反例和图

```powershell
node CheckNet-17.mjs
node Examples-19.mjs
node Independent-19.mjs
node Atlas-19.mjs
```

Examples 写 [Proofs-19.json](Proofs-19.json)。每个 book 的块路径是四进制字符串，每层数字为 2 乘 y 方向的高半区标志再加 x 方向的标志。单元素项严格在裁外，否则第二元素是非负乘子。Independent 重新求半空间交点并从原网经 blossom 重构各叶，预期 totals=41、leaves=254、signs=16767。Atlas 生成 [三帧区域图](Atlas-19.svg)和 [逐块上界](Atlas-19.json)，预期未排除块数为 60、27、0。图中坐标为 x=-4u、y=-4v，放大局部支撑片，非世界 XY 的等比例图。输出只用于解释与复核，不回流到选点。

## 评测

```powershell
node Evaluate-19.mjs
node Metrics-19.mjs
node Audit-19.mjs
```

Evaluate 只在离线读取 Sealed-18、Sealed-19，使用独立 Cox–de Boor 后端。可在命令后列出少数题名，只写 Partial-19.json，不动整套回执。整套回放写 [Runs-19.json](Runs-19.json)，本机约一分钟。Metrics 生成 [逐组表](Groups-19.md) 和 [CSV](Results-19.csv)。Audit 额外核验冻结的程序 SHA-256、回执、边界、所有放行终点的二维上界。请保持源文件原有字节和行尾。预期 321 条无承诺路径，其中 171 条也符合承诺，164 与 124 个放行终点，终点顶点累计 3287，附加上界未决为 0。默认回放包含读完后才看得到的后缀，只有离线对照使用。

- plans 给 32 对地址。rows 中 nm 是按计划的纳米整数，wire 是每问请求和报告的紧凑 JSON 字节数，netBytes 是完整回退载荷，hit 为首次实测下限超过真实工单线的问号，0 表示未命中。z 和 label 仅在评测端出现。raw 与 guard 以零问为首，按顺序记录结论、顶点数、向上取整的上界（单位十亿分之一 mm）、主上界访问节点数、严格标志和缓存前缀的计算微秒。初始判定另做，首项微秒填零。
- CSV 的 early、end、lip 分别为收到证书即停、预算末验收、锥界对照。both、numeric、disabled 区分异判、数值未决和对照未启用合格证书。sharedProofMs 按路径分摊相同前缀的实际计时，会重复计缓存，不能相加当墙钟。firstAvg 只对停机前直接命中的超差路径计算。分位用最近秩。统计中 H 单价 2，完整回退 64，未计共享程序或先验建档费用。重跑时计时字段会变。
- Audit 校验哈希的是 Plan、Judge、Domain、Bound 四个 R19 模块。独立检查器与 Audit 覆盖范围不同，前者不依赖上述模块，后者复用参数多面体，详见主文 §7.3。

## Lean

Lean 4.24.0，Mathlib v4.24.0 修订 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。包内有 [Safe19.lean](../proofs/Safe19.lean)、依赖 Pack18.lean 和逐项 [验证日志](../evidence/Verification-19.txt)。未打包 Mathlib 与 Lean 二进制。若已有配置好的对应 Mathlib 工程，在两份 .lean 所在目录并让 LEAN_PATH 包含当前目录及工程依赖，按顺序运行

```powershell
lean -DwarningAsError=true -o Pack18.olean Pack18.lean
lean -DwarningAsError=true -o Safe19.olean Safe19.lean
```

从仓库根目录运行 `lake env node tools/check-lean.mjs`。形式化边界见主文，日志中 7 条来自上一轮，新增 6 条。
