# 第 33 轮复算指南

从仓库根目录执行 `python -B tools/replay.py 33`。脚本在临时副本中补齐对应 Lean 源码和验证记录，运行本轮全套计算。下文分项命令以 `checks/r33/` 为工作目录。如需运行会改写输出的脚本，请先复制目录。

[研究稿](../../papers/Research-33.md) · [已运行记录](../../evidence/Run33.txt) · [Lean 编译与公理](../../evidence/Verification33.txt)

Python 3.11+，只用标准库，本轮运行环境 3.12.16。不要加 -O，核验依靠断言。全量复算在临时子目录运行，当前目录须可写。无需上轮目录或网络。若只关心双未知权重，在本轮目录的副本内运行 Weights33.py 和 CheckWeights33.py。

## 一分钟内可开始

~~~text
python -E -B ../../tools/replay.py 33 --quick
python -E -B Receive33.py 1
python -E -B Receive33.py 1 1 1
python -E -B Receive33.py 1 1 1 3
python -E -B Receive33.py 1 2 2 2
python -E -B ../../tools/replay.py 33
~~~

首个参数 0 表示 50 nm 方案，1 表示 257 nm 方案。后续是**已经得到**的整数微米回执，顺序为左、右、所选中点。以上依次发出左问、指向较高 y 的中点、通过、拒收。可以并行先问左右两点。证书使用 L、M、R 次序时要把中间码放在第二列。接收器只读取 [Packet33.json](Packet33.json) 和实际记录，保留二进制字符串的前导零。只对绑定了题面、已校验的设备和合法同源记录负责，未实现任意伪造输入鉴别。

短测试复核冻结材料、指纹、开发反例、权重全域、固定下界与反馈策略。全量测试必须以 `PASS full replay with all regenerated data` 结束。先在临时目录中只放 Discover33.py 和 Cases33.json 恢复冷启动，再加入其他文件，比较所有 JSON 内容及 CSV 字节。原机一次全量运行约 50 秒，耗时受机器负载影响。Python 检查 Lean 文件与编译日志的散列，不调用 Lean 内核。重新编译见末节。

## 题面与求解器

[Dev33.json](Dev33.json) 是一条开发工单组成的数组。[Cases33.json](Cases33.json) 是六条变化。单独试运行可用

~~~text
python -E -B Discover33.py Dev33.json my-choice.json
python -E -B Discover33.py Cases33.json my-first.json
~~~

只接受研究稿 §4 所述模板。pieces 中每项为横向支撑中心、半宽、基准五列、纵向变化五列。两组五列依次乘 1、s、u、v、uv。W_y 为已知分母斜率，crest 为峰区宽度，s_limit 和 gamma 采用 µm，nuisance 是对称无量纲半宽，rho_um、eta_um、reserve_um 均为微米。circle_x、R 与注册坐标均按 100 mm 归一。mesh_max 为允许的物理网深度上限。为任意模型换系数前须先保证正分母、不交的支撑段、完整峰值证明与共同合法域。没找到点组只代表登记目录失败。

- [Rules33.md](Rules33.md) 是首遍登记。Freeze33.zip 的 SHA256 为 28abe7b04a79d74af42041be2f238c346370a6125d8526d8a25965fb83f53460。
- Cold33.zip 只含搜索器、六题输入和 [First33.json](First33.json)。SHA256 为 8349b1f29c3d7e810d12f33ea5281cd742eed6f4a70b72ca165efe0dbc6fd580。
- [Choice33.json](Choice33.json) 的 plan 前三项为注册点，后两项为干扰轴反号因子。robust_pm 为可用**总半宽**，以皮米计。images 只列两端共用的两外码。完整码表和有序解码的极大元见 [Audit33.json](Audit33.json)。

## 逐项重验

各脚本可在解压副本运行，默认会重写相应结果。推荐优先使用根目录的复算入口。程序所用的反例参数只在离线核验端。

| 入口 | 职责 |
|---|---|
| [Legacy33](Legacy33.py)、[Examples33](Examples33.py) | R32 精确临界、对抗表与三道开发题 |
| [Net33](Net33.py)、[Wire33](Wire33.py) | 生成正反有理网，独立 de Boor 与张量恒等重验，按比特头验两层三角图 |
| [Discover33](Discover33.py)、[Compare33](Compare33.py) | 先符号分组，再在真实误差下反演临界码，对照直接计数与贪心 |
| [Audit33](Audit33.py)、[Boundary33](Boundary33.py) | 对独立事件分解逐点检查，另算严格右侧，避免浮点代替右极限 |
| [Obstacles33](Obstacles33.py)、[Lower33](Lower33.py) | 找共同异判对，重建 22 对完整可达集合，重验 893200 个固定三点多重集 |
| [Plan33](Plan33.py)、[PolicyCheck33](PolicyCheck33.py) | 组合中间位置、重建全部前缀判据，不把事后反例传入选点 |
| [Chart33](Chart33.py)、[Receive33](Receive33.py) --make、[Replay33](Replay33.py) | 编图、打包、由真实控制网对两种部署合同逐问重放，输出 [Trace33](Trace33.json) 与 [Cost33](Cost33.csv) |
| [Weights33](Weights33.py)、[CheckWeights33](CheckWeights33.py) | 固定欧氏极点镜像，两个权重和四个格内前缀位的下界、整面独立核验 |

## Lean 核验

在仓库根目录按照[全库说明](../../README.md)运行 `lake env node tools/check-lean.mjs`。Lean 4.24.0 与 Mathlib 版本已锁定。参见[逐条定理](../../DECLARATIONS.md)和[第 33 轮原始公理记录](../../evidence/Verification33.txt)。
