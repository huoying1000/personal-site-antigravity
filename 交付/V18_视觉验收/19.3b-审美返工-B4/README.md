# 19.3b 四张日间海报的编码与正式验收回执

你现在只需要：裁定是否授权在原协议下独立重跑一次 FCP 校准，通过后继续本候选验收。

**海报资产已通过，验收因 FCP 校准失败停机。** 卷二 §0.3 要求两组正向样本中位数差不超过指标上限的 10%。本轮为 116 ms 与 32 ms，相差 84 ms，上限为 20 ms。浏览器版本、缓存隔离方式及观察器沿用已批准协议。未发现足以确定此次波动原因的证据。19.3b 的 D-16 次数先前已用于真实 GPU 环境切换，本轮没有重跑或剔除样本。[原始记录及正反例](timing-calibration.json) · [执行日志](formal.log)

## 四张成品

只在上一轮留存的四张 Blender PNG 上处理输入通道值大于 210 的高光，线性压至最高 236，再交原有 WebP 编码器。保持像素尺寸、构图与原字节控制。先在内存确认四张均合格，再写入成品及清单中的四个 bytes 字段。原始文件的可恢复副本经 SHA-256 核对后留在 `D:/CodexSiteHandoff/website-cache/tmp/19.3b-art-b4/original-four/`。[逐张编码证据](encoding.json) · [重现脚本](encode-four.py)

| 成品 | 原解码峰值 | 原 ≥250 像素 | 原字节 | 最终解码峰值 | 最终 ≥250 像素 | 最终字节 |
|---|---|---|---|---|---|---|
| study-morning-780w | 251 | 1 | 47,410 | 244 | 0 | 47,234 |
| study-noon-1440w | 255 | 37 | 50,762 | 247 | 0 | 49,640 |
| study-noon-780w | 251 | 5 | 37,124 | 245 | 0 | 36,194 |
| study-afternoon-1440w | 255 | 2 | 55,840 | 245 | 0 | 56,216 |

14 张合计 565,076 B，均值 40,362.57 B，单张最大 56,740 B，解码后 ≥250 像素总数为 0。分享图仍为 1,200 × 630、37,020 B，其 SHA-256 为 `cf2e0702f4afdd7a86fd44da3cd96776b6365ea7ffdf7620c7924857ea7346f2`。[原资产门禁](asset-gate.json)

## 其余十张的逐文件 SHA-256

| 海报 | 修前 SHA-256 | 修后 SHA-256 |
|---|---|---|
| study-afternoon-780w | `71b13f7a7944f25b78d83e2725d256b38a7e4a019db2ea0c5108c27e8290960e` | `71b13f7a7944f25b78d83e2725d256b38a7e4a019db2ea0c5108c27e8290960e` |
| study-dusk-1440w | `8c4238a0517f32bcca9383c977962a4dbbd6cd6488990173b02ca1a3adbcea47` | `8c4238a0517f32bcca9383c977962a4dbbd6cd6488990173b02ca1a3adbcea47` |
| study-dusk-780w | `d8c37b3e10a020a0a766bc1c6af9b30f95ef2216c2be00a02c11b5ecc73640cb` | `d8c37b3e10a020a0a766bc1c6af9b30f95ef2216c2be00a02c11b5ecc73640cb` |
| study-late_night-1440w | `222b7a3064588d9baf29c597467b0c523d5f84bc7544b6f1e23b022eafd684c7` | `222b7a3064588d9baf29c597467b0c523d5f84bc7544b6f1e23b022eafd684c7` |
| study-late_night-780w | `2a128ab2f6b118df7ac3ed8336c505eb9c55a18c6491027ed8a877766cfc225c` | `2a128ab2f6b118df7ac3ed8336c505eb9c55a18c6491027ed8a877766cfc225c` |
| study-morning-1440w | `7669b23f648e3ff1bbe5d02916ac515b2e9a0086353e158d470efea2227fd562` | `7669b23f648e3ff1bbe5d02916ac515b2e9a0086353e158d470efea2227fd562` |
| study-night-1440w | `a595794ed8b181b542a7b81b6447d81e50940214c543b9a0dcbde4d493308900` | `a595794ed8b181b542a7b81b6447d81e50940214c543b9a0dcbde4d493308900` |
| study-night-780w | `05fd56a8798f88d913829c9ff5f71c0148d42aa1801370242f774e069131eb5d` | `05fd56a8798f88d913829c9ff5f71c0148d42aa1801370242f774e069131eb5d` |
| study-predawn-1440w | `c90d5494a754a0d2394ebd8fe50f613d9a75361a43d4e69de9a26123f66dea63` | `c90d5494a754a0d2394ebd8fe50f613d9a75361a43d4e69de9a26123f66dea63` |
| study-predawn-780w | `896633b7c0103e085cce12b1bfb17b21f27256b74ac07027d930ee0deb75e354` | `896633b7c0103e085cce12b1bfb17b21f27256b74ac07027d930ee0deb75e354` |

## 校准与待验项

正式生产构建及回环响应共 1,007 个文件，逐文件相等。构建 SHA-256 为 `47a8676ced8fbae7f71a84878239cf9b0395a8e7613ad58c827be2dcbe0e475e`。报告生成时再核对同一份落盘产物。[构建清单](dist-manifest.json) · [构建日志](build.log)

| 校准项 | 正向中位 ① | 正向中位 ② | 注入坏样本中位 | 判定 |
|---|---:|---:|---:|---|
| fcpMs | 116 | 32 | — | FAIL |
| posterMs | 82.9 | 38.4 | 1529.5 | PASS |
| domEntryMs | 21 | 20.4 | — | PASS |
| firstFrameMs | 477.5 | 475.7 | — | PASS |
| cls | 0 | 0 | — | PASS |
| longTasks | 2 | 2 | 3 | PASS |

FCP 的两组原值依次为 **488、116、136、28、24 ms** 和 **36、36、28、24、32 ms**。四组夹具各 5 次，原程序仅对 poster 与 longTasks 注入坏样本，均正确检出。校准 Chromium 159.0.8154.6，PID 38896，完整浏览器启动参数见校准原件。候选正式采样为 0 次，故 NET-A 接替、逐请求字体、NET-M 长任务均无本轮数据。G2–G4、两态对比度、减少动态与逐帧、通用门禁、保护守卫、九张并排图、新快照及 Claude 复看均待验；本轮无复看截图路径。[机器判定](metrics.json)

## 现成方案检索

依 D-14 直接复用上一轮已登记方案。本轮实现只调用已有 Pillow 通道曲线、原编码器和像素检查，无新库、安装、运行时联网或生产工具包增量。版本与星数沿用已登记的官方来源。[先前四项筛选记录](../19.3b-审美返工/README.md)

| 做什么 | 名称、版本与状态 | 星数、维护者、发行 | 许可证与出处 |
|---|---|---|---|
| 控制 WebP 峰值，核最终像素 | Pillow 13.0.0 Image.point、ImageChops 与已有 v18_poster_build.encode；本轮使用 | 约 14k，python-pillow，2026-10-16 | MIT-CMU；已有 D 盘环境。[Pillow](https://pypi.org/project/pillow/13.0.0/) · [ImageChops](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html) |
| 核对十张及分享图 | Python 标准库 hashlib.sha256；本轮使用 | 随本机 Python 3.14.7，标准库接口无独立仓库星数及发版，Python Software Foundation 维护 | PSF-2.0。[hashlib](https://docs.python.org/3/library/hashlib.html) |
| 两态对比度、OKLCH 配色 | 原 v18_poster_sheet.py、palette-runtime.mjs；前者待运行，后者本轮没有改动 | W3C WAI / CSSWG 的 WCAG 2.2、CSS Color 4，规范无独立软件仓库星数或包发行 | W3C Document License。[G18](https://www.w3.org/WAI/WCAG21/Techniques/general/G18) · [CSS Color 4](https://www.w3.org/TR/css-color-4/) |
| 浏览器校准及逐帧 | Playwright 1.65.3、Chromium 159.0.8154.6 r1255、CDP 1.3；校准已运行，逐帧待验 | Playwright 核心约 102k 星，Microsoft，2026-12-01；CDP 随 Chromium 发布 | Apache-2.0；Chromium BSD 及随附许可。[Playwright](https://github.com/microsoft/playwright) · [发行](https://pypi.org/project/playwright/1.65.3/) · [CDP Page](https://chromedevtools.github.io/devtools-protocol/tot/Page/) |

## 磁盘、暂存与交接

C 可用 29,490,671,616 → 29,487,390,720 B，D 可用 107,372,265,472 → 107,340,771,328 B。受监控 C 目录增量 0 B，临时命中 0 B。测试子进程使用 UTF-8 和 D 盘临时、缓存及浏览器路径。[基线](disk-before.json) · [结束读数](disk-after.json)

**本次应暂存文件为 0**，工人未暂存、提交或推送。相对上一轮候选仅以下五个产品文件变化。其他候选产品及三份协调记录不属于这次编码修复。

- `site/public/v18/poster/posters.v1.json`
- `site/public/v18/poster/study-afternoon-1440w.webp`
- `site/public/v18/poster/study-morning-780w.webp`
- `site/public/v18/poster/study-noon-1440w.webp`
- `site/public/v18/poster/study-noon-780w.webp`
