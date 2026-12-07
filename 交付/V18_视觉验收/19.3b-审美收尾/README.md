# 19.3b 收尾回执

你现在只需要：裁定是否授权只修复 390 px 书房 3D 接替后、黎明前与黄昏的四个入口对比度。

**H-2 停机。** 对同一生产构建测量了七个时段、两种视口的海报态与 3D 态。海报态 14 组全部达到 4.5∶1，最低 4.6065∶1。3D 态 12 组达到红线，另两组的四个入口全部未达到。黄昏 390 图中，标题与副题位于暗墙，四个浅字入口所在位置已经进入亮色背景；最低点在「书房」字框（x 34.86–63.73，y 294.02–308.02 CSS px）。[黄昏实拍](3d/390-dusk.png) · [黎明前实拍](3d/390-predawn.png) · [两视口逐文字测量](3d-contrast.json)

| 390 px 3D 实测 | 书房 | 花房 | 人物档案馆 | 杂志 |
|---|---:|---:|---:|---:|
| 黎明前 | 2.0742 | 3.1194 | 1.9702 | 1.5460 |
| 黄昏 | 1.0733 | 1.5096 | 1.5882 | 1.5276 |

## 机械验收

| 项目 | 实测 | 判定 |
|---|---|---|
| B4 与字节 | 重核四图编码前峰值记录均为 236，当前成品解码峰值依次为 244、247、245、245，全部 14 图越线像素为 0。其他十图及分享图散列相同，海报总计 565,076 B，最大 56,740 B，均值 40,362.57 B | PASS |
| G2 资源回收 | 两轮正样本各 0 项违规，注入坏样本后 1 项违规 | PASS |
| G3 与 G4 | RTX 5070 Ti Laptop GPU、D3D11、Chromium 159.0.8154.6。G3 两批三境的 10 秒空闲回调均为 10 / 9 / 10，隐藏、离屏、纸本遮挡均为 0。G3、G4 坏样本均触发失败 | PASS |
| 海报与 3D 文字对比 | 海报最低 4.6065；3D 最低 1.0733。校准正例 6.1082 / 6.1661，坏例 2.0022 被检出 | **3D FAIL** |
| 两步过渡 | 桌面午后、竖屏夜晚都收到海报 160 ms 和 canvas 240 ms 的 opacity 结束事件。普通模式分别采到 156 / 165 次样式读数，各次最多一个场景可见，文字位置、颜色及可见性固定。底色分别为 RGB(247,241,227)、RGB(36,37,46)。采样没有恰好命中两层同时为零的数学时刻 | 顺序、时长、文字固定通过 |
| 减少动态 | 两种视口都直接到达接替终态，没有 opacity 过渡事件 | PASS |
| 守卫与测试 | 两套保护守卫核对 160/160；realm 与内容包测试 22/22、18/18 | PASS |
| 通用静态 | 60 项通过，4 项不适用。卷一资产指标沿用原验收，92 项 AIGC / curated 构建资源散列相同。实际对比度失败后停机，本轮 V17 路由回归未跑，原门禁将该项列为未测失败 | 未获整表 PASS |
| G1 / FCP | 依作者本次裁定，四图满足 B4 后结束 FCP 校准。前轮两组原始值 488、116、136、28、24 ms 与 36、36、28、24、32 ms；中位数 116 / 32 ms，差 84 ms，原允许 20 ms，原判 FAIL。本轮未启动 FCP 观察或含 FCP 的 G1，候选 FCP 新样本为 0。NET-A 五次接替、逐请求字体、NET-M 五次长任务亦无本轮正式数据 | 作者关闭 FCP，本轮无 G1 实测结论 |

[资产及构建核对](verified.json) · [原始 B4 门禁](asset-check.json) · [G2](g2.json) · [G3/G4](g34.json) · [真实 GPU](gpu.json) · [逐帧读数](transition.json) · [海报对比度](poster-contrast.json) · [校准](calibration.json) · [保留的旧 FCP 原值](../19.3b-审美返工-B4/timing-calibration.json) · [通用静态门禁](static-gate.md) · [指标汇总](metrics.json)

## 同一构建的复看材料

[九组 first-screen-sheet 总图（1536 × 1600）](../../V18_接力/19.3b_对照/审美收尾/first-screen-sheet.webp) · [九张原图路径与 SHA-256](thumbnail-sources.json)。七张 1440 × 900、两张 390 × 844，左为候选海报，右为只读 R1 同一时段。3D 留白单独看 [桌面黄昏](3d/1440-dusk.png)、[竖屏黄昏](3d/390-dusk.png)、[竖屏黎明前](3d/390-predawn.png)。全部 14 张 3D 截图位于本目录 `3d/`。

[1440 逐帧长图](../../V18_接力/19.3b_对照/审美收尾/1440-poster-to-3d-40ms.webp) · [390 逐帧长图](../../V18_接力/19.3b_对照/审美收尾/390-poster-to-3d-40ms.webp) · [1440 原始 44 帧与时间戳](../../V18_接力/19.3b_对照/审美收尾/frames/1440/index.json) · [390 原始 47 帧与时间戳](../../V18_接力/19.3b_对照/审美收尾/frames/390/index.json)。两张长图按实际 CDP 帧选取，格内附原始帧号。

## 现成方案检索

复用上一轮 D-14 选定工具；本轮新增依赖、下载和工具分发量均为 0，浏览器、缓存和临时文件在 D 盘。

| 用途 | 复用方案与版本 | 星数、维护者、发版 | 许可证与来源 |
|---|---|---|---|
| B4 成品解码及像素检查、两态对比、拼图 | Pillow 13.0.0，已有 v18_poster_build 与 v18_poster_sheet；SHA-256 使用 Python 标准库 | Pillow 约 14k 星，python-pillow 维护组，2026-10-16。工程脚本与标准库接口无独立星数 | MIT-CMU。对比按既有 WCAG 相对亮度方法。[Pillow](https://pypi.org/project/pillow/13.0.0/) · [WCAG G18](https://www.w3.org/WAI/WCAG21/Techniques/general/G18) |
| 浏览器、GPU、逐帧 | Playwright 1.65.3，Chromium 159.0.8154.6，CDP 1.3，沿用已有 G2/G3/G4 夹具及 Page.startScreencast | Playwright 核心约 102k 星，Microsoft，2026-12-01。CDP 随浏览器交付，无独立发版或星数 | Playwright Apache-2.0，Chromium BSD 及随附许可。[Playwright](https://github.com/microsoft/playwright) · [版本](https://pypi.org/project/playwright/1.65.3/) · [CDP](https://chromedevtools.github.io/devtools-protocol/tot/Page/) |

## 快照与交接

构建 SHA-256 为 `47a8676ced8fbae7f71a84878239cf9b0395a8e7613ad58c827be2dcbe0e475e`。回环端点与指定构建的 1,007 项文件散列逐项匹配。产品候选沿用既有 42 项工作树变更，本轮产品改动为 0。新建本地 H-2 取证快照，保存 1,007 个构建文件和相对 HEAD 的 42 个产品与工具文件，归档后全部回读校验。快照 SHA-256 为 `f2d2202abd590b692a2276d0c0b1e36b31cac00672cebf5263924c6b9eb123e1`。[快照 ZIP](D:/CodexSiteHandoff/website-cache/tmp/19.3b-art-close/V18_19.3b_H2_390-contrast.zip) · [快照清单及散列](snapshot.json)

C 盘受监控目录增量 0 B、临时命中 0 B。测试与验收子进程使用 UTF-8。[存储基线](disk-before.json) · [H-6 读数](disk-watch-end.json) · [预算](budget.json) · [快照后可用量](disk-after-snapshot.json)

**本次应暂存文件清单为空。** 已使用作者批准的 FCP 关闭分支，无产品修复、重测挑样、暂存、提交、推送或 Claude 复看。对比度实测红线触发 H-2，协调者应先取得作者裁定。[精确暂存清单及保留候选路径](staging.json)

