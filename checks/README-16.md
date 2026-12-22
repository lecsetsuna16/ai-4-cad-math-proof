# 第十六轮快速复核

先读 [第十六轮主文](../papers/Research-16.md) 的导读、§8 与 §9。全部合成尺寸按毫米给出。输入只适用 R15 east 固定先验。

## 只给算法的文件

把以下 7 个文件复制到空目录就可以运行选测。无需传入隐藏原件、预先算好的测点表或回放记录。

- Cases-16.json
- History-16.mjs
- SectionMath.mjs
- Cert-16.mjs
- Plan-16.mjs
- Ask-16.mjs
- Raw-16.mjs

在这个目录使用 Node.js 运行。比较门用实际欧氏长度，读数大于或等于给 1，小于给 0 并终止。方向余弦 w 与 D 测点坐标不同。

~~~powershell
node Ask-16.mjs A
node Ask-16.mjs A 1
node Ask-16.mjs A 11
node Ask-16.mjs A 110
node Ask-16.mjs C --history
node Raw-16.mjs
~~~

## 独立验收

完整目录包含另外的复核材料。Oracle-16.json 是后台答案，Transcript-16.json 是执行后记录。两者均不属于选测输入。Proof-16.json 是求解得到的证书。默认检查包括旧四问回归，故要保留 Short-15.json。

~~~powershell
node Plan-16.mjs > regenerated.json
node Check-16.mjs Cases-16.json regenerated.json
node Check-16.mjs
node Replay-16.mjs
node Test-16.mjs
~~~

检查用 Node.js 内置库，PowerShell 7 或其他 UTF-8 终端均可。Lean 4.24.0 工具链和 Mathlib 另备，见主文 §10。Research-15.md 供查阅前提，旧轮全部复现实验另见其原包。
