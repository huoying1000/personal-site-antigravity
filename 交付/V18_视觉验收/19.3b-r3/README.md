# 19.3b-r3 首屏纸本字体复测

**停机，本机保留候选及全部证据。** 正式构建 SHA-256 为 `b1f32051ec1b798e434e93e01c6896d54e223f0eed89859cfe65947738384dbc`。独立 Edge 冷启动的 FCP 中位数为 NET-A 456、NET-M 496、NET-S 620 ms，均超过 r2 的 180、304、496 ms。NET-A 和 NET-M 也超过原 G1 的 200、400 ms。[总指标](metrics.json) · [校验过的本机构建](build.json) · [逐次原始样本](formal/g1-final.json) · [逐请求字体实传](formal/font-requests.json)

## 诊断与修复

对 r2 的六次独立自动分档诊断中，一次自然进入纸本。① 排除 preload / CORS 失配，两条预载各复用一次，同源凭据与实际请求头一致。② 支持纸本首屏载入完整字体表。完整表与多个同 URL 的字形声明导致 57 个字体请求，共 1,065,392 B。③ 排除本次复现中的 6 秒带宽超时因果。GPU 读回 p50 为 49.8 ms，超过原 22 ms 分界，约 568 ms 进入纸本。完整宋体表在约 623 ms 才发出，6000 ms 是 NET-A 采样器的观察期限。[逐假设证据表](diagnosis/README.md) · [r2 网络与状态](diagnosis/auto-cold-1.json) · [r2 纸本浏览器 trace](diagnosis/r2-forced-read.trace.json.gz)

本次为书房纸本生成同源宋体补充切片，沿用首屏已有字形。书房纸本直接使用两个切片，其他需要完整宋体的页面按原入口加载，每个切片 URL 在完整表内合并为一条声明。三份首屏字体与 r2 的 SHA-256 均相同，新增纸本切片为 7,508 B。[字形覆盖、文件散列及声明计数](controls/font-assets.json)

GPU 分档、400 ms 动画、观察器和网络阈值均保持原值。[纸本实传与实际渲染字体](controls/r3-paper-1440.json) · [r3 纸本浏览器 trace](controls/r3-forced-read.trace.json.gz) · [三视口独立纸本对照日志](controls/control.log)

| 档案 | 宽 × 高 | 纸本请求数 | 字体净荷 B | 重复 URL | 完整宋体表 |
| --- | --- | --- | --- | --- | --- |
| read | 1440 × 900 | 4 | 24064 | 0 | False |
| read | 390 × 844 | 4 | 24064 | 0 | False |
| read | 360 × 780 | 4 | 24064 | 0 | False |

## 正式批次

三个档案，各五次。每次新起一个独立 Edge 浏览器进程及冷缓存上下文，原始观察器保留。CDP 在现有网络会话被动记录请求 ID、URL、发起栈、起止时点、传输净荷和含头传输字节。每个字体均逐请求核对 Content-Length 与 Resource Timing，重复请求逐笔计入。请求记录中 `mode` 字段是 referrerPolicy，真实请求模式见 `requestHeaders.Sec-Fetch-Mode`。[正式协议](formal/protocol.md) · [回放程序](replay/official-cold.py) · [采样前保留的单进程批次](shared-process/g1-final.json) · [该批逐请求记录](shared-process/font-requests.json)

| 档案 | FCP 中位数 / r2 基线 ms | 海报 ms | 入口 ms | 3D 接替 ms | CLS | 长任务 |
| --- | --- | --- | --- | --- | --- | --- |
| NET-A | 456 / 180 | 312.5 | 112.2 | 1191.7 | 4.99975887345679e-06 | 2 |
| NET-M | 496 / 304 | 496.6 | 269.7 | 1716 | 0 | 3 |
| NET-S | 620 / 496 | 850.8 | 376.8 | — | 0 | 2 |

| 网络档 | 次 | Edge PID | FCP ms | 海报 ms | 入口 ms | 3D 接替 ms | 长任务 | 字体请求 | 字体 B | 重复 URL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NET-A | 1 | 118056 | 456 | 309.3 | 112.2 | 1178 | 2 | 3 | 16556 | 0 |
| NET-A | 2 | 36748 | 468 | 326.5 | 115.2 | 1191.7 | 2 | 3 | 16556 | 0 |
| NET-A | 3 | 155096 | 452 | 454.2 | 115.9 | 1196.5 | 2 | 3 | 16556 | 0 |
| NET-A | 4 | 35612 | 456 | 312.5 | 101.4 | 1177.5 | 3 | 3 | 16556 | 0 |
| NET-A | 5 | 152776 | 452 | 300.2 | 103.8 | 1207 | 3 | 3 | 16556 | 0 |
| NET-M | 1 | 144496 | 496 | 496.4 | 273 | 1736.3 | 3 | 3 | 16556 | 0 |
| NET-M | 2 | 47516 | 496 | 496.6 | 279.4 | 1716 | 3 | 3 | 16556 | 0 |
| NET-M | 3 | 141592 | 504 | 512.6 | 269.7 | 1711.7 | 3 | 3 | 16556 | 0 |
| NET-M | 4 | 47692 | 456 | 559.1 | 225.6 | 1734.5 | 3 | 3 | 16556 | 0 |
| NET-M | 5 | 23592 | 476 | 495.2 | 246.9 | 1692.1 | 3 | 3 | 16556 | 0 |
| NET-S | 1 | 121340 | 612 | 826.9 | 374.9 | — | 2 | 3 | 16556 | 0 |
| NET-S | 2 | 92396 | 616 | 850.8 | 372.6 | — | 2 | 3 | 16556 | 0 |
| NET-S | 3 | 41604 | 652 | 858.6 | 392.5 | — | 2 | 3 | 16556 | 0 |
| NET-S | 4 | 58140 | 620 | 871.7 | 376.8 | — | 2 | 3 | 16556 | 0 |
| NET-S | 5 | 114712 | 644 | 831.4 | 397.2 | — | 2 | 3 | 16556 | 0 |

长任务单位为次，原窗口为导航后 3000 ms 内开始且时长超过 50 ms 的任务。NET-S 首帧无原阈值。“—”为原观察器返回空值。超过原时限 150% 的样本为 NET-A fcpMs 第 1 次 456 ms, NET-A fcpMs 第 2 次 468 ms, NET-A fcpMs 第 3 次 452 ms, NET-A fcpMs 第 4 次 456 ms, NET-A fcpMs 第 5 次 452 ms。r2 的 180 / 304 / 496 ms 基线来自同一进程的冷缓存上下文；本次仍按作者指定数值验收。只读阶段 r2 的六个独立进程在 NET-A 的 FCP 为 468、472、456、460、452、464 ms，与正式数据分开，不能用于替换 r2 基线或判定字体修改造成了时间差。单进程批次、独立 trace 与校准批次均单独留存。[五次范围及阈值](formal/g1-final.json) · [逐档字节预算](formal/bytes-final.json)

## 校准和门禁

| 项目 | 好样本组 1 / 2 | 坏样本 | 校准 |
| --- | --- | --- | --- |
| fcpMs | 88 / 88 | — | PASS |
| posterMs | 70.2 / 74.6 | 1552.4 | PASS |
| domEntryMs | 38 / 36.9 | — | PASS |
| firstFrameMs | 480.1 / 483.3 | — | PASS |
| cls | 0 / 0 | — | PASS |
| longTasks | 2 / 2 | 3 | PASS |
| manifest | PASS / PASS | FAIL | PASS |

| 项目 | 结果 |
| --- | --- |
| actual font transfers | PASS |
| G1 | FAIL |
| G2 | PASS |
| G3 | PASS |
| G4 | PASS |
| G1 calibrations | PASS |
| strictMobile | PASS |
| finalSampleCount | PASS |
| composition | PASS |
| normal fade | PASS |
| asset checks | PASS |
| poster calibration | PASS |
| routes | PASS |
| fallback | PASS |
| screen regressions | PASS |
| guard | PASS |
| unit | PASS |
| disk | PASS |
| font requests (all 15) | PASS |
| NET-A observed all five first frames | PASS |
| NET-M each <=4 long tasks | PASS |
| NET-A FCP median <= r2 | FAIL |
| NET-M FCP median <= r2 | FAIL |
| NET-S FCP median <= r2 | FAIL |
| independent Edge cold processes | PASS |
| forced paper font on three viewports | PASS |

通用门禁计数为 {'PASS': 61, 'N/A': 4}。保护清单 160/160，旧站 14/14、V18 32/32。单元测试 22 项、内容包测试 18 项。海报最低文字对比度 4.61，最小触控区 44 px，横向溢出 0 px。[校准表](calibration.json) · [G2](g2.json) · [G3/G4](g34.json) · [保护守卫](guard.log) · [通用门禁](static-gate-utf8.md) · [三视口及旧链](browser.json) · [回焦](paper-focus.json) · [无脚本、旋转及淡出](fallback-rotation-fade.json)

## 原资产与同一时段 R1 对照

16 项发布资产（14 张海报、清单和分享图）、场景输入、两套各 14 帧原图均经 SHA-256 校验。两份只读原型及此前证据目录保留原散列。九张并排图从本候选回环与只读 R1 重新捕获。三字族、390 px 入口位置及眉题沿用作者裁定，原 r2 截图器会给候选额外注入完整字体表。本次按真实页面字体截图。对 r2 与 r3 分别用相同截图方法复核，9/9 张并排图逐像素相等，左侧候选画面最大平均 RGB 差为 0.0000/255。[同口径像素核对](controls/same-capture-pixels.json)

七个时段在 1440 和 390 上另测对比度，360 做入口及排版回归。[资产散列](verified-hashes.json) · [旧证据清单](diagnosis/baseline-evidence.json) · [逐图校验](comparisons.json) · [对比度](poster-contrast.json) · [390 与 1440 逐帧映射](../../V18_接力/19.3b_对照/r3/poster-handoff.json)

- [1440-afternoon.webp](../../V18_接力/19.3b_对照/r3/1440-afternoon.webp)
- [1440-dusk.webp](../../V18_接力/19.3b_对照/r3/1440-dusk.webp)
- [1440-late_night.webp](../../V18_接力/19.3b_对照/r3/1440-late_night.webp)
- [1440-morning.webp](../../V18_接力/19.3b_对照/r3/1440-morning.webp)
- [1440-night.webp](../../V18_接力/19.3b_对照/r3/1440-night.webp)
- [1440-noon.webp](../../V18_接力/19.3b_对照/r3/1440-noon.webp)
- [1440-predawn.webp](../../V18_接力/19.3b_对照/r3/1440-predawn.webp)
- [390-afternoon.webp](../../V18_接力/19.3b_对照/r3/390-afternoon.webp)
- [390-night.webp](../../V18_接力/19.3b_对照/r3/390-night.webp)

- [1440 正常淡出逐帧](../../V18_接力/19.3b_对照/r3/1440-poster-to-3d-40ms.webp)
- [390 正常淡出逐帧](../../V18_接力/19.3b_对照/r3/390-poster-to-3d-40ms.webp)
- [1440 原始逐帧及时间戳](../../V18_接力/19.3b_对照/r3/frames/1440/index.json) · [390 原始逐帧及时间戳](../../V18_接力/19.3b_对照/r3/frames/390/index.json)

按作者停机条件，保留本地候选，未创建 r3 快照、提交或推送。
