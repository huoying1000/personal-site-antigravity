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

V17 首屏使用无哈希的根地址。规划书中的 `#/` 在当前 V17 路由解析中会进入散页，因此不能用来采书桌首屏。
