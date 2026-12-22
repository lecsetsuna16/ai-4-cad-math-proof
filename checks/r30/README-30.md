# 第 30 轮复算入口

从仓库根目录可运行 `python -B tools/replay.py 30`。下文的 Python 命令从 `checks/r30/` 的副本执行。

[研究稿](../../papers/Research-30.md) · [交互示意](Shell30.html) · [逐件表](Panel30.csv)

在本目录的副本中运行。Python 3.11 以上标准库，保留断言，不用 -O。测试在当前目录下新建临时子目录，不改首遍文件。不需要 CAD 软件、模型、联网或外部服务。

## 最短入口

~~~text
python -E -B -X utf8 Pair30.py Input30.json 10 12
python -E -B -X utf8 Pair30.py Input30.json 35 10
python -E -B -X utf8 Pair30.py Input30.json 35 70
python -E -B -X utf8 Test30.py --quick
~~~

输入为匿名数组，索引从 0 开始。第一对同一个受约束开壳，分成 2 与 5 面，输出包括覆盖对应、凸组合和两处拒收证据。第二对局部允许范围相同，整壳约束不同。第三对移动孔位。也可以给 Pair30.py 一个或两个单壳 JSON 路径。模板外输入返回未证或格式错误，解析器只面向提供的可信研究格式。

~~~text
python -E -B -X utf8 Test30.py
~~~

完整复算会先核对三个封存摘要。仅放入匿名题面与三个求解模块，重新求解全组，再读生成参数、运行独立检查器、地址分析、反例与采样对照，最后复算两份给定补测。第二次运行应与 [Run30.txt](../../evidence/Run30.txt) 在数学结果上相同，时间随设备而异。单独执行生成器和实验脚本会在其所在目录写同名数据文件，建议使用 Test30.py 统一重放或在副本中单跑。

## 文件和证据

- [Protocol30.md](Protocol30.md) 和 [Before30.zip](Before30.zip) 是正式变体生成前的规则、输入生成器及求解代码。[First30.zip](First30.zip) 为冷启动封存。Dev 开头文件是开发组。给定补测原归档为 [R30-checks.zip](R30-checks.zip)。仅运行已检查的归档脚本，测试前会核摘要。
- [Input30.json](Input30.json) 存顶点、三维齐次有理边、注册平面曲线、按面局部曲线、有向使用、外内环、注册矩形和共享齐次控制状态。单位 µm，XY 注册坐标每单位等于 100000 µm。顶点高度由关联边诱导。每片 register 给四个数 x0,x1,y0,y1，局部参数以两个端点之间的仿射插值映到注册 XY。每层 net 行按 u 索引 0–4、v 索引 0–3 排列，v 先变，分量为 D、XD、YD、参考 ZD、竖向位移乘 D。各片共用同一份层重心向量。边曲线为每分量的升幂系数，plane 和局部 pcurve 顺序为两个分子及分母，xyz 为真实 XYZ 的三个分子及分母。每个 loop 项按边 ID、符号、局部曲线排列。符号只改变行走方向。
- [Shell30.py](Shell30.py) 自动分组并核对边、环、控制关联。[Judge30.py](Judge30.py) 联立全部共同参数。[Solution30.json](Solution30.json) 按相同索引输出。min_range 是整壳最小可能最大偏差的夹持，maximum 是其最大值，均为 µm。high 和 pass_vertex 是输入层上的稀疏凸组合，索引从零开始。proof 的条目为支撑编号、必要权重上限、全局 x、y。
- [Overlay30.json](Overlay30.json) 的每项含两输入序号和比较结果。cells 给两个面的索引、交矩形四端与维数，再与共有真实域相交。forward 和 back 是整网层的双向凸组合。Key30.json 仅用于离线评测，不给求解端。
- [Independent30.py](Independent30.py) 不导入求解器或生成器。核验 84 份输入与 122 个比较。[Attack30.py](Attack30.py) 生成拓扑、符号、控制、尺度等破坏样例并检查双根。[Budget30.py](Budget30.py) 仅比较面积和长度驱动采样，采样数不参与全域证明。
- [Gates30.py](Gates30.py) 从公开响应反求切线。[Plan30.py](Plan30.py) 给有限终止的查验和有限网具体异判对。[Visible30.json](Visible30.json) 是缺修剪子任务的共享决策输入，[Trace30.json](Trace30.json) 里的真实权重、孔位与原网只用于评测。[Replay30.py](Replay30.py) 重放公开策略，[Limits30.py](Limits30.py) 查裕量和一般区域数的可达例。
- 交互页可直接离线打开。图上给出当前具体原件及只知权重联动时的不同结论。若本机有 Node，可在本目录执行 node CheckView30.cjs，核对 9612 个滑块组合及临界值按钮。此项只测脚本状态，不检验浏览器像素布局。

## 形式化

以下 Lean 命令从仓库根目录执行。

[Glued30.lean](../../proofs/Glued30.lean) 使用 Lean 4.24.0、mathlib v4.24.0，提交 f897ebcf72cd16f89ab4577d0c826cd14afaafc7。已有该版本依赖的 Lean 项目中以 lake env lean -DwarningAsError=true proofs/Glued30.lean 核验。全库核验请在仓库根目录运行 `lake env node tools/check-lean.mjs`。本轮的编译记录和各声明的依赖见 [Lean 日志](../../evidence/Verification30.txt)。
