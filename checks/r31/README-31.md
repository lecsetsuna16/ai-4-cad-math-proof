# 第 31 轮复算手册

从仓库根目录执行 `python -B tools/replay.py 31`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r31/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[主文](../../papers/Research-31.md) · [命题 3 正式替换段](../../papers/Erratum-30-31.md)

Python 3.11 或更高版本，仅用标准库。本轮使用 3.12.16。必须启用断言，不用 -O。脚本以当前目录为数据目录。用副本做自定义实验。原始几何、错误样例和冻结首遍都在包内，不读取其他目录的源件。

## 最短入口

```text
python -E -B ../../tools/replay.py 31 --quick
python -E -B Use31.py 0
python -E -B Use31.py 0 0
python -E -B Use31.py 0 0 4
python -E -B Use31.py 1 0 3 4
python -E -B Use31.py 2
python -E -B Use31.py 3
```

首个参数选 [Deploy31.json](Deploy31.json) 中的公开合同。0 为硬承诺，1 为严格复核，2 与 3 已有证据足够，直接过或拒。后接**已经收到**的整数回执。无回执时返回下一步 J。输入 J=0 后给出右片的物理测点。硬合同随后回 4 拒收。复核合同先 hi 后 lo，输入 0、3、4 时只能复核。接收端只对已验证的计划及真实同源回执负责，无法鉴别伪造包或任意非法历史，也不把未知资格当作 0。分数串为精确值，header 和 bits 按二进制字符串处理，须保留前导零。

## 一键全查

```text
python -E -B ../../tools/replay.py 31
```

末行应为 `PASS full independent audit and replay`。本机单次约 40–55 秒，受机器负载影响。使用当前目录中的临时子目录，先只放两份算法和匿名输入作冷启动，再加入核验端。它会校验冻结包与首遍包 SHA256 及逐文件内容、重新生成题面、核验报告数表，并对复算输出与随包 JSON/CSV 逐项比对。执行记录见 [Run31.txt](../../evidence/Run31.txt)。不依赖 Lean 已安装。需要复核数学内核时按文末 Lean 步骤执行。

- [冻结规则](Protocol31.md)、[文件清单](Freeze31.txt)、[首遍日志](FirstRun31.txt)。Freeze31.zip 为 10b6966e59773b4d8e53fa9bd18dedcc6b83b7569b6e6b834d08800bdc01ead4，First31.zip 为 b91b729dd64133f1d2a787d6e885f25a692fbdcb605bbaa958ac9db36434059a。
- [Dev31](Dev31.json) 的 0/1 为主档，2/3 关闭误差，4–7 改裕量，8–10 改定位，11–13 改附加误差，14/15 预检可直接定案。13 有全连续位置不可分的证明。仅支持题面约定的解析面、圆孔族及 L 孔安全包围，不能拿任意真实 CAD 直接喂给脚本。合同 hard 的承诺需要来源端另有保证。
- [Public31](Public31.json) 是冻结后生成的六项变化。按下列两行可重做选图。每个数组元素是完整公开题面，无需传隐藏权重、孔位或回执。max_bits 是物理网的搜索上限，搜索至第一个共同可行 b 后再尝试下一档。返回的 common_b 为空时检查 initial、reason、levels 和资格，单凭无图不能称不可判。

```text
python -E -B Robust31.py Public31.json my-sol.json
python -E -B Atlas31.py Public31.json my-sol.json my-chart.json
```

## 从原始数据逐步核对

在一份解压副本中按需运行。下列命令会重写同名结果。默认建议使用根目录的复算入口，以免覆盖随包证据。

| 脚本 | 输入及核验对象 |
|---|---|
| [Audit31.py](Audit31.py) | 自建分片，R30 九点、精确对、任意有限分母深度和资格。输出 Audit31.json |
| [Build31.py](Build31.py) 与 [CheckShell31.py](CheckShell31.py) | 使用 Exact30 构建 Shells31.json，再由独立检查器从原始边、网、参考式和环重验。这里只检验指定的 6 份结构 |
| [Integer31.py](Integer31.py) | 不用逆向搜索，按整数全网重算临界深度与浅一档，和 DevSol31、NewSol31 各项比对。输出 [GridProof31](GridProof31.json) |
| [Conflict31.py](Conflict31.py) | 以该网格证据给出同源同答实现例，输出 [Conflict31](Conflict31.json)。一般地址可调用 common，须在相应可用域内 |
| [CheckCharts31.py](CheckCharts31.py) | 独立按位解头、验图、落点、边界保护、量化不等式和名义变化界。输出 [Prices31.csv](Prices31.csv) |
| [Baselines31.py](Baselines31.py) | 旧五面、人工六面、就近舍入、保留已可达点。输出 [Baseline31](Baseline31.json) |
| [Replay31.py](Replay31.py) | 仅离线生成有真实来源的 [Trace31](Trace31.json)、[Counts31](Counts31.json)，不参与选图 |
| [Joint31.py](Joint31.py) | 另一个关联约束的免新读数证书与资格接口对照，在冻结实验之外 |

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 31 轮原始公理记录](../../evidence/Verification31.txt)。
