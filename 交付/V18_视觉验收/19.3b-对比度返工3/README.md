你现在只需要：裁定是否另开工单修复 780 px 午后海报副题。

# 19.3b 第 3 次返工 · 验收纠正 · H-2 停机

本次计入原第 3 次返工，累计 3/3。原回执的 **42/42 通过结论已作废**。原验收误用背景中位亮度为字色分类。用实际前景色离线归算原记录后为 40/42，390 px 黄昏「书房」取最暗尾后为 **3.5219130994667274∶1**，780 px 午后海报副题为 **1.9809230930659523∶1**。

在授权内继续完成六组。纠正构建 **41/42**，唯一失败是原候选和纠正候选均为 **1.9809230930659523∶1** 的 780 px 午后海报深墨副题。两版该组的截图和去字背景散列、字框、逐字测量逐项相同。该副题在六组授权之外，原样保留。候选只在本机保存，阶段停在 H-2，提交、推送、Claude 复看及 19.4a 待作者裁定。

[原候选 780 午后海报逐字样本](baseline-780-afternoon-poster.json) · [原误算记录离线重算](invalidated-recalculation.json) · [纠正后的 42 组](3d-contrast.json)

## 按授权顺序试验

表内比值是四入口逐字框最差值，判定使用未舍入数字。浅墨群青 `#e6e0d2`，深墨缃色 `#2a2620`。纸签采用无边框 `#f7f1e3`、94% 不透明度。

| 3D 组 | 试浅墨 | 试深墨 | 步骤一所选 | 步骤二试移 | 步骤三试纸签浅／深墨 | 最终四入口最低 | 同页切入截图 |
| --- | ---: | ---: | --- | --- | --- | ---: | --- |
| 390 黎明前 | 1.5460 | 1.0862 | 浅 | 上移 41 px，4.5666 | — | 4.5666 | [海报](handoff-before-390-predawn.png) · [3D](handoff-after-390-predawn.png) |
| 390 黄昏 | 1.0733 | 3.5219 | 深 | 最佳非零偏移上移 1 px，3.7447 | 1.1208／12.4300 | 12.5190 | [海报](handoff-before-390-dusk.png) · [3D](handoff-after-390-dusk.png) |
| 780 深夜 | 1.7846 | 1.1728 | 浅 | 上移 109 px，11.5710 | — | 11.5710 | [海报](handoff-before-780-late_night.png) · [3D](handoff-after-780-late_night.png) |
| 780 黎明前 | 1.9392 | 1.0007 | 浅 | 上移 124 px，4.5007341 | — | 4.5007341 | [海报](handoff-before-780-predawn.png) · [3D](handoff-after-780-predawn.png) |
| 780 黄昏 | 1.3867 | 1.0344 | 浅 | 上移 134 px，4.7161 | — | 4.7161 | [海报](handoff-before-780-dusk.png) · [3D](handoff-after-780-dusk.png) |
| 780 夜晚 | 1.3915 | 1.1703 | 浅 | 上移 109 px，10.8550 | — | 10.8550 | [海报](handoff-before-780-night.png) · [3D](handoff-after-780-night.png) |

390 px 黎明前试到第 2 步达到红线，因此用浅墨和上移；黄昏第 2 步最优方案仍失败，最终保留原位置并使用深墨和 R2 暖纸签。位置试验限制在副题下方至少 8 px、导航底边在视口上方 45% 内的区间。仅变更 `site/src/realms/first-screen.css` 中授权时段和 390 px 书房实际 3D 首帧后的选择器，780 px 四组沿用已证实的安全位置。非授权范围 36 组截图与遮字背景散列通过原版对照。390 px 深夜海报的首次截图散列与旧批次不同，同机前后并测逐项一致，首次记录保留。

[逐步测量与候选位置](steps.json) · [390 深夜海报并测](390-late-night-poster-repeat.json) · [六组总图](first-screen-sheet.jpg)

## 测量、构建与保护

使用 390×844、780×844、1440×900，DPR 1、lite、NVIDIA GeForce RTX 5070 Ti Laptop GPU、ANGLE D3D11。以实际计算出的前景色计算 WCAG 相对亮度，在黑白等对比点 `√(1.05×0.05)−0.05` 分类。浅字取其背后最亮 `ceil(N/20)` 个像素，深字取最暗的同数像素，逐像素算对比度并取未舍入最小值。中位背景亮度仅留作原始数据。两版均用同一现成夹具与真实合成截图。

正常动态和减少动态在六组逐一复测 12/12；正常动态两段 160/240 ms 顺序及互斥通过，海报仍可见时入口样式保持。正式 Node 与独立 Python 保护守卫各 160/160，B4 实际解码 14 张海报全过，14 张海报及分享图 SHA-256 均匹配原候选。前次 G2–G4 与测试日志保留为前次证据。FCP 校准、采样为 0。

- 纠正构建 SHA-256 `6e3ea7afb07e388b2efbf6ea429a77706a087e55734784f5e3dbee9914302905`，回环 1,007 项文件逐项匹配。构建差异仅为内联 CSS 的 `index.html`。
- 本机候选 ZIP SHA-256 `852c753b2acc3538f4b59861dd7aa64cea5f47549dc6ecd5645bf58b9fe347e2`，归档回读 1,049 项。原误算回执及其数据保留于 D 盘 `19.3b-contrast-r3-correction/invalidated/`，原 42/42 判定由本回执取代。
- 本轮可暂存清单为空。工作树保留已验证的范围内修正和所有验收证据。

[构建与资产核对](verification.json) · [转场逐帧数据](transition.json) · [正式保护守卫](guard.log) · [文件清单](staging.json)

## 现成方案检索

复用 D-14 已登记工具。新增依赖和工具下载为 0。

| 工具与版本 | 星数 | 许可证 | 复用 |
| --- | --- | --- | --- |
| WCAG 2.2，W3C 2024-12-12 推荐标准 | 标准页无星数 | W3C Document License | 相对亮度与对比公式。 [W3C](https://www.w3.org/TR/2024/REC-WCAG22-20241212/#contrast-minimum) |
| Pillow 13.0.0 | 约 14k | MIT-CMU | PNG 逐像素取样和最终 WebP 解码。 [Pillow](https://github.com/python-pillow/Pillow) |
| Playwright 1.65.3、Chromium 159.0.8154.6、CDP 1.3 | Playwright 约 102k，Chromium 官方仓库与 CDP 无对应星数 | Apache-2.0、Chromium BSD 与随附许可 | 硬件截图、浏览器状态、同页转场。 [Playwright](https://github.com/microsoft/playwright) · [Chromium](https://chromium.googlesource.com/chromium/src/+/HEAD/LICENSE) |

C 盘受监控项目目录增长 0 B，临时命中 0 B，环境重定向通过。整盘可用量同期减少 57,831,424 B，H-6 按项目监控口径判定。 [D 盘重定向及 C 盘监控](disk-watch-end.json)
