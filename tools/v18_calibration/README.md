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
