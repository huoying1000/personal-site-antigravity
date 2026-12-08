search-index span 修复后：全站扫描 旧规则 372→337，英文字母 1，英文单词 0，合计 373→338，真实构建与扫描器均 exit 1；移除 35（均为 search-index 人物 span）；夹具 10/10；INV-01 160/160

# Phase 20.0 续单 · 人物 span 修复与命中核对（脱敏版）

本文不含任何原句、人物原文或词表。带原句的清单只在本机私有目录 `D:/CodexSiteHandoff/website-cache/private-review/20.0/` 下的 `续单回执-带原句.md`，未入库。机器证据见 `followup-span-fix.json`，夹具重跑见 `english-fixture-builds-r2.json`。

| 项 | 结果 | 说明 |
|---|---|---|
| 修复 | 通过 | 检索索引生成入口 `site/scripts/pack-sync/outputs.mjs` 的人物行不再读 span（只用 label、top）；`site/public/packs/search-index.v1.json` 按同一生成规则更新，155 个人物行原先全部带 span，现 0。人物行键集合与 docs 总数 202 不变，gzip 11749→11412 字节 |
| 本机无法跑 `pack:sync` 全流程 | 如实 | 步 6 缺锁定字体源文件（环境缺 F1-400.otf），故没有整包重生成。我用同一规则只改写人物行，改前的重编码与旧文件逐字节一致、旧人物行与生成器输出逐行一致；pack-sync 夹具测试跑了真实生成器 |
| 新增回归检查 | 通过 | `public-people.test.mjs` 新增：索引文件任何 doc 不含人物 span、人物行键集合不变、生成器人物行不读 span；在旧文件上失败、新文件上通过。`pack-sync.test.mjs` 的 privacySegments 553→398（少的恰为 155 个 span 段） |
| 35 个 span 命中 | 消失 | 全站对比只有 search-index 一个文件变化（109→74），其它文件、其它派生窗口都没有增减，无新增命中 |
| 候选指纹 | 对照 | 与 V18_20.0-A 对比仅 `packs/search-index.v1.json` 变；哈希文件名全不变（含 first-visit、App）。dist_digest 30c2647b…d372bf，1014 个文件 |
| first-visit 待核窗口 | 待核 | 产物 assets/first-visit-DUxqhvMP.js（新旧同名同哈希）；源码 site/src/first-visit.js 第 22 行作者自写的作品说明（V15 基线提交 432aeeb 已有）；私有字段 events[].what，单人物；6 字短语，不在受保护公开内容里，不是通用用语。该人物事件是否即引用此作品说明未能核实，不放行 |
| App 英文命中 | C 通用 | 产物 assets/App-D7hgh8Gp.js；源码 site/src/GlobalSearch.jsx 第 122 行 `role="presentation"`（WAI-ARIA 标准属性值）；私有字段 events[].before 一处含该英文词；恰为 12 字母、单一来源、通用英文词 |
| 剩余 span 命中 17 处 | C 倾向 | ask、a34-lookup、content-site、ContentLayer、first-visit 五个文件里的单月日期串（形如 9999-99），与公开故事里的日期撞串；人物行已不带 span |
| ask/index.json 两条事件行 | 待作者裁定 | 2 段（共 51 个窗口）在受保护公开内容里找不到同文，只有 V15 旧包同文，不能证明作者原创；私有来源是人物事件 what/title。可能属 A，未执行任何处理。此前回执把它算 B，现更正为待核 |
| 全站构建 | 不通过（预期） | 旧规则 337，英文字母 1，英文单词 0，合计 338，exit 1；严格规则仍阻断 |
| 英文真实构建夹具 | 通过 | 10/10 |
| INV-01 | 通过 | 两个守卫均 160/160 |
| 单元测试 | 通过 | `npm run test:packs` 28 项：26 通过 0 失败 2 跳过 |

## 其它说明

- 搜索索引人物行仍含 `top`（取自人物私有 index 的派生字段），本轮按任务只去掉 span，未动 top。
- 本轮没有改人物源文件、作者故事或 160 份受保护文件；无豁免、不缩扫描、未推送。
