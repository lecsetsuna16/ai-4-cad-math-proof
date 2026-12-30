# F5 · 修剪有理曲面的可证转换与相切障碍

[独立审计与补充证明](audit/Audit.md) · [短报](Note-F5.md) · [研究稿](Research-F5.md) · [原证明](F5/Proofs.md) · [未解决问题](Open-F5.md) · [检索式](audit/queries.tsv) · [运行合同](F5/README.txt)

相同圆孔下，把真实结线从横穿移到相切，精确去修剪的可行性会改变。在给定的相切例中，任何有限解析矩形图册若精确覆盖同一空间像，就无法在闭域处处保持满秩。改为允许边界退化或有误差的构造需要另行分析。原稿及本次审计仅含数学与合成算例，尚未经同行评审或工业验证。

![带孔算例与分片示意](F5/holes.svg)

## 复算

在本目录使用 Python 3.11 或更高版本的标准库，保留断言。无需网络。可选的 Lean 版本、环境和入口见 [运行合同](F5/README.txt)。

~~~sh
python -B -E -X utf8 F5/verify.py
python -B -E -X utf8 audit/independent.py
python -B -E -X utf8 audit/quarter.py
~~~

- [原方法回归](audit/replay.txt) 检验 115 项文件，重建 40 组合成算例，检查 12 个篡改例及 3 个默认分带测试。[表格](F5/ledger.csv) 中 exact_function 仅指规定输入下的精确表达。
- [独立重建](audit/independent.txt) 以极形式和端点差分核验底面、接缝、圆环与横穿算例。没有导入 F5 生成器和接收器。
- [审计新增的同步四图](audit/quarter.txt) 用纯有理系数把角向次数上界从 4n+3 降到 4n。可在第三条命令末尾加一个尚不存在的 JSON 文件名导出控制网。原始样例及台账仍对应原算法。
- [Lean 回放](audit/lean.txt) 只涵盖八条局部引理。审计补充证明与脚本未形式化。

本目录为修订版。F5/mapcheck.py 对省略的 bands 使用默认值 4，F5/verify.py 补充真实命令行测试，F5/README.txt 补充该选项。SHA256SUMS.txt 仅覆盖原系列的修订文件。审计与本导读在该清单范围外。
