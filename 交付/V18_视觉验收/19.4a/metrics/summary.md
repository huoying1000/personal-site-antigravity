# 19.4a 机测精简结果表

- 首屏矩阵 base：238 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（119 次 3D 取样）
- 首屏矩阵 boundary：42 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（21 次 3D 取样）
- 首屏矩阵 extra：24 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（12 次 3D 取样）
- 首屏矩阵 webkit：12 次取样，运行失败 0，C1 <4.5 共 0，C2 问题 0，C3 状态不符 0，axe critical/serious 0（6 次 3D 取样）
- 故障注入（19.4a，triggerSeen 严格布尔）：4/4 适用项通过，manifest-404 N/A；逐类 {"no-webgl": "PASS", "context-lost": "PASS", "glb-texture-404": "PASS", "audio-404": "PASS", "manifest-404": "N/A"}
- 故障注入首跑（上一构建，过程证据）：3/4 适用项通过，manifest-404 N/A；未通过：audio-404 未触发
- 压测 chromium-run1：30/30 轮，失败轮 []，驻留 15 分钟（样本跨度 871 s，状态 ['LIVE_IDLE']）通过 True，渲染器 ANGLE (NVIDIA, NVIDIA GeForce RTX 5070 Ti Laptop GPU (0x00002F18) Direct3D11 vs_5_0 ps_5_0, D3D11)
- 压测 chromium-run2：30/30 轮，失败轮 []，驻留 15 分钟（样本跨度 871 s，状态 ['LIVE_IDLE']）通过 True，渲染器 ANGLE (NVIDIA, NVIDIA GeForce RTX 5070 Ti Laptop GPU (0x00002F18) Direct3D11 vs_5_0 ps_5_0, D3D11)
- 压测 webkit-run1：30/30 轮，失败轮 []，驻留 15 分钟（样本跨度 870 s，状态 ['LIVE_IDLE']）通过 True，渲染器 Apple GPU
- 压测 webkit-run2：3/30 轮，失败轮 [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]，驻留 15 分钟（样本跨度 870 s，状态 ['READ_ONLY']）通过 True，渲染器 Apple GPU
- 压测 webkit-rerun1：27/27 轮，失败轮 []，停留通过 None，渲染器 Apple GPU
- 压测 webkit-rerun2-dwell：26/27 轮，失败轮 [25]，驻留 15.0 分钟（样本跨度 871 s，状态 ['LIVE_IDLE']）通过 True，渲染器 Apple GPU
- 压测 webkit-rerun3-r25：1/1 轮，失败轮 []，停留通过 None，渲染器 Apple GPU
- B 780 lite：PASS（根因：floor MeshStandardMaterial slab behind the opaque plate; visible only outside the photographed frame (frame narrower than viewport)；lite 独有：False）
- C4 转场与焦点：8/8
- C3 静态扫描命中：0
