C5 PASS · C6 PASS · C9 PASS（终端输出全文见 [quick-c5-c6-c9.txt](quick-c5-c6-c9.txt)，命令：`python tools/v18_gate19_checks.py quick --receipt <含构建哈希的回执> --dist site/dist --url http://127.0.0.1:4291`）

# Phase 20.0 · 公开版过滤基础 回执

候选提交 `fbf4a8f0c3ce32f75e743887ccd4056a679c41c8`（本地分支 `claude/v18-20.0-local`，起点 afe802a）。构建 SHA-256 为 `385534c2170e2a2057c0200e4e707b59a7ebd35b8bb1ed91248d8f9f8d9ddd43`（1014 个文件，`tools/v18_gate19_checks.py` 的 dist_digest 口径）。同一提交、同一次构建、同一份 dist 得出下表。

| 项 | 结果 | 证据 |
|---|---|---|
| 公开键集合 | 通过：155 份人物与 index 的 155 行都恰为 alias、display、label、kind、themes、relation_line；themes 全为字符串数组；index 顶层只有 schema、count、people | public-people-evidence.json 的 keys；预览 `/people/人物005.json` 实取键同上 |
| 人物产物扫描零命中 | 通过：people/ 下全部产物对 150559 条自动词表 0 命中 | evidence 的 scanPeopleArtifacts |
| 反例必须失败 | 通过：给临时副本的一份人物文件植入 8 字私有片段，扫描命中 3 处并判 FAIL；植入内容与词表未写入任何回执 | evidence 的 counterExample |
| 整个 dist 零命中 | **不通过**：8 个既有公开文件命中共 372 处，见下「待裁定冲突」 | evidence 的 scanWholeDist；build.log |
| relation_line 合规 | 通过：155/155，最长 20 字，无数字，无违禁词；114 种不同写法 | evidence 的 relationLine |
| 关系线 | 通过：155 条作者连线（public_exchange）；1056 条同 label 且至少共享两个不同主题名的圈层线（circle）；29 人只连作者；外圈分布 4 组（个人/学习与协作 77、个人/日常交流 50、个人/社群交流 25、群聊/社群交流 3）；自检 0 问题。交付文件 `people/circles.json`，沿用 a31-public-ties 的 schema、nodes、edges 结构，未给人物加字段 | evidence 的 relations |
| INV-01 | 通过：`protected-guard.mjs` 与 `v18_protected_guard.py` 均 160/160 | 终端输出 |
| C5 / C6 / C9 | 全部通过（快检，4291 端口预览；4285 被他人预览占用，未动） | quick-c5-c6-c9.txt |
| 单元测试 | 通过：`npm run test:packs` 22 通过 0 失败 2 跳过（新增 6 项合成夹具测试） | 终端输出 |
| 生产构建 | **不通过（退出码 1）**：Vite 打包完成，0 错误、无 >500 kB 告警；构建钩子在扫描整个 dist 时因上述 372 处既有命中失败。失败发生在 dist 全部写出之后，所以上面的检查是对这份真实 dist 做的 | build.log |

## 待裁定冲突（未放宽检查，也未缩小范围）

整个 dist 扫描命中的 8 个文件，全部是既有公开内容：ask/index.json 98、ContentLayer 包 109、packs/search-index.v1.json 109、content-site 包 32、first-visit 包 18、a34-lookup 包 2、SpacesLayer 包 2、stories.html 2。抽样看多数是只属于 1 到 2 位人物的片段，最长连续约 31 字，是故事对事件原文的真实引用。来源是受保护的 content.json、content-pieces.json、public-content.json、a31-public-ties.json（含事件标题），以及生成的 ask/index.json 和 search-index.v1.json（含人物 span 与 top）。受保护文件不能改。

我向协调者提问后无人答复，按规则自行决定：扫描和范围保持原样，构建在这些命中被作者裁定前保持失败。需要作者二选一：(A) 确认这些既有故事引文属于已授权公开内容，再加一份由构建自动从受保护公开内容抽取的豁免集，只豁免字面重合片段，仍不放宽 6 字门槛；(B) 本阶段只对人物产物和检索索引中的人物行做零容忍。我没有擅自选 A 或 B。

## 与人物页面的兼容

人物公开文件不再含 events、intro、total、span，现有 UI（SpacesLayer 人物档案页、RelationshipMap、GlobalSearch 的事件数与时间跨度）读这些字段，当前构建下人物页会走错误回退。按任务要求没有改 UI；后续界面阶段需要按新契约读 themes、relation_line 和 circles.json。

## 现成方案检索（D-14）

搜了 2 次：未找到满足门槛的「构建时从数据自动生成词表并扫描 dist」工具。forbidden-strings（Rust）许可证与星数未确认且扫工作区文件；leakguard 是密钥规则扫描器；gitleaks 靠手写规则，不符合「词表不得手写、不落盘」。故自写，新增依赖 0，额外费用 0，无外发。

## 其他说明

- relation_line 的违禁词口径是我定的：数字、时间词（年、月份、星期等）、计数词、关系评判与隐私事实词（吵架、恋爱、喜欢、最好、电话等）、记录类词（事件、聊天、截图等）。口径没有阻塞疑问，未提问；作者想增减可改 `site/scripts/public-people/relation-line.mjs` 的 FORBIDDEN。
- themes 按字符码排序输出，避免用次数顺序泄漏主题排名。
- 扫描只统计含至少 2 个汉字的 6 字窗口，去掉标点空白后比较，并解码 \u 转义与 HTML 实体；纯英文数字片段不进词表，避免误报压缩代码。`npm run dev` 不经构建，会直接提供未过滤的 public/people，只有 build 是公开产物入口。
- 受保护源文件原位未动；过滤只作用于 dist。

## 现成脚本

- 过滤与扫描：`site/scripts/public-people/`，构建钩子在 `site/vite.config.js`（`publicPeople()`）。
- 单独扫任意目录：`node site/scripts/public-people-scan.mjs <dist>`（退出码 1 即命中，只输出计数与路径）。
- 证据：`node site/scripts/public-people-evidence.mjs <dist> <out.json>`。

## 末尾必填

- 提交号：`fbf4a8f0c3ce32f75e743887ccd4056a679c41c8`（代码）；证据提交见 worker_done 回执。候选提交已记录，待独立 Opus 复核。
- 额度起止：不可见。
- 实际模型：Sonnet 5.5（claude-sonnet-5-5）。
- 时间（系统时钟 14:30 开工，回执时只走了约 10 分钟，该时钟可能不准，仅供参考）：写代码约 8 分钟；整理证据约 3 分钟；返工约 1 分钟（正则转义与提交身份各一次）；等待约 0 分钟（提问后协调者未应答，自行裁定）。
