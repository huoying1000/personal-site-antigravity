第三轮（部分落地）：全站真实构建 exit 1，旧规则 255→253，英文字母 1，英文单词 0，合计 254（上轮 338）；字体已找到，pack:sync 完整通过；INV-01 160/160；夹具 10/10。排除表与作者原句放行因权限拦截未落地

# Phase 20.0 第三轮 · 公开数据源修复（部分落地，脱敏版）

| 项 | 结果 | 说明 |
|---|---|---|
| F1-400.otf | 找到 | `D:/CodexSiteHandoff/v18-sources/fonts/F1-400.otf`；SHA-256 与 `site/public/fonts/index.v1.json` 的 sourceSha256 一致；经既有环境变量 `V18_SOURCES=D:/CodexSiteHandoff/v18-sources` 接入（`fonts.mjs` 的 originalFontDir），未改代码 |
| pack:sync | 完整通过 | `--check` 与写入模式均 exit 0，未跳字体、未用替代文件 |
| ask/index.json 事件行 | 已剔除 | 199→197 行，2 条 event 行（含作者点名两条标题的摘要）已删；人物行仍只有 id/kind/title/tags；a34-search.mjs 的"人物与事件"快捷项原指向这两行，现为空列表 |
| 公开关系图（a31-public-ties） | 构建投影 | 受保护源文件不动；`publicProjection()` 构建插件让包只收到去事件的副本：无 event 节点、无 person_event/event_story 边，人物节点只留 id/kind/label/href（均由别名派生）；包内已搜不到事件 id 与两条标题 |
| 搜索索引人物行 | 已改 | 容器 id/kind/route/focusKey 加 `person` 对象，`person` 恰为 alias/display/label/kind/themes（仅名）/relation_line，复用 projectPerson 与既有 relation_line；无 top、无次数、无 title/text 副本；155 行 |
| 新增回归 | 通过 | 搜索索引人物行键集合、ask 无事件行、关系图投影；pack-sync 夹具期望值同步（privacySegments 88） |
| 误报排除（纯日期 YYYY-MM、presentation） | 未落地 | 写入扫描器的排除代码被权限分类器拦截，未改任何扫描规则 |
| 作者原句逐句放行、C2-INTEREST-02 句移除 | 未落地 | 同上被拦截 |
| 全站真实构建 | 不通过（预期） | exit 1；han 253，en-letters 1，en-words 0，合计 254；dist_digest 46d05d28…ba34c4，1014 文件 |
| INV-01 | 通过 | 160/160（两个守卫） |
| 英文真实构建夹具 | 通过 | 10/10（english-fixture-builds-r3.json） |
| 单元测试 | 通过 | test:packs 30/30（2 跳过），test:realms 40/40 |
| C5/C6/C9 快检 | 未跑 | 超时间盒，且尚有未落地项 |

遗留命中（按文件）：ask/index.json 32，content-site 包 32，ContentLayer 包 109，search-index 74，first-visit 包 2，SpacesLayer 包 2，stories.html 2，App 包 1（英文 presentation）。
