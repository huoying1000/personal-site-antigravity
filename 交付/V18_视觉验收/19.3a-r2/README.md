# 19.3a-r2 纸本回焦与测试临时目录

**停机。** G1 PASS、G2 PASS、G3 PASS、G4 PASS，纸本 6/6。保留本机候选，等待作者裁定。本轮直接费用 ¥0，测试仅访问本机回环。

## 同一生产构建

轮次 `19.3a-r2-01`，基准提交 `aa284955faa91033559a1deb4b753af745503fbb`。生产构建 SHA-256 为 `84e4c21042cc221895f8fbe307ffa4d6c7c554f18ca8a00e537bfd5d118903d3`，回环逐文件复核 993 项。新快照 `V18_19.3a-r2_first-screen`，父快照 `V18_19.3a-r1_first-screen`，父 ZIP SHA-256 为 `6770ac18810d768c308babcbab5579b00d44cad4dcc2ae348e315d61c60577b9`。本轮前后复核 r1 原测量目录 26 项。[生产指纹](build.json) · [完整指标](metrics.json)

| 指标 | 五次原始读数 | 判定值 | 红线 |
|---|---|---:|---:|
| NET-A 3D 接替 | 1129.7、1155.0、1138.1、1112.6、1135.0 | 中位 1135.0 ms | ≤1200 ms |
| NET-M 长任务 | 4、4、4、4、4 | 中位 4 次 | ≤4 次 |
| NET-M 夜间移动书房 | 137832、137832、137832、137832、137832 | 最大 137832 B | ≤790000 B |

原 G1 入口、三档 CDP 配置、每次新上下文、3000 ms 长任务观察窗、Brotli 8 均沿用 r1。Poster 的 opacity transitionend 实测 400 ms。[逐次网络和计时](g1.json) · [传输分账](bytes.json) · [淡出、转屏与无脚本](fallback-rotation-fade.json)

## 纸本和回归

| 视口 | 点击纸本后的 activeElement | 纸本首访按下首个 Tab 后的 activeElement |
|---|---|---|
| 1440×900 | `H2#realm-reader-title[tabindex=-1]` | `H2#realm-reader-title[tabindex=-1]` |
| 390×844 | `H2#realm-reader-title[tabindex=-1]` | `H2#realm-reader-title[tabindex=-1]` |
| 360×780 | `H2#realm-reader-title[tabindex=-1]` | `H2#realm-reader-title[tabindex=-1]` |

三个纸本首访在 Tab 之前的 activeElement 均为 BODY。正常静态首屏五个场景的首个 Tab 是书房入口，无脚本首个 Tab 聚焦文字链接并可打开 HTTP 200 的文字页。P110 返回前后滚动 126→126 px，关联链接和书桌原入口回焦。P105 可立即收起并回焦原卡。 V17 14/14，V18 32/32。[焦点实录](paper-focus.json) · [静态与 V18](browser.json) · [V17 原始回归](v17-routes.json)

G3 两轮三境每 10 s 均录得 10 次回调，隐藏、离屏和被阅读层覆盖时全部为 0。坏样本录得 3010 次。G4 两轮好样本保持 cinema，注入负载后降为 light。三个视口手动纸本均释放上下文，切回轻盈均恢复单一上下文。G2 好样本两轮违规 0/0，坏样本违规 1。[G3/G4 原始记录](g34.json) · [G2 原始记录](g2.json) · [校准表](calibration.json)

## 临时目录与容量

测试启动器在启动 Node 测试进程前统一覆盖 TMP、TEMP、TMPDIR。内容夹具使用已解析的 D 盘根目录，调用内容管线子进程时显式传入环境。PowerShell 环境脚本将三项设置限定于当前进程。缺失和遗留父环境正样本中，子进程三变量、实际 temp 根均为 `D:\CodexSiteHandoff\website-cache\tmp`，写读探针成功。16 项坏样本为四个字段的空值、模拟 C 盘、模拟 E 盘及非绝对路径，逐项触发失败断言。内容管线及路径断言 18/18，宿主与路由 22/22，受保护文件 160/160。[子进程断言](temp-probe.json) · [内容测试](packs.log) · [守卫记录](guard.log)

| 磁盘 | 复测前可用 B | 复测后可用 B | 后减前 B |
|---|---:|---:|---:|
| C | 31,888,736,256 | 32,021,536,768 | +132,800,512 |
| D | 106,426,384,384 | 109,607,256,064 | +3,180,871,680 |

§5.1 七个受监测目录正增长合计 0 B，C 盘项目临时命中 0 项、0 B，按两者合计本轮项目 C 盘增量 **0 B**，上限 1,000,000 B。本轮创建的 D 盘内容夹具 14 项、39,567,214 B。逐路径名称及字节见回执。上轮 14 个 C 盘原路径只读复核，仍在原位的数量为 0。[起始盘面](disk-start.json) · [终止盘面](disk-end.json) · [归因与路径](disk.json)

本轮实现改动限于纸本标题回焦、测试入口与子进程环境。规格中卷一的素材和对比度指标沿用已验收来源。[通用红线](static-gate.md) · [回环候选](http://127.0.0.1:4478/?v18=1)

通用门禁脚本在输出含费用符号 `¥` 的表格时遇到 GBK 编码错误，退出码 1。原始输出保存为 `static-gate.md`，本轮缺少该表的逐行判定。已依作者指令在首次 FAIL 处停机，保留本机候选，未重跑门禁、提交或推送。

NET-A 首次 FCP 为 392 ms，超过 300 ms 的单次说明线，其余四次为 172、176、184、192 ms，中位数 184 ms。首样本来自新启动的 Edge；日志无法定量区分额外耗时来源。SwiftShader 在水合检查中记录了 ReadPixels 驱动性能告警。

盘面起止之间发生了一次 Orca 重启。重启后核对 993 个文件的回环指纹和六个焦点记录与重启前一致，G1–G4 使用重启前同一轮的原始样本。快照工具按惯例只收录站点和交付目录，两个仓库级测试脚本的本轮版本分别附在 [v18_env.ps1](test-tools/v18_env.ps1) 和 [paper_focus.py](test-tools/paper_focus.py)，原工作位置为 `tools/v18_env.ps1` 和 `tools/v18_calibration/paper_focus.py`。
