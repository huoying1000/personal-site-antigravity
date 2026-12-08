# 卷二测法自证

从项目根先执行 `. .\tools\v18_env.ps1`。在 `site/` 完成生产构建，再启动 `npm --prefix site run preview`。

```powershell
python tools/v18_perf_gate.py --calibrate g1 --url http://127.0.0.1:4285/ --out '交付/V18_视觉验收/19.0/g1.json'
python tools/v18_disk_budget.py --dist-ledger --json
python tools/v18_gate_check.py --stage 19.0
```

可用 `--chromium-executable` 指定本机 Chromium 或 Edge。浏览器用临时配置，每次访问都是新上下文，并通过 CDP 禁用缓存、设置网络限速与 CPU 降速。安装 Chromium 时沿用 D 盘 `PLAYWRIGHT_BROWSERS_PATH`。

已知好样本在 NET-A 跑两组，每组 5 次。三种坏样本分别延迟海报、增加长任务、将 Three.js 接入入口静态图。计时读数报告 5 次样本、中位数和极值。CLS 按布局偏移会话窗口累计，CLS 和长任务观察至导航后 3 秒。海报计时在图像解码和两次动画帧机会后读取，入口实际试聚焦并检查按钮命中区域。V17 从书桌就绪状态推断 3D 替换完成。V18 的 `data-v18-poster` 与 `data-v18-first-frame` 两个探针由首屏阶段接入。NET-S 无强制 3D 首帧门槛。

V17 首屏基线按 NET-A、NET-M、NET-S 各跑 5 次，读数为空代表该次采集未观察到事件。19.0 的门禁以校准结果为准。线上压缩字节和 V18 首屏的正式门禁留到相应首屏与总检阶段。

## G2 单宿主与释放

```powershell
python tools/v18_perf_gate.py --calibrate g2 --url http://127.0.0.1:4285/
```

脚本打开生产预览的 `?v18=1&debug=1`。两个独立页面各走十轮书房 → 花房 → 档案馆 → 书房，减少动态用于压缩重复操作。每次交付读取同境首次进入基线、旧账本、着色器程序、WebGL 原生纹理、ImageBitmap、ObjectURL、文档监听器，以及定格画布清零和移除次数。测试脚本只注入测试页面，在坏样本最后一次离开档案馆时保留一个真实纹理句柄。即使 Three.js 自身计数已经归零，原生纹理对同境基线的差值仍为 +1。原始读数保存在 `交付/V18_视觉验收/19.1b/g2.json`。

转场长图独立采自正常动效。以 Chrome DevTools Protocol 的合成帧时间戳与页面状态日志对齐，在每个 40 ms 刻度选用当时最新的实际画面。慢加载样图给微缩屋模型请求增加 840 ms 等待，冷缓存耗时报告单独采样。

V17 首屏使用无哈希的根地址。规划书中的 `#/` 在当前 V17 路由解析中会进入散页，因此不能用来采书桌首屏。

## G3 静止与 G4 工作耗时

运行 `python tools/v18_perf_gate.py --calibrate g3,g4`。G3 在每境最后输入 20 秒后，按回调实际发生时间计满 10 秒。隐藏状态通过事件模拟，离屏通过真实 IntersectionObserver，覆盖通过文字版入口。独立坏样本留下一个永久的 ambient 动画循环。每次时钟绘制完成才安排下一拍，恢复后直接读取当前时段。

G4 使用 Edge 的实际图形后端，390×844、电影档、CPU 6×。好样本与坏样本运行同一书房，在坏样本每帧第一次绑定帧缓冲时增加 30 ms 工作。报告记录 GPU 名称、注入帧数、两组 120 个实际帧的 P95、降档后境名和上下文数。另做的 SwiftShader 软件光栅对照在 CPU 6× 下出现真实慢帧，原始失败记录单列。计时器读取 GPU 查询结果与 CPU 工作耗时的较大值。迭代校准后，检查 `g34.json` 中的 `calibration` 和各档实测数据。

运行 `python tools/v18_ktx2_eval.py --encoder <basisu-1.16.3>` 可重新实编、转码并生成 200% 纹理对照。环境沿用卷一的 D 盘缓存，测试 HTTP 服务只监听回环地址。编码与转码的中间文件保存在站点之外。

## 19.4a 机测工装：G5 自证、故障注入、压测、首屏矩阵

先 `. .\tools\v18_env.ps1`，在 `site/` 生产构建后 `npm --prefix site run preview`。所有浏览器脚本共用 `tools/v18_rig.py`：真实 GPU 的 Playwright Chromium（`channel=chromium`，不加 SwiftShader），WebKit 为 Playwright 自带，浏览器目录固定为 D 盘 `website-cache/playwright`。时段用 `page.clock` 固定本地时间，不改站点代码。

```powershell
python tools/v18_perf_gate.py --calibrate g5      # 只验检查器本身；好样本 PASS、坏样本 FAIL
python tools/v18_fault_inject.py --stage 19.4a     # §2.7 五类故障，两尺寸实拍（19.4b 用 --stage 19.4b，无例外）
python tools/v18_stress.py --engine chromium      # 30 轮 + 15 分钟停留，写 metrics/stress-chromium-run1.json
python tools/v18_stress.py --engine webkit        # 单列回归信号
python tools/v18_perf_gate.py --calibrate rig     # 把上述三项并入 19.4a/metrics.json 的 calibration
python tools/v18_gate_check.py --gate 19 --dry-run  # 只读，不写 Gate 文件
python tools/v18_first_screen_matrix.py --set base  # C1–C5 首屏矩阵（另有 extra / boundary / webkit / b780）
python tools/v18_c3_scan.py                       # C3 静态扫描，非 0 退出即有命中
```

**G5（`tools/v18_calibration/g5_fixtures.py`）**：GLB 里每个静态网格必须有第二套 UV（`TEXCOORD_1`）；实时灯只许 1 盏方向光 + 1 盏聚光（聚光 penumbra ≥ 0.6，按 three.js 约定 `1 − inner/outer`），不得有点光；静态件不得投实时阴影。脚本生成一个好样本和两个坏样本（缺第二 UV；多灯加 penumbra 0.3），逐个子进程调用检查器并记录退出码。本卷没有正式烘焙境，所以只证检查器；正式判定从 Gate 20 起。

**故障注入**：A1 §2.7 的五类——`getContext` 拦截的无 WebGL、`WEBGL_lose_context.loseContext()`、GLB 与贴图 404、音频 404、`manifest.v1.json` 404。每类在 1440×900 和 390×844（DPR 3）各跑一次，核对三件事：文字版/入口 DOM 可读（标题可见、四个入口、点按目标 ≥44 px）、点「花房」后哈希变为 `#/conservatory` 且焦点不落在 `body`、`history.back()` 回到 `#/study` 且入口仍在。每步原尺寸实拍。判定只认 `triggerSeen is True`（严格布尔：缺键、字符串、`False` 都不算），并要求触发证据一致、回退断言通过。触发证据：宿主进入 `READ_ONLY`（无 WebGL）、`loseContext()` 确实调用、路由 404 确实命中对应文件。未触发记「未触发」，不计通过。N/A 只限 `NOT_APPLICABLE_BY_STAGE` 列出的阶段与类：19.4a 只允许 `manifest-404`（运行时无消费者），汇总写「4/4 适用项通过，manifest-404 N/A」。**19.4b 及以后没有任何例外**：正式页面必须重新注入 manifest，未触发即 FAIL；`--stage` 为必填，`v18_gate_check.py` 遇到不允许的 N/A 一律判 FAIL。音频走旧首页的访客路径（展开设置 → 开启声音），回退还要求出现「重试声音」。已有原始数据可用 `python tools/v18_fault_inject.py --stage 19.4a --resummarize FILE...` 重判，原汇总保留在 `summaryAsRun`。

**压测**：同一页面连走 30 轮 `study → conservatory → archive → study`，不重载。轮次里交替 `afternoon`（15:30）与 `night`（21:30）的灯光模式、竖屏与横屏，5 次前后台（`document.hidden` 事件模拟加真实第二标签页前置），10 次快速连点打断，结束后停留 15 分钟，每 30 秒取样。每轮断言：0 次 `webglcontextlost`、页面加载计数不变、1 个 WebGL 上下文、定格 canvas 静止时为 0、旧境账本 0、同境同档账本与 `renderer.info.memory` 回到首次基线、lite 绘制缓冲 ≤0.5 MP、帧工作 P95 ≤22 ms；rAF 间隔只记录。失败轮记轮次、状态与账本快照后继续。首次结果文件不覆盖；重跑只用 `--only 7,12 --tag rerun1`。Playwright WebKit 没有 iOS 的内存与 GPU 行为，只算回归信号；报告只写「应用侧零遗留与观测趋势」，不写「显存已测」。

**HUD**：`?debug=hud` 才经动态 `import()` 加载 `debug-hud.mjs`；普通路由没有该模块请求。`?debug=` 任意值都会启用 `window.__v18Debug.hud()` 所需的宿主计数（绘制回调计数每秒折算为 rAF/s），不带 `debug` 时一行计数代码都不跑。HUD 用定时器每 500 ms 读一次快照，不占 rAF。

**C3 静态扫描**：`v18_c3_scan.py` 在首屏样式里查精确宽度媒体规则、−42/−109/−125/−134 px 位移和 `aria-label` / 中文选择器，命中数写入 `metrics/c3-scan.json`。旧版 `first-screen.css` 同扫 22 处，现在 0 处。

**C5**：`axe-core@4.14.1` 精确锁定为 devDependency，`site/node_modules/axe-core/axe.min.js` 由 Playwright 注入页面，全程离线；critical/serious 清零，moderate/minor 只记录，触控尺寸另有自写检查。
