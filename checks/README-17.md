# R17　快速复核

[主文](../papers/Research-17.md) 的 §2 给出母面与修剪环，§5 是价格定理，§7 是两件共享历史的重放，§8 包括无改善和未决的情况。所有数据均为合成。仅依赖 Node.js 内置库，推荐 Node.js 24。请在本目录执行。

## 公开题面与独立选测

只复制 Public-17.json、SectionMath.mjs、Shell-17.mjs、Ask-17.mjs、Arc-17.mjs 到空目录也能运行。选测器使用已证明和验证的该族解析式。它不读取隐藏原件或观察轨迹。

~~~powershell
node Ask-17.mjs wide weighted
node Ask-17.mjs wide weighted '["10.7213"]'
node Ask-17.mjs wide weighted '["10.7213","10.7534"]'
node Ask-17.mjs wide weighted '["10.7213","10.7534","10.787"]'
node Ask-17.mjs narrow low
~~~

输入历史为实际测得的 Z 高度，单位 mm。输出是有理数，next.uv 是测点，next.xy_mm 是登记的世界平面坐标。读数后请继续使用原模式、同一题面和同一件原件。每个独立题目开始时重置历史。

## 校验

~~~powershell
node CheckNet-17.mjs
node Test-17.mjs > arc-check.json
node Replay-17.mjs > trace-check.json
node Proof-17.mjs > proof-check.json
node Sweep-17.mjs > survey-check.json
node Compare-17.mjs > comparison-check.json
~~~

Net-17.json 可用 Build-17.mjs 从公开公式重新生成。Truth-17.json 仅供复核后台使用。Trace、Arc、Certificate、Survey、Compare 的 JSON 均为派生结果。计时写到标准错误流，观察到的一次耗时存于 Timing-17.txt。两个 Lean 文件互相独立，版本与检查方式见主文 §10。
