# r2 只读诊断

工作树生产目录与 4490 回环的 1006 个文件逐一相同，指纹为 `5e3ee7cf4612f8b082afa1244ac979f484304baddfe9452c09f6ee10e8ba17a9`。以下六次自动分档各自启动独立 Edge 进程，关闭缓存，使用原 NET-A 档和 G1 观察器。只读探针另记录 WebGL 调用、宿主状态、请求发起栈、请求头、CDP 请求 ID 与净荷。本机测试 cookie 仅用于验证同源凭据，记录只含布尔值。[基线](build.json) · [六次结果与纯读对照](cdp.log)

| 假设 | 判定 | 证据 |
| --- | --- | --- |
| ① preload 与 CSS 的跨域或凭据模式不一致 | 排除该原因。HTML 的两条字体预加载为 `as=font` 和 `crossorigin=anonymous`，F6 与 F4 各发一次。两者及 CSS 触发的 F1 均带 `Sec-Fetch-Mode: cors`、`Sec-Fetch-Site: same-origin` 和同源测试 cookie。F1 自身没有 preload。 | [实际属性、请求头、发起栈及 ID](auto-cold-1.json) |
| ② 首屏加载完整字体表 | 支持，限定于纸本回退。常规 3D 只需三个首屏切片，共 16,556 B。回退的 React effect 追加 `/fonts/F1-400.css`，其中多个独立 @font-face 指向同一文件。真实自动回退共发生 57 个 WOFF2 请求，首屏宋体文件出现 41 次，字体净荷合计 1,065,392 B。显式纯读对照复现同一路径。 | [自然回退](auto-cold-1.json) · [正常 3D](auto-cold-2.json) · [显式纯读](forced-read-control.json) |
| ③ 字体竞争导致 3D 等待超过 6 秒后回退 | 在复现样本上排除。WebGL2 上下文获取耗时 155 ms。只来得及完成一笔同步读回，实测样本 p50 为 49.8 ms，超过原 22 ms 纯读分界。567.9 ms 已进入 READ_ONLY，570.3 ms 可见纸本 DOM，623.3 ms 才请求完整宋体表，668.4 ms 收到该表。6000 ms 是采样器等待必测项的 NET-A 观察期限。 | [事件、资源 Performance Timeline 与分档数据](auto-cold-1.json) · [原观察器](../../../../tools/v18_perf_gate.py) |

r2 当时的正式数据没有同步 GPU 栈，不能据此还原当时的精确读回耗时。本次自然复现与原失败样本的 3D 缺值、资源路径和字体总量一致。六次中的其余五次进入 cinema，测得 p50 为 4.1–4.3 ms。此次只对已证实的纸本字体路径定点修复。分档算法、读回样本及档位阈值沿用原版。
