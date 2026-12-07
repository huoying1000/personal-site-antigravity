# 首屏 trace 与试验记录

使用 Edge DevTools Protocol 的 Tracing、浏览器 CPU 采样与原 G1 观察器，分别在 r1 和候选的回环生产页面冷启动。采样会增加开销。正式门禁数据来自独立的无 trace 浏览器批次。

| r1 NET-M 时间 | 主线程或解码线程所见 |
| --- | --- |
| 约 258 ms | 84 ms 主线程任务。G1 观察器检验静态入口可见性，触发约 63 ms 布局。 |
| 约 345 ms | 图像解码任务约 5 ms。该样本未出现海报解码直接占用主线程 50 ms 的证据。 |
| 约 546 ms | 91 ms 微任务。CPU 栈进入宿主创建 WebGL 上下文及分档探测，包含同步读回。 |
| 约 1024 ms | 151 ms 微任务。Three.js 首帧准备材质程序、上传纹理、设置缓冲大小并实际绘制。 |
| 约 1530–1640 ms | 完整宋体表开始加载；随后发生布局和一次约 59 ms 的渲染回调。该 trace 可确认时间重合，不能唯一归因到字体。 |

[r1 移动原始 trace](r1-mobile.trace.json.gz) · [CPU 栈与时序](r1-mobile-timeline.txt) · [r1 桌面原始 trace](r1-desktop.trace.json.gz) · [桌面时序](r1-desktop-timeline.txt)

开发试样先把海报移到 head 选源，给图像加异步解码提示，在关键 CSS 中引用书房实际用到的宋体切片，随后将 GPU 探测分成短任务。前三次移动端不带 trace 的长任务为 3、3、3。桌面第一轮有一次未观察到 3D 首帧，完整样本留存在案。进一步调整浏览器加载 React 外壳的时机后，三次移动端为 3、2、3。此时试样采用独立启动模块，最终实现改为对 Vite 已生成的入口和预加载标签统一调度，以保持静态依赖守卫的覆盖范围。[第一次开发采样](development-1.json) · [第二次开发采样](development-2.json)

移动设备禁用缓存时，旧字体表的多个 unicode-range 规则指向同一个 WOFF2。URL 去重统计会把多次传输合并。直接对 Chrome 的 ResourceReceivedData 和 ResourceFinish 事件求和，确有重复传输。中间试样的首屏宋体切片重复 41 次，净荷合计 432,632 B。之后试过等到画质面板进入视口再加载完整字表，但移动样式本来就把面板放在首屏下缘，仍会触发。最终使用标题、副题和入口已经覆盖的首屏切片。画质控件沿用其自身字族，纸本与其他空间按需要加载完整字表。[中间试样网络事件](final/r2-font-network.txt) · [逐请求字节核对](production/font-transfer.json)

最终生产指纹为 `5e3ee7cf4612f8b082afa1244ac979f484304baddfe9452c09f6ee10e8ba17a9`。同条件 NET-M 诊断中，首屏宋体只传一次，净荷 10,552 B。首个海报请求约在 140 ms 发出，可见的早期解码任务约为 5.7 ms 与 4.4 ms。长任务观察器记录 102 ms、160 ms，分别对应首次可见性检验触发布局和 Three.js 首帧。该运行的 CPU 栈中，分档探测没有形成超过 50 ms 的独立任务。[最终移动 trace](production/r2-mobile.trace.json.gz) · [CPU 栈与时序](production/r2-mobile-timeline.txt) · [字体网络事件](production/r2-font-network.txt)

在独立启动浏览器的正式批次，NET-A 第一次观察不到 3D 首帧，出现完整宋体表并产生重复传输。五个 NET-M 成功进入 3D 的样本均只传三份首屏切片，各 16,556 B。随校准运行的另一浏览器批次有完整的五个 NET-A 首帧，中位数 1158.8 ms；这批数据不能补入正式冷启动样本。更冷的 GPU 初始化与纸本回退路径仍需区分。正式失败样本没有同步 GPU 调用栈，仅凭请求列表无法坐实触发分支。[正式批次](production/g1-final.json) · [校准与参考批次](production/g1.json)

另起浏览器进行的一次 NET-A 调试复现进入 cinema，探测用时 69 ms，读回中位数 4.5 ms，3D 首帧约 1141 ms。该次未复现正式批次的回退，保留其宿主状态和 trace 供核对。[独立调试读数](production/cold-desktop-diagnostic.json) · [独立桌面 trace](production/cold-desktop-diagnostic.trace.json.gz)
