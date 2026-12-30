F5 运行说明

仅有公开数学与合成算例。解包根目录包含 F5 文件夹、三份报告和 SHA256SUMS.txt。
Python 3.11+ 标准库，不需 CAD 工具或网络，不要使用 -O。输出文件只能新建。
以下命令均在实际回放中执行。单件例的 demo.json 在回放时使用临时目录的绝对路径。

python -B -E -X utf8 F5/convert.py F5/inputs/complex.json demo.json
python -B -E -X utf8 F5/accept.py F5/inputs/complex.json demo.json
python -B -E -X utf8 F5/legacy.py
python -B -E -X utf8 F5/verify.py

第一条生成附原始输入的完整记录。第二条以外部原文件为准，检查已交正证和支持的不可能性证书。
未证或不支持的状态不是数学否定。缺少合法输入时转换器输出 bad_input 或显式失败。
不要把 ok 或进程返回码解释为工程放行。以 A、B、C、base.status、trim 和 registration 分列为准。
第三条调用修复的旧 F4 命令行并重算一项搜索上限反例。第四条从全部原数组独立复查，
对抗修改后再以 CLI 新建所有合成输入和输出，逐字节比较。不会重写本目录的数据。

一、输入格式
参考 inputs/complex.json、inputs/ring.json、inputs/diamondW.json、inputs/shear.json。
UTF-8 单对象。所有参数优先用整数、分数或十进制字符串（含负号）；不接收近似根式作为有理真值。
degree=[p,q]，两个非负整数。
knots=[U,V]，按重数完整展开，非降序，重数至多相应次数加一，标准参数区间正长。
controls[i][j]=[X,Y,Z,w] 为欧氏位置和权，不可误把前三个输入作已乘权齐次坐标。
unit 为 mm 或 um，输出空间位置统一 mm。domain=[[u0,u1],[v0,v1]] 必须给标准工作区间。
direction=[±1,±1] 是从局部有向方形看两轴正反，原生 UV 本身不变。控制量按原生升序。
periodic 例如 [true,false] 只展开底面，周期商裁域返回未证。
loops 不出现约定为整个工作矩形。loops=null 表示未知，loops=[] 是不合法的空环输入。
loops=[外环,孔环,...]，每环由有序有向段组成。原生 UV 归属，环序不限，外环/岛逆时针，孔顺时针，边保留。
  line 使用 kind='line', points=[[u0,v0],[u1,v1]]。
  bezier 使用 kind='bezier', controls=[[u,v,w],...]，w 严格正。
  arc 同 bezier，另有 center=[u,v], radius=正数，接收器要求圆恒等式。
  nurbs 使用 kind='nurbs', degree=整数, knots=一维完整结点数组, controls 同 bezier。
上例中的单引号只为标识字段，实际 JSON 使用双引号。弧端点须严格相等。当前合同不接受首尾虚焊。
tau_um 为正时申请 C 有理位置上界。weight_depth 默认 4（限制 0..7），topology_depth 与 approx_depth 默认 16。
联合拓扑叶限 2500，点分类深度上限 100，根与事件框的初始精度尝试 8、16、32、64 二进位。
registration 省略或 native 时保留原生精确分片。diamond、shear 是报告明述的两个指定参数图。
bands 控制这两种登记的切带数，省略时转换器与接收器均使用 4。它不改变 A 的原生精确表达。程序不根据样件 ID 选择求解方法。

二、输出与复核
source 为可追溯原数组，input_sha256 对规范化排序 JSON（含结尾换行）计算。核验时另持可信原件。
base.blocks 是所有正长跨度，index 是去零后的二维编号，raw 是原结点区间下标。
box=[u0,u1,v0,v1]。directed_uv 每轴记录有向起点和参数增量。H 索引 i*(q+1)+j，
顺序 [wX,wY,wZ,w]。proof 是按 0..3 四分叶的权下界，编号等于两轴二分选择 2*i+j。
base.terms 是带门槛的平移幂差，按 [i,j,系数] 排，常规项和阶跃项由 index 分辨。
base.jumps 的 Horder 和 order 分别为齐次与去齐次交叉差阶，null 表示恒等。two_sides 只指真保留开段。
base.status.L 是三维 mm 对 UV 无穷范数的保守 Lipschitz 常数，非三维曲率或主曲率。
trim.topology 为联合叶、分离向量及嵌套表。叶由环内提取后跨度序号和二进路径定位。
trim.parts.trace 各 pcurve 在本地 [0,1] 的代数事件。按原段顺序数其非零跨度即可还原源参数区间。
  t=[l,h] 为隔离区间，l=h 为精确点；hit 为 [轴,参数,重数]，overlap 为整段重合。
  每条母线的 marks 为事件位置框，gaps 只作分类见证，不删去框内未列参数。
  open_cells 与 base.blocks 一一对应，mixed 要保留原环继续求值，out 不自动删除闭迹。
A=exact_function 只给定域代数函数，连续性和单射读其他字段。
B.atlas 中 native 与 synchronized 是两种等价角参数日程。seams 两列为齐次边行和第一导数行是否逐项相等。
B.kind=two_circle_ruled 时系数记录为 [XW,Y0,Yr,YR,ZW,W]，YW 按 radicands 中两个根式重建。
C.proof.polygons 为有向弦顶点，uv_Linf 与 position_um 单位不同。C 只将修剪替换为参数折线。
registration.requested 是额外换图或 F4 模板，控制数组按该片 degree 解释。证明公式见 Proofs.md。

三、职责
algebra.py、surface.py、loops.py、roots.py、domain.py、atlas.py、ruled.py、bridge.py、synthesis.py 为生成器。
netcheck.py、trimcheck.py、mapcheck.py、accept.py 独立于发现器，只用标准库。适用于本合同的正证；
未证、非法输入原因仅做定向回归，没有实现恶意格式的通用安全解析。图与台账由 figure.py 和 table.py 生成。
ledger.csv 的所有 up 数值按十进制向上包到 9 位。holes.svg 只示意，不参与证明。
old 仅含 F4 审计修复版必要调用文件及原合成压力输入。原始 F4 不在包内重写。
Lean 4.24.0 与已编译 Mathlib 指定提交可选，工具链不随包分发。PowerShell 7 复验命令如下。
pwsh -NoProfile -File F5/VerifyF5.ps1 -ToolRoot <已有工具目录>
工具目录含 lean-4.24.0-windows/bin/lean.exe 与 m 仓库的 .lake、.git。实际调用传的是本机绝对工具目录。
验 8 条局部代数引理，无全程序形式化声明。包外 Extract-F5.txt 给出实际干净目录结果和封包摘要。
