# 19.3b 审美返工回执

你现在只需要：裁定是否另行授权只修复四张日间海报的 WebP 编码峰值，并在相同红线下完成验收。

**判定为 FAIL，按 H-2 停机。** 作者批准的一轮同模型审美返工已用。原有资产门禁在清晨 780w 首次报错，退出码 1。停机后只读核对全部 14 张成品，另有三张越线。四张对应的 Blender PNG 以及编码前的 RGB 图最高通道均低于 250。越线出现在有损 WebP 编码及解码这一段。阈值适用于交付给浏览器的像素，保留现行判定。见 [门禁错误](asset-gate.log)、[逐图数值、坐标及 RGB](asset-pixels.json)、[汇总](metrics.json)。

| 时段与规格 | 编码前最高通道 | WebP 解码后最高通道 | ≥250 像素 | 局部原尺寸截图（截自解码图） |
|---|---:|---:|---:|---|
| 清晨 780w | 243 | 251 | 1 | [局部](study-morning-780w-B4.png) |
| 正午 1440w | 246 | 255 | 37 | [局部](study-noon-1440w-B4.png) |
| 正午 780w | 244 | 251 | 5 | [局部](study-noon-780w-B4.png) |
| 午后 1440w | 245 | 255 | 2 | [局部](study-afternoon-1440w-B4.png) |

## 范围与验收

| 项目 | 本轮实绩 | 判定 |
|---|---|---|
| 14 张海报与分享图 | 海报合计 566,928 B，单张最大 56,740 B，分享图 37,020 B。四张海报合计 45 个像素越线 | 字节项通过，B4 失败 |
| 夜景、白天的光线 | Blender 脚本调整三个暗时段的群青墙面补光和三个白天时段的主光。沿用原机位、版画、色温和仰角；黎明前两帧复用。首轮共 14 张，第二轮停机时已有 12 张可比且散列一致 | [逐原帧散列](render-inventory.json)，审美待判 |
| 过渡与构图 | 候选 CSS 使用当前 paper 背景、160 ms 海报淡出、160 ms 延迟后 240 ms 的 canvas 淡入；减少动态直接切换。改动了书房相机取景与墙面延展，390 的图像上边界设在 46% 高度，桌面左侧留给文字。既有渐变最大 33% | 已改源码，实际帧与两态 ≥4.5 待测 |
| 入口与字体 | 静态入口和水合后入口均采用书房、花房、人物档案馆、杂志。复用原字体管线，字包同步给出三款首屏字体合计 15,264 B | [字包同步记录](pack-sync.log)，每次浏览器实际传输与重复数待测 |
| 生产、真实 GPU G1–G4、保护与通用门禁 | 资产检查位于生产构建前，本轮正式样本 0 个 | 未执行，生产指纹与新快照均无 |
| 原型并排与交接逐帧 | 本轮在截图前停机；上轮九图及长图仍归原基线 | 本轮无截图批次、总图或 Claude 复看 |
| 存储 | C 可用从 29,567,332,352 B 到 29,556,277,248 B，项目监控目录增量与临时命中均 0 B。D 从 107,400,183,808 B 到 107,376,390,144 B | D 盘重定向通过，见 [H-6 记录](disk-watch-end.json) |

[校准记录](calibration.json) 标出了 B4 的 249 / 250 / 251 边界。G1–G4 的校准与浏览器实测尚未启动。原始 PNG 位于 `D:/CodexSiteHandoff/website-cache/tmp/19.3b-art-r1/render-1/`，第二轮现有文件在同级 `render-2/`。第二轮在 B4 停机时中止。既有 tier-probe、scheduler、字体切片和 Blender 生成流程均沿用。

## 现成方案检索

每项先筛官方资料及既有实现，均选定本机已装工具或规范。新增安装、联网运行依赖、生产依赖包增量均为 0。下表分别记录本轮实际使用和停机前已选定的方案。

| 做什么 | 采用名称、版本与本轮状态 | 星数、维护者、正式发版 | 许可证与来源 |
|---|---|---|---|
| 文字对比度 | 选用既有 `tools/v18_poster_sheet.py` 的 sRGB 相对亮度和透明度合成，依据 WCAG 2.2 SC 1.4.3 / G18 逐字框扫背景。两态测量待执行 | W3C WAI；规范按推荐版本维护，无独立软件仓库星数。随项目执行，增包 0 B | 规范使用 W3C Document License，本地方法已有；未引入第三方扫描器。[G18](https://www.w3.org/WAI/WCAG21/Techniques/general/G18) |
| OKLCH 配色计算 | 复用已验收的 `site/src/theme/palette-runtime.mjs`，以 CSS Color 4 的 OKLab / OKLCH 定义核对。场景使用现有 paper 与群青角色，PNG 沿用既定色值 | W3C CSSWG，Level 4；工程自有函数与规范均无独立库星数和包发版。增包 0 B | W3C Document License，规范引用；工程函数随基线版本。未安装色彩库。[CSS Color 4](https://www.w3.org/TR/css-color-4/) |
| 逐帧真实截图 | 选用既有 Playwright 1.65.3 + 完整 Chromium 159.0.8154.6 r1255，CDP Page.startScreencast 及帧元数据。本轮停在截图前 | Playwright 核心约 102k 星，Microsoft；Python 最近正式版 2026-12-01。CDP 1.3 随浏览器提供，无独立星数。D 盘已有浏览器 | Playwright Apache-2.0，Chromium BSD 及随附第三方声明；CDP 随平台。[Playwright](https://github.com/microsoft/playwright) · [发行记录](https://pypi.org/project/playwright/) · [CDP Page](https://chromedevtools.github.io/devtools-protocol/tot/Page/) |
| 像素比对 | 实用 Pillow 13.0.0 的解码、ImageChops、通道直方图与极值，逐幅定位成品超限坐标。相同 PNG 文件用标准库 SHA-256 对比 | Pillow 约 14k 星，python-pillow 维护组，最近正式版 2026-10-16。现成本地虚拟环境，增包 0 B | 本版在 PyPI 声明 MIT-CMU。仅 D 盘离线验收，项目不分发 Pillow。[ImageChops](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html) · [仓库](https://github.com/python-pillow/Pillow) · [版本与许可](https://pypi.org/project/pillow/) |

## 交接及暂存范围

本轮应暂存文件为 **0**。候选有 42 项产品与工具改动，逐文件路径及 SHA-256 见 [候选清单](candidate-changes.json)。以 HEAD `cf5dfbe57486b2aff36a7adbe476f7e1539a0b31` 为基线，清单散列为 `3151d775304d657cc912c5158d9306b6a576aa5ebaa50cb0b6036c437b634ba2`。本轮未生成生产构建，该散列仅标识这 42 项改动。初轮 Claude 单与接力卡仍在既有提交。协调者的 CONTINUE_HERE、看板和交接文件仍由协调者管理。工人只落盘候选及本目录证据，未暂存、提交或推送。
