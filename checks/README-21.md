# 第 21 轮复算指南

先读[主文](../papers/Research-21.md)。建议在副本中复算，部分命令会重写统计、图表或证明文件。全部 .gz 为 UTF-8 JSON，可用 Python 的 gzip.open(path,'rt',encoding='utf8') 和 json.load 读取。禁止用 python -O 跳过断言。算法哈希按解压后的原始字节核对，不要自动替换源码换行。

## 一　不安装优化器，直接检查数学证据

下列命令只需 Python 标准库。实测 Python 3.12.16。在解压后的目录运行。

```powershell
python -B Check21.py
python -B Covers21.py
python -B Replay21.py
python -B Summary21.py
python -B N15audit21.py
python -B Compare21.py
```

- Check21 从物理结点的 Cox–de Boor 递推重建指定地址的基函数。它复核 1613 个方向和 305 份搜索结果，未调用搜索程序。加 --full 会再计算全部 65297 个候选位置的评分并独立检查最优下标，约数分钟。
- Covers21 复核连续放行，N05 真实读数的上界 49981 nm，锚点虚拟读数的上界 49985 nm。N01 三份两问上界依次为 4995、4998、4995 nm，N09 为 49987 nm。该程序复用包内 Audit20 解码例程，旧 Witness 只在离线模块中装载。Covers-21.json 中每个叶节点依次记录物理片号、二分路径和非零转移项。地址的分子由两个整数给出，分母 65536。乘子存成分子，分母也是 65536。
- Replay21 核对原四问后 38 条补充诊断、N15 补问回放和 397 条补充方向。Summary21 读取 ExactNull-21，复核 24 对理想位置严格重合的修正结果、59 份静态异判及 28 份冻结账单。N15audit21 重算两份菜单下旧单点和四点反例，按逐步首个分歧检验直接拒收。Compare21 重算 Status、Route、Supplement 和 Exploratory。后者单列，未参与七臂比较。
- 完整理想重合反例的恢复方法见 Summary21 的 null。先取 Extra-21 的相应端点，用 ExactNull-21 中 repair 列出的 [索引,十六进制分子,十六进制分母] 覆盖对应 h 分量，保持锚点 p 不变。精确分数可能很大。重新生成用 python -B Null21.py，直接复核用 Summary21.py。

## 二　运行选择器

需要 NumPy 2.3.5、SciPy 1.16.3，建议使用 Python 3.12。请设置单线程 BLAS 和 OpenMP。不要设置旧的 ROUND20_SINGLE 环境变量。

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -B Ask21.py 6d00022c2b
python -B Ask21.py 6d00022c2b '[[32768,38048],[6839,2787,-2597]]'
python -B Ask21.py 6d00022c2b --vectors
```

第一条应返回 Q、32768、38048 及两件异判候选。第二条应返回 conditional-pass 和十个叶块。真实签字必须确认报告来自同一合法源件。第三条输出整数向量，仅供研究复查。包标识只在调用边界选公开题面，选择器本身不收工单号。可给任意公开菜单内的历史和 --rule B、C、S、Q、P、R、F 之一。默认 F，也允许在已付费四问后请求下一条建议，额外建议不自动计入冻结的四问预算。R 以原序前两问开局，F 从第一问就查异判。

- [Protocol-21.md](Protocol-21.md) 是主策略冻结说明，[Frozen-21.txt](Frozen-21.txt) 记录四个新增控制模块和依赖。Public-20 的 jobs 字典只含可见帧及可由其算出的先验信息。每个 geom 对应 charts、周期标志、T 以及公开菜单。合法地址的归属采用原应用协议。
- 每个锚点或端点存为 [h,p]。与主文相对应的无量纲偏移是 h 除以 2^44 及 p 除以 2^36，真实权重为 V 乘 (1+h/2^44)，欧氏位置为 Q 加公差乘 p/2^36。所有分量以物理极点编号。prefix 的整数下标指向题面自己的 addresses。Evidence-21 的 good、bad 为沿齐次线段的有理前段末端和尾段起点。peak_nm 是失败见证位置的误差向下取整，只给全域最大值的下界。anchors 和 endpoints 均为构造件，不能当作实际原件。
- Ledger-21 存逐问回执、每步证明与已发生的分歧，证据 bank 只在同一题面、完全相同的历史内复用。Jobs-21.csv 有 3360 行，Steps-21.csv 展开四问上限时实际发生的读数。Bills-21.csv 的 split、split_segments、anchored_directions 依次统计端点分离、同段好坏区间分开、假如收到锚点回执可排除整方向。不要当成实际超差命中或全局通过数。selection_s 含实际缓存命中，search_s_cold 是按前缀重计搜索，不能把两者再加一次。
- 服务进程持有真实回执。Run21 只向它请求已经选定的地址。无外部目录时，独立子进程逐个核对打包记录的地址，只有与封存顺序相同才能返回那次报告。收件端不读取证据库作选择。离线核算、见证和比较程序可以读完备记录。

## 三　预算表与整条重放

```powershell
python -B Run21.py
python -B Bills21.py
python -B Emit21.py
python -B Covers21.py
python -B Hold21.py
python -B Explore21.py
python -B Extra21.py
```

Run21 重排全部 60 份到达新检查器的题面，七臂采用各自历史。重放大约 4 至 5 分钟。无参数模式对比记录和方向证据，不重写原始回放文件。跨平台 LP 若给出不同等价极点或候选，封存服务可能在地址不符时停止，不能拿错前缀填数。标准库独立核验已交付证据不依赖 LP 的确定性。Hold21 是冻结后构造的小型联动题，三个地址依次对应 U、G、V。Explore21 是单独冻结的事后试验。Extra21 的额外真实调用单列诊断，未入主账单。

如拥有原公开 N 系列应用项目，可将 mathcad 根目录作为 Run21.py、Explore21.py、Extra21.py 的唯一参数。所有试验在解压目录执行，指定 -B。该模式实际调用本地来源服务，并写入本包的新回执。无此项目仍可以从封存回执完成以上检查。Replay21.py 和 Null21.py 也可加该参数，额外调用原始写码器从公开 G/W 和构造向量复编。N15audit21.py 可选参数为含 N15-20.csv 的原复核目录。费用只按原有 Q/E 及完整回传口径，回退费表在 Invoice-20 中，额外算法计算和证书本地保存不折算 token。

## 四　Lean

在仓库根目录运行 `lake env node tools/check-lean.mjs`，使用锁定的 Lean 4.24.0 和 Mathlib 核验[证明源码](../proofs/)。历史日志见 [Verification-21.txt](../evidence/Verification-21.txt)。有限定理不代替连续几何的手证或计费复核。
