public-people-scan（新规则，现有 dist）: han=372 en-letters=1 en-words=0 total=373 exit=1 | 真实 vite build（新规则）: exit=1, hits=373 (han 372, en-letters 1, en-words 0) | 隔离夹具真实构建 10/10 通过

# Phase 20.0 追加 · 372 处命中溯源与英文检测规则（脱敏）

本文不含私有原文、词表或人物数据。逐条原文与人物字段溯源只在仓库外私有回执 `D:/CodexSiteHandoff/website-cache/private-review/20.0/372-命中溯源.md`。

## 基线（只读，改规则前先保存）

- 候选提交 `8eff2242f159baf0808ac1c9e8dd63b4f980993d`（实现 fbf4a8f）；dist_digest `385534c2170e2a2057c0200e4e707b59a7ebd35b8bb1ed91248d8f9f8d9ddd43`，1014 个文件，与 20.0 回执一致。
- 计数单位：滑窗（6 字、至少 2 个汉字、去标点空白、NFC，每个窗口出现算 1 次，不去重）加全段 span（人物 span 全串至少 6 字，整串被包含则每文件每个 span 计 1 次）。总计复现 372。

| dist 文件 | 命中 | 滑窗 | span | 判定（A 私有派生 / B 既有公开同文 / C 通用撞词） |
|---|---|---|---|---|
| ask/index.json | 98 | 93 | 5 | B 全部；未见 A |
| assets/a34-lookup-BNLtbQLH.js | 2 | 0 | 2 | B |
| assets/content-site-kXAs93o9.js | 32 | 28 | 4 | B |
| assets/ContentLayer-CaoI8Qog.js | 109 | 105 | 4 | B |
| assets/first-visit-DUxqhvMP.js | 18 | 16 | 2 | B 17 单位；1 个 6 字窗口待核 |
| assets/SpacesLayer-xZ72Dlbt.js | 2 | 2 | 0 | B（兼有 C 特征，6 字） |
| packs/search-index.v1.json | 109 | 74 | 35 | B；35 个 span 的源链是人物 span 衍生字段，建议单独裁定 |
| stories.html | 2 | 2 | 0 | B（兼有 C 特征，6 字） |
| 合计 | 372 | 320 | 52 | B 371 窗＋52 span；待核 1；A 0；纯 C 0 |

B 的证据是同文存在于受保护公开内容（content.json、content-pieces.json、public-content.json、a31-public-ties.json）或 V15 基线提交里的同一公开文件；它说明"已有公开版本"，不等于作者授权。样例：a34-lookup、SpacesLayer、stories.html 各只有 2 个命中单位，不足 3 条，已全列；实际样例 21 条（私有回执）。未执行任何放行。

## 英文规则（只增补）

- 规则 A：同一私有字段里连续至少 12 个英文字母，按 12 字母窗口比较。规则 B：连续至少 12 个英文单词，按 12 词窗口比较。词表在构建时从同一批私有字段（intro、span、events 的 title/before/what/outcome）自动提取，只在内存。
- 口径：NFKC（全角折叠）、去零宽字符与软连字符、NFD 去组合音标、转小写、字面 `\n \r \t` 当空白、HTML 实体 nbsp/amp/quot/apos/lt/gt 还原。字母 a–z；数字、下划线、斜杠、汉字、标签都截断字母串。单词是极大字母串；相邻单词之间只允许空白与 . , ; : ! ? ' " ( ) - 及弯引号、破折号，汉字、数字、标签、其他符号、字段边界都截断。每个窗口出现计 1 次。未覆盖：用标记刻意拆开、代码里字符串拼接、NFKC 之外的字符替换。
- 原 6 字规则、纯数字与单汉字规则、所有红线不变；旧规则命中仍为 372（现有 dist 复测）。

| 项 | 结果 |
|---|---|
| 现有 dist：旧规则 / 英文 A / 英文 B / 合计 | 372 / 1 / 0 / 373，扫描器 exit 1 |
| 真实全站 `vite build`（输出到仓库外目录） | exit 1：hits=373 (han 372, en-letters 1, en-words 0)；旧规则下同样 exit 1 |
| 英文 A 唯一命中 | 在 assets/App-D7hgh8Gp.js（不属原 8 个文件）；恰为 12 字母，单一私有来源；同串在 site/src 源码里也出现 1 个文件，倾向通用词，待作者或复核者看原文后定 |
| 隔离夹具真实构建（D:/CodexSiteHandoff/website-cache/tmp/v18-20.0-en-fixture） | 10/10 通过：基线 0；植入 12 字母→1；去掉→0；植入 11 字母→0；植入 12 单词→1；去掉→0；植入 11 单词→0；旧中文 6 字→1；去掉→0；纯数字加单汉字→0。逐项见 english-fixture-builds.json |
| 单元测试（合成夹具，含大小写、全角、零宽、实体、转义、分隔符、字段不拼接） | `npm run test:packs` 27 项：25 通过 0 失败 2 跳过（含新增 3 项） |
| INV-01 | `protected-guard.mjs` 与 `v18_protected_guard.py` 均 160/160 |

## 命令

- 溯源：本机私有脚本直接读人物源与 dist（不入库）；扫描：`node site/scripts/public-people-scan.mjs site/dist`
- 夹具：`node site/scripts/public-people-english-fixture.mjs D:/CodexSiteHandoff/website-cache/tmp/v18-20.0-en-fixture 交付/V18_视觉验收/20.0/english-fixture-builds.json`
- 单元：`cd site && npm run test:packs`；全站构建：`npx vite build --outDir D:/CodexSiteHandoff/website-cache/tmp/v18-20.0-en-dist --emptyOutDir`

## 剩余阻塞

- 整站构建仍 exit 1：372 处既有命中与 1 处英文命中都等作者裁定，未加豁免、未缩小范围。
- `交付/V18_审美与决策备忘.md` 在工作区不存在，未能阅读；本任务只涉及扫描规则，未做美术。

## 末尾必填

- 提交号：见 worker_done。额度起止：不可见。实际模型：Sonnet 5.5（claude-sonnet-5-5）。
- 用时（约）：写代码约 18 分钟；整理证据约 9 分钟；返工约 5 分钟（脚本转义与 CRLF 两次）；等待 0。
