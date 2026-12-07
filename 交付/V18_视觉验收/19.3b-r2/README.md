# 19.3b-r2 首屏调度复测

**G1 未通过，候选保留在本机。** NET-M 五次长任务为 2、2、2、2、3，NET-A FCP 中位数为 180 ms。NET-A 第一次冷启动缺少 3D 首帧，同一次还出现字体重复传输。最终生产指纹为 `5e3ee7cf4612f8b082afa1244ac979f484304baddfe9452c09f6ee10e8ba17a9`。[回环候选](http://127.0.0.1:4490/?v18=1) · [总指标](metrics.json) · [原始五次数据](production/g1-final.json)

## 同一批次

原始脚本 `python tools/v18_perf_gate.py --stage 19.3b-r2 --url http://127.0.0.1:4490/?v18=1`，独立启动 158.0.4370.61。三个档案各开五个冷缓存上下文，长任务沿用导航后 3000 ms 内启动且时长大于 50 ms 的口径。NET-S 首帧无阈值。表中按原规则取中位数，NET-M 长任务另逐次验收。

| 冷启动 | NET-A FCP ms | NET-M 长任务 | NET-M 各任务时长 ms | NET-M 首帧完成 ms |
| --- | --- | --- | --- | --- |
| 1 | 492 | 2 | 78, 132 | 1660.8 |
| 2 | 188 | 2 | 77, 130 | 1662.4 |
| 3 | 152 | 2 | 78, 130 | 1564.9 |
| 4 | 180 | 2 | 84, 142 | 1668.5 |
| 5 | 156 | 3 | 78, 51, 148 | 1601.3 |

| 档案 | FCP ms | 海报可见 ms | 入口可聚焦 ms | 首帧替换完成 ms | CLS | 长任务 |
| --- | --- | --- | --- | --- | --- | --- |
| NET-A | 180 | 184.7 | 109 | — | 0.000005 | 1 |
| NET-M | 304 | 344.4 | 195.7 | 1660.8 | 0.000000 | 2 |
| NET-S | 496 | 809.5 | 362.5 | — | 0.000000 | 1 |

NET-A fcpMs 最大 492，阈值 200，出现在第 1 次。首轮包含浏览器和 GPU 进程的冷启动成本。正式采样与诊断 trace 分开，超线样本的具体耗时归因以独立 trace 可见范围为限。 [各项五次、极值及阈值](production/g1-final.json) · [原字节口径](production/bytes-final.json) · [逐请求字体实传](production/font-transfer.json)

## 冷启动失败样本

NET-A 第一次在原脚本 6000 ms 截止前未观察到完成淡出的 3D 首帧，其余四次有读数。原规则要求五个有效值。该次网络记录出现完整宋体表和纸本用到的字形，且未出现后续成功样本中的后处理包，与进入纸本回退一致。该样本没有同步录制 GPU 分档细节，触发回退的具体调用仍待定位。

这次冷启动按逐请求统计累计传输字体净荷 1,065,392 B，其中三个首屏切片累计 438,636 B。其他十四次均为 16,556 B。原字节表按 URL 去重，NET-A 首屏切片显示 16,556 B；逐请求记录保留了两种口径的差异。[本轮字体传输](production/font-transfer.json) · [各档完整传输量](production/wire-total.json)

## 调度与诊断

静态入口、当前时段海报与首屏字形优先。Vite 继续生成原有入口静态依赖图，首屏 DOM 在一次绘制机会后启动这些模块。海报提前选择当前视口资源并异步解码。书房使用内联的思源宋体切片声明，画质控件使用自己的字体，进入其他空间或纸本阅读时才加载对应完整字表。GPU 探测在原先时限内分段，保留每个实例化绘制和同步读像素的计时，分段等待不计入单样本。网格、机位、材质、着色、渲染任务及分档阈值沿用 r1。[五项源码变动与生产指纹](production/build.json) · [trace 对照](trace-notes.md)

## 校准和回归

| 校准 | 好样本组中位数 1 / 2 | 坏样本 | 结果 |
| --- | --- | --- | --- |
| fcpMs | 108 / 96 | — | PASS |
| posterMs | 85 / 77.7 | 1545.4 | PASS |
| domEntryMs | 38.6 / 39.3 | — | PASS |
| firstFrameMs | 486.1 / 486 | — | PASS |
| cls | 0 / 0 | — | PASS |
| longTasks | 2 / 2 | 3 | PASS |
| manifest | PASS / PASS | FAIL | PASS |

第一次合并运行的坏样本触发 Vite 的静态依赖守卫，构建先于清单生成而失败，正式批次尚未开始。校准适配器只识别这条确切的拒绝，计时、观察窗口和判定仍调用原脚本。该次校准所附的同浏览器参考数据单独保留。验收使用另起浏览器的原脚本批次。[首次拒绝](g1.log) · [适配器](production/g1-manifest-calibration.py) · [校准全量与参考采样](production/g1.json) · [校准汇总](production/calibration.json)

- G2 PASS，G3 PASS，G4 PASS。保护文件 160/160，宿主测试 22 项，内容管线测试 18 项。[G2](production/g2.json) · [G3 与 G4](production/g34.json) · [守卫](production/guard.log) · [通用门禁](static-gate-utf8.md)
- V17 路由 14/14，V18 路由 32/32。纸本回焦六项、无脚本阅读、横竖屏切换和正常 400 ms 淡出均有独立浏览器记录。[浏览器操作](production/browser.json) · [旧站回归](production/v17-routes.json) · [回焦](production/paper-focus.json) · [转屏与淡出](production/fallback-rotation-fade.json)
- 最低文字对比度 4.6055:1，最小触达 44 px，横向溢出 0 px。三视口分别为 [1440](production/quality-1440.png)、[390](production/quality-390.png)、[360](production/quality-360.png)。[360 夜景](production/360-night.png) · [首屏字体与纸本按需加载验证](production/panel-and-comparisons.json)
- 14 张发布海报、1 张分享图、海报索引、2 份固定场景、两轮各 14 张渲染原帧全部逐文件匹配 r1。110 项快照内旧验收资料和对照图逐项一致。本次直接核验既有渲染文件。[散列清单](production/verified-hashes.json) · [r1 两次独立重渲](../19.3b-r1/blender-frames.json)
- r1 快照 SHA-256 为 `8d812e183f1846c985d47b5f56532a8e75f65abc140e04795b40f12dc9c8f340`。最终 1006 个生产文件全部与回环响应匹配。项目 C 盘受监测写入 0 B。[生产构建](production/build-final.log) · [磁盘分账](production/disk.json)

## 同一时段 R1 对照

首次取图时，桌面深夜图已有解码标记，但截图中的背景仍是时段底色。保留该轮原件后，在同一生产构建重新采集整组。每张候选图和用于对比度计算的无字底图，都在下半部不受文字遮挡的取样区与已核散列的发布 WebP 比对。14 组共 28 次取样的最大单通道平均绝对差为 0.631 个 8 位色阶。这个取图检查独立于 G1 测量。[首轮留档](production/first-capture/) · [逐图绘制检查](production/verified-visuals/paint-checks.json) · [十四张首屏拼版](production/first-screen-sheet.webp)

| 时段 | 1440 × 900 | 390 × 844 |
| --- | --- | --- |
| late_night | [桌面](../../V18_接力/19.3b_对照/r2/1440-late_night.webp) |  |
| predawn | [桌面](../../V18_接力/19.3b_对照/r2/1440-predawn.webp) |  |
| morning | [桌面](../../V18_接力/19.3b_对照/r2/1440-morning.webp) |  |
| noon | [桌面](../../V18_接力/19.3b_对照/r2/1440-noon.webp) |  |
| afternoon | [桌面](../../V18_接力/19.3b_对照/r2/1440-afternoon.webp) | [竖屏](../../V18_接力/19.3b_对照/r2/390-afternoon.webp) |
| dusk | [桌面](../../V18_接力/19.3b_对照/r2/1440-dusk.webp) |  |
| night | [桌面](../../V18_接力/19.3b_对照/r2/1440-night.webp) | [竖屏](../../V18_接力/19.3b_对照/r2/390-night.webp) |

并排图取自当前生产页面，保留海报画面用于对照，右侧为只读桌面 R1 原型的对应时段。作者裁定的三字族、390 px 入口位置和眉题设定沿用 r1。九图中 9/9 与上版并排图解码像素完全相同。正常海报接替另在真实 3D 启动下录制。每 40 ms 取最近一次已送达的画面，桌面和手机实际收到 13 和 25 帧。[桌面逐帧](../../V18_接力/19.3b_对照/r2/1440-poster-to-3d-40ms.webp) · [手机逐帧](../../V18_接力/19.3b_对照/r2/390-poster-to-3d-40ms.webp) · [逐格来源与淡出事件](../../V18_接力/19.3b_对照/r2/poster-handoff.json)

## 本机交付状态

通用门禁为 61 PASS、4 N/A、0 FAIL。G1 独立判定为 FAIL。本轮没有新建版本快照、提交、推送或发布。当前生产目录为 `site/dist/`，可复跑的回环地址、构建散列和相对 r1 的五处源码变更均已登记。阶段停在作者授权的这次返工。[门禁全文](static-gate-utf8.md) · [构建指纹](production/build.json)
