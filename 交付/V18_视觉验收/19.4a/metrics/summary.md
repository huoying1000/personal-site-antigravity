# 19.4a 机测精简结果表

- 首屏矩阵 base：238 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（119 次 3D 取样）
- 首屏矩阵 boundary：42 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（21 次 3D 取样）
- 首屏矩阵 extra：24 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（12 次 3D 取样）
- 首屏矩阵 webkit：12 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（6 次 3D 取样）
- 故障注入：5/5 类通过 {"no-webgl": true, "context-lost": true, "glb-texture-404": true, "audio-404": true, "manifest-404": true}
- 压测 chromium-run1：30/30 轮，失败轮 []，停留通过 True，渲染器 ANGLE (NVIDIA, NVIDIA GeForce RTX 5070 Ti Laptop GPU (0x00002F18) Direct3D11 vs_5_0 ps_5_0, D3D11)
- 压测 chromium-run2：30/30 轮，失败轮 []，停留通过 True，渲染器 ANGLE (NVIDIA, NVIDIA GeForce RTX 5070 Ti Laptop GPU (0x00002F18) Direct3D11 vs_5_0 ps_5_0, D3D11)
- 压测 webkit-run1：30/30 轮，失败轮 []，停留通过 True，渲染器 Apple GPU
- 压测 webkit-run2：3/30 轮，失败轮 [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]，停留通过 True，渲染器 Apple GPU
- 压测 webkit-rerun1：27/27 轮，失败轮 []，停留通过 None，渲染器 Apple GPU
- B 780 lite：PASS（根因：floor MeshStandardMaterial slab behind the opaque plate; visible only outside the photographed frame (frame narrower than viewport)；lite 独有：False）
- C4 转场与焦点：8/8
- C3 静态扫描命中：0
