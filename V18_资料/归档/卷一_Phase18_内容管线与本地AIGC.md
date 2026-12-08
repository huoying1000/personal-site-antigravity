> **【已完成】** 卷一（Phase 18）已完成并过 Gate 18；本副本取自桌面 `规划书/` 子目录版（含 Gate 18 返工 R1，109,168 字节）。桌面根目录另有较早的同名版本（89,656 字节）未归档，见回执不确定事项。以下正文原样保全。

# 《立体手记》V18 规划书 · 卷一 · Phase 18 内容管线与本地 AIGC

> **上位文件**：`交付/V18_总控与双AI自动化协作总宪法_A1.md`（下称「宪法」）。本卷与宪法冲突时以宪法为准；本卷只在宪法未规定处给出数值（§0.1 第 3 级）。
> **撰写**：Claude（全卷，§6.2）｜**日期**：2026-12-06｜**代码基线**：`origin/codex/v17-immersion` `a11b026`｜**状态**：作者已批准（2026-12-06）→ Codex 原样推送到 `antigravity/redesign` 的 `交付/V18_规划书/卷一_Phase18_内容管线与本地AIGC.md`（§6.1）。
> **本卷引用条款**：§0.2、§0.3（INV-01、INV-06、INV-07、INV-08）、§1.2、§1.4、§1.8、§3.1、§3.2、§3.3、§3.4、§4.2、§4.3、§4.6、§4.7、§5.1、§5.2、§5.3、§5.4、§6.1–§6.12、S-1.1、S-1.2、S-1.3、S-1.4、S-1.6、S-1.7、U-4、U-10。
> **本卷不重述宪法数值**：凡写「按 §x.y」处，以宪法原文为准；本卷新出现的数值均为卷级规定，在首次出现处标「卷级」。

---

## 给作者的一页说明（白话版）

**卷一不盖房子，只盖工具棚和打地基。** 做完以后网站外观一点不会变，但后面九卷都靠它：

1. **安全护栏**：Codex 每次开工先把缓存、临时文件全指到 D 盘，C 盘不再被悄悄塞满；160 份受保护的故事和人物文件，每次构建都自动逐字节核对，一个字节变了就拒绝构建。
2. **自动核对员**：以后 Claude 写的规划书、Codex 交的每一段活，都由脚本先核一遍（路径对不对、数字和宪法一不一致、有没有漏填），不用花 AI 额度复核。
3. **进度看板**：仓库里多一个 `交付/V18_进度看板.md`，任何时候打开就知道做到哪、卡在哪、下一步找谁、发什么话。
4. **内容管线**：以后加一本卷册、一件展品、一张收藏画，只要把文件放进 `site/content-packs/` 对应文件夹、跑一条命令，图片自动压缩成三种尺寸、自动取主色、自动做模糊占位图、自动进站内搜索；填错了，命令会用中文告诉你错在哪一行。
5. **字体管线**：五套免费可商用字体（思源宋体、思源黑体、霞鹜文楷、EB Garamond、IBM Plex Mono）自动按全站实际用字切成小片，访客只下载用得到的字。
6. **程序化美术素材**：用代码（不是 AI 画图）生成现代主义版画配图、纸纹 / 亚麻布纹理、藏书票花框、邮戳和票根模板。同样的「种子」永远生成同样的图，来源一清二楚。

**你需要亲手做的只有四件事**：

| 什么时候 | 做什么 |
|---|---|
| 现在 | 读完本卷，回复「批准卷一」（连同修订 A1 一起） |
| 18.0 开工前检查时 | Codex 列出要删的 8.374 GB 中间文件清单，你看一眼回复「同意清理」 |
| 18.1a 开工时 | 告诉 Codex 你大概每周能开几次 Codex 会话（用来排时间表，U-10） |
| Gate 18 | 把两张样张（字体、程序化素材）转给 Antigravity 审图，看一页简报，回复「Gate 18 通过」或指出问题 |

**大约要跑**：Codex 8 段（18.0 检查 + 7 个小阶段），中间切换 2 次模型。

---

## 第 0 节 · 卷一总览

### 0.1 阶段表

按 S-1.7「单阶段新建 ≤ 8、改动 ≤ 6」把 18.1、18.2、18.3 各拆为 a / b 两段；⏸️ 判定看 b 段，模型沿用 §6.5 原行。

| 段 | 内容 | 模型 / 强度 | 完成后动作 | 返工升档 | 快照名 | 新建 / 改动 |
|---|---|---|---|---|---|---|
| 18.0 | 开工前检查（§5.2）+ 切出 `codex/v18-realms` + 推送 A1 与本卷 | `gpt-6.2-sol / medium` | 清理清单处停一次等作者「同意清理」，之后连跑 18.1a | — | `V18_18.0_preflight` | 0 / 0（只产回执） |
| 18.1a | D 盘环境脚本、`.gitattributes`、160 份 blob 基准与守卫、磁盘预算与 B0 | `gpt-6.2-sol / medium` | 连跑 | `sol / high` | `V18_18.1a_env-guard` | 7 / 3 |
| 18.1b | `v18_doc_lint.py`、`v18_gate_check.py`（骨架）、阈值表、进度看板与接力目录 | `gpt-6.2-sol / medium` | ⏸️ → `sol / high` | `sol / high` | `V18_18.1b_lint-board` | 7 / 1 |
| 18.2a | 10 份 Schema 中的前 8 份 | `gpt-6.2-sol / high` | 连跑 | `astra / high` | `V18_18.2a_schemas` | 8 / 2 |
| 18.2b | 后 2 份 Schema、`site/content-packs/` 目录、`pack:sync` 步 1–4 与退出码、测试 | `gpt-6.2-sol / high` | 连跑 | `astra / high` | `V18_18.2b_sync-validate` | 7 / 3 |
| 18.3a | `pack:sync` 步 5、7、9、10：WebP 三宽、主色、LQIP、manifest、检索索引、答案库产物、`--check` 过期检测 | `gpt-6.2-sol / high` | 连跑 | `astra / high` | `V18_18.3a_images-index` | 3 / 5 |
| 18.3b | `pack:sync` 步 6 视频与字体子集、步 8 体积（§4.7） | `gpt-6.2-sol / high` | ⏸️ → `astra / high` | `astra / high` | `V18_18.3b_fonts` | 8 / 6 |
| 18.4 | 本地程序化 AIGC：版画、纸纹 / 布纹法线、藏书票、邮戳与票根 + `seeds.json` | `gpt-6.2-astra / high` | **Gate 18 停机** | 保持 | `V18_18.4_aigc` | 8 / 2 |

「新建 / 改动」按 0.3.6 计数口径；生成物不计。

### 0.2 本卷随附的 A1 勘误（作者批准本卷即同时批准）

写卷一时逐条核对宪法，发现 A1 内部有 6 处前后不一致或缺口，已在 A1 中改正并在「修订记录」追加一行，**不涉及任何红线数值的放宽**：

| 位置 | 原文 | 改为 | 原因 |
|---|---|---|---|
| §6.5 18.2 行 | Schema 份数仍是首版旧数 | 改为与 §3.1 一致的 10 份 Schema | A1 增补了 Schema，矩阵漏改 |
| §6.5 18.3 行 | 「步骤 5–9」 | 「步骤 5–10：…、字体子集分片（§4.7）、答案库产物、`--check` 过期检测」 | A1 在步 6、7、10 新增了内容 |
| §7 U-4 行 | 「19.3 实现字体管线」 | 「18.3b 实现字体子集（`pack:sync` 步 6）；19.3 接入首屏预加载与防跳动回退」 | 与 §3.4 步 6 对齐 |
| §6.3 S-1.7 段 | 未说明生成物是否计数 | 追加：「脚本生成的产物（`site/public/packs/**`、`site/public/fonts/**`、`site/public/v18/aigc/**`、验收截图与 `metrics.json`、快照与回执）及包管理器自动改写的 `package-lock.json` 不计入文件数」 | 否则 18.3、18.4 必然超限 |
| §5.3 末尾 | 未定义单位 | 追加：「本宪法 kB = 1,000 字节、MB = 1,000,000 字节、GB = 10⁹ 字节（与 Vite 构建日志一致）；MiB 仅用于显存」 | 脚本判定需要唯一口径 |
| §3.1 生成物清单、§3.4 步 7 与步 10 | 只有 manifest 与检索索引 | 补 `site/public/packs/data/<id>.v1.json`（每个包的详情数据，图片附派生信息），步 7 生成、步 10 比对 | manifest 只有摘要，界面无法显示卷册正文、看片台作品等详情（详见 18.3a） |

### 0.3 公共约定（7 个小阶段全部适用）

#### 0.3.1 Codex 读卷方式

- 规划文档只在 `antigravity/redesign` 分支；Codex 的工作副本在 `codex/v18-realms`。读卷一律用 `git show origin/antigravity/redesign:交付/V18_规划书/卷一_Phase18_内容管线与本地AIGC.md`，读宪法同理（`交付/V18_总控与双AI自动化协作总宪法_A1.md`），不切分支。
- 每段开工按 §6.4 第 1 步：只读本段章节 + 本段「引用宪法条款」+ 本段改动文件；先输出参数摘要再动手。
- 每段开工第一步先读进度看板（§6.11）；看板与仓库不一致以仓库为准，并在接力卡中报告。

#### 0.3.2 会话开头与结尾（18.1a 起每段都做）

```powershell
Set-ExecutionPolicy -Scope Process Bypass
. D:\CodexSiteHandoff\v17-immersion\tools\v18_env.ps1          # 开头：设环境、记录 C 盘剩余
# …本段工作…
. D:\CodexSiteHandoff\v17-immersion\tools\v18_env.ps1 -End     # 结尾：打印 C 盘差值，超限即 FAIL（§5.1）
```

#### 0.3.3 单位与口径（卷级，见 0.2 第 5 行）

kB = 1,000 字节；MB = 1,000,000 字节；GB = 10⁹ 字节；时间用毫秒或秒，均取作者本机实测中位数（连跑 3 次）。

#### 0.3.4 Phase 18 的 `metrics.json`

路径 `交付/V18_视觉验收/<段号>/metrics.json`。§6.4 规定的必含字段全部写出；Phase 18 没有 3D 场景，`posterMs`、`domEntryMs`、`firstFrameMs`、`tris`、`drawCalls`、`textureMiB`、`gpuResidentMiB`、`handoffPeakMiB`、`frameWorkP95`、`ledgerAfterRelease`、`rafPer10sIdle`、`overflowX`、`minTouchPx`、`contrastMin`、`faults` 一律写 `null`（`v18_gate_check.py` 依阈值表的 `fromStage` 判为 N/A）。Phase 18 追加字段：

```json
{
  "stage": "18.3a", "commit": "abc1234", "tier": null, "viewport": null,
  "firstScreenBytes": null, "protected160": "160/160", "routes": "v17-regression-pass",
  "build": { "errors": 0, "chunkWarnings": 0, "base": "./" },
  "distLedger": { "v17": 0, "packs": 0, "fonts": 0, "v18": 0, "lightmaps": 0, "posters": 0, "magazine": 0, "total": 0 },
  "disk": { "b0Bytes": 0, "currentBytes": 0, "incrementBytes": 0, "incrementNoNodeModulesBytes": 0, "gitPackDeltaBytes": 0, "cDriveDeltaBytes": 0, "cDriveFreeDeltaBytes": 0, "cTempHitBytes": 0, "envRedirectOk": true },
  "packSync": { "exit": 0, "checkExit": 0, "checkMs": 0, "entries": 0, "packsBytes": 0, "maxImage1600Bytes": 0,
                "searchDocs": 0, "searchGzipBytes": 0, "searchTruncated": 0, "answersGzipBytes": null,
                "fontsBytes": null, "fontMaxChunkBytes": null, "fontFirstScreenBytes": null, "deterministic": true },
  "tests": { "passed": 0, "failed": 0 },
  "aigc": null,
  "cost": "¥0", "outbound": "无"
}
```

#### 0.3.5 V17 回归（每段第 ⑥ 段都跑）

Phase 18 只新增工具与静态文件，V17 站点行为必须原样。每段构建后：

```powershell
cd site; npm run build; npm run preview      # 4285 端口（§6.1）；预览占住终端，下一行在另一个终端执行
python tools/site_audit.py --url http://127.0.0.1:4285/ --out 交付/V18_视觉验收/<段号>/v17-routes --routes-only
```

（`tools/site_audit.py` 现有，复用现有 `tools/site_audit_routes.py` 的路由与回退断言。）全部通过才写 `"routes": "v17-regression-pass"`。

#### 0.3.6 文件计数口径（S-1.7，见 0.2 第 4 行）

计入：手写的脚本、Schema、配置、测试、说明文档、作者可编辑的内容包文件。不计：`pack:sync` / AIGC 脚本 / 字体管线写出的产物、`tools/v17-public-corpus.txt.gz` 这类一次性生成的只读数据、验收截图与 `metrics.json`、快照与回执、`package-lock.json`。

#### 0.3.7 退出码总约定

- `pack:sync` 严格按 §3.4（2 Schema、3 守卫、4 许可、5 管线与体积、6 引用与隐私、7 过期）；另加卷级 `1` = 用法错误或未预期异常（打印堆栈）。
- 同时出现多类错误：全部打印，退出码取**数字最小**的那一类（例：Schema 错 + 引用错 → 2）。
- 所有错误信息用中文，格式固定：`[pack:sync 步<N>] <文件相对路径>:<JSON 指针> — <一句话原因> → <怎么改>`，作者看得懂。

#### 0.3.8 依赖（卷级，全部 devDependencies，精确版本号，不用 `^`）

| 包 | 用途 | 许可 | 引入段 |
|---|---|---|---|
| `ajv`（8.x，用 `ajv/dist/2020`） | Schema 校验 | MIT | 18.2b |
| `sharp`（0.35.x，需 Node ≥ 20.9） | 图像管线 | Apache-2.0 | 18.3a |
| `subset-font`（2.x） | 字体子集（§4.7 指定） | BSD-3-Clause | 18.3b |
| `fontkit`（3.x，仅测试用） | 校验子集后字体保留了竖排等 OpenType 特性 | MIT | 18.3b |

引入时 Codex 写入当时 npm 上该大版本的最新补丁号，`npm view <包> version license` 输出贴进回执。均为构建期工具，不进入浏览器包，不需写 `third-party-notices.txt`（该文件只登记随网站分发的资源）。

Python：18.1a 在 `D:/CodexSiteHandoff/website-cache/venv-v18/` 建虚拟环境（可整目录重建，不计预算）；18.4 用到的 `Pillow`、`numpy` 版本写入 `tools/aigc/requirements.txt`（精确 `==`）。

### 0.4 节奏与时间表（U-10）

- 18.1a 开工时，Codex 在接力卡里问作者一句：「你大概每周能开几次 Codex 会话？」作者回一个数字即可。
- Codex 把它写进 `CONTINUE_HERE.json` 的 `v18.schedule.sessionsPerWeek`，并从 18.1a 起在每段回执记录「本段用了几次会话、多少分钟」。
- 18.2b 结束时 Codex 用已完成 4 段的实测平均值，按宪法 §6.5 的 40 段估算全程周数，写入进度看板「时间表」栏；之后每过一个 Gate 重算一次。只报告，不催进度；作者随时可改。

---

## 18.0 开工前检查（§5.2）

**模型**：`gpt-6.2-sol / medium`　**引用宪法条款**：§5.2、§5.4、§6.1、§6.2、INV-06
**改动文件**：无（只产回执）。产出 `交付/V18_开工前检查/preflight.md`、`交付/V18_开工前检查/cleanup_receipt.json`（生成物）。

#### ① 参数表

| 项 | 值 |
|---|---|
| 推送 A1 与本卷 | 用工作树 `git worktree add D:/CodexSiteHandoff/website-cache/wt-redesign origin/antigravity/redesign`；把作者桌面 `V18_资料` 中的 `V18_总控与双AI自动化协作总宪法_A1.md` 原样放入 `交付/`，本卷原样放入 `交付/V18_规划书/`；**首版宪法文件不动**；commit 信息 `docs(v18): constitution A1 + volume 1 (author-approved)`；推送后删除该工作树 |
| 原样核对 | 推送前后各算一次两文件 SHA-256，三者（桌面、工作树、`git show` 取回）一致才算完成 |
| V17 公网验收 | 只读检查：仓库可见性为 Public；Pages 首页返回 200；按 V17 发布清单逐文件比对散列（§5.2 第 1 条）。读取公开网址不属于外发（INV-06） |
| 清理清单 | 按《V18 前期准备 · 磁盘空间盘点与安全清理建议》第 ② 档列出每个待删项：路径、字节、SHA-256；第 ① 档、第 ③ 档不列入 |
| 实际删除 | **只在作者回复「同意清理」后执行**；删除后写回执（§5.2 第 3 条）：删除清单、清理前后 C / D 剩余字节 |
| 切分支 | `git fetch origin`；从 `origin/codex/v17-immersion` 最新提交切出 `codex/v18-realms`，`git merge-base --is-ancestor d6ac945 HEAD` 与 `a11b026` 两项都须为真（§6.1）；推送并设上游 |
| 进度起点 | 在 `CONTINUE_HERE.json` 顶层把 `phase` 改为 `V18 · 18.0`、`branch` 改为 `codex/v18-realms`、`date` 改为当天；V17 原有字段一字不动（`v18` 段在 18.1a 建立） |

#### ② 负面禁区

- 未得作者「同意清理」就删除任何文件；删除第 ① 档或第 ③ 档任何一项。
- 推送时改动 A1 或本卷的任何一个字节（含换行符、BOM）；顺手修改首版宪法。
- 在 `antigravity/redesign` 上提交除这两份文件以外的内容。
- 用 `git push --force` 改写任何分支。

#### ③ 流程状态与打断

| 状态 | 触发 | 下一步 |
|---|---|---|
| `PUSH_DOCS` | 开始 | 散列一致 → `VERIFY_V17`；不一致 → 停机报告 |
| `VERIFY_V17` | 文档已推送 | 全部通过 → `LIST_CLEANUP`；任一失败 → 停机，接力卡写「找作者：V17 公网验收未通过」 |
| `LIST_CLEANUP` | 验收通过 | 输出清单并**停机等待**；接力卡「你需要做的事：回复同意清理」 |
| `CLEANUP` | 作者回复「同意清理」 | 逐项删除并核对；任一项散列与清单不符 → 跳过该项并在回执标出 |
| `BRANCH` | 清理完成 | 切分支、推送 → 连跑 18.1a |

作者回复「先不清理」：跳过 `CLEANUP`，回执写明「清理延后」，照常进入 `BRANCH`；V18 增量预算（§5.3）照常从 18.1a 的 B0 起算，不受影响。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| 两份文档三处 SHA-256 | 完全一致 | `Get-FileHash` / `git show` |
| V17 公网文件散列 | 按 §5.2 第 1 条全部匹配 | `curl` + 发布清单 |
| 清理后实际释放 | 不少于清单合计 − 1 MB（卷级；单向判定：小文件按磁盘分配单元占位，实际释放多于清单属正常） | 清理前后剩余字节差 |
| `codex/v18-realms` 祖先检查 | `d6ac945`、`a11b026` 均为祖先 | `git merge-base --is-ancestor` |

#### ⑤ Style Frame

不适用（无画面产出）。

#### ⑥ 执行与收尾

不构建、不跑 `metrics.json`；保存快照 `python tools/version.py save V18_18.0_preflight`；在 `codex/v18-realms` 提交 `交付/V18_开工前检查/` 与 `CONTINUE_HERE.json`。

清理清单处停机时的接力卡：

```text
🔁【接力卡 · 18.0 清理确认】
- 刚完成：A1 与卷一已原样推送；V17 公网验收 <通过/未通过>；第 ② 档清理清单已列出，共 <N> 项 <GB>
- 下一步找：作者本人（确认后再回到 Codex）
- 模型与强度：不用切换
- 复制下面这段发给它：
  「同意清理」或「先不清理」
- 需要一起给它的文件：交付/V18_开工前检查/preflight.md
- 你（作者）需要做的事：打开 preflight.md 看一眼清单，回复「同意清理」或「先不清理」
```

---

## 18.1a D 盘环境、受保护文件守卫与磁盘预算

**模型**：`gpt-6.2-sol / medium`　**引用宪法条款**：§5.1、§5.3、INV-01、S-1.1、§3.1、§6.11、U-10
**改动文件**：
- `tools/v18_env.ps1`（新建）
- `tools/v18_disk_budget.py`（新建）
- `.gitattributes`（新建）
- `tools/protected-160.blobs`（新建，一次生成后只读）
- `tools/protected-160.sha256`（新建，一次生成后只读）
- `site/scripts/protected-guard.mjs`（新建）
- `tools/v18_protected_guard.py`（新建）
- `site/package.json`（现有）：加 `"guard:protected": "node scripts/protected-guard.mjs"`、`"prebuild": "node scripts/protected-guard.mjs"`（18.2b 再改为 `pack:sync -- --check`）
- `CONTINUE_HERE.json`（现有）：新建 `v18` 段
- `tools/version.py`（现有）：快照范围追加 `site/content-packs`、`site/scripts`（两目录不存在时跳过），否则以后的快照无法还原内容包与脚本

#### ① 参数表

**`tools/v18_env.ps1`**（用 `. ` 点源执行，变量留在当前会话）

| 项 | 值 |
|---|---|
| 环境变量 | `npm_config_cache=D:\CodexSiteHandoff\website-cache\npm`；`PLAYWRIGHT_BROWSERS_PATH=D:\CodexSiteHandoff\website-cache\playwright`；`TEMP` 与 `TMP=D:\CodexSiteHandoff\website-cache\tmp`；`PIP_CACHE_DIR=D:\CodexSiteHandoff\website-cache\pip`；`PYTHONPYCACHEPREFIX=D:\CodexSiteHandoff\website-cache\pycache`；`V18_BLENDER_TEMP=D:\CodexSiteHandoff\website-cache\tmp\blender`（供 `tools/blender/v18_*.py` 的 `--temp-dir` 读取）；`V18_SOURCES=D:\CodexSiteHandoff\v18-sources` |
| 虚拟环境 | 不存在则建 `D:\CodexSiteHandoff\website-cache\venv-v18`，并激活 |
| 打印 | C 盘与 D 盘剩余字节、`node -v`、`npm -v`、`python --version`、`git --version`、当前分支与 HEAD |
| 版本下限（卷级） | Node ≥ 20.19（Vite 8 与 sharp 共同下限）；不满足即退出 1 并提示作者装哪个版本 |
| 会话记录 | 开头写 `website-cache\tmp\v18_env_session.json`：`{ "startedAt", "cFreeBytes", "dFreeBytes", "cWatchBytes": { <C 盘盯防目录>: <字节> } }`（2026-12-06 勘误） |
| C 盘盯防目录（卷级） | 取**改写环境变量之前**的原值拼出：`%LOCALAPPDATA%\npm-cache`、`%APPDATA%\npm-cache`、`%LOCALAPPDATA%\ms-playwright`、`%LOCALAPPDATA%\pip\Cache`、`%LOCALAPPDATA%\node-gyp`、`%USERPROFILE%\.cache`、`%USERPROFILE%\.npm`；不存在的目录记 0。另记 `%LOCALAPPDATA%\Temp` 的路径供特征扫描（不计字节） |
| `-End` 模式 | 三项判定（2026-12-06 勘误）：① 本会话环境变量仍全部指向 D 盘，否则 FAIL；② 盯防目录合计**增长**（只算变大，变小记 0）超出 §5.1 上限 → 打印 `FAIL C 盘写入超限` 并 `exit 1`；③ 原 C 盘 Temp 下 `startedAt` 之后新建、名字匹配 `npm-*`、`pw*`、`playwright*`、`vite*`、`node-*`、`pip-*`、`sharp*`、`blender*`、`v18*` 的条目合计 > 1 MB（卷级）→ 同样 FAIL 并列出路径。整机 C 盘剩余差值只打印、写入 `disk.cDriveFreeDeltaBytes`，不参与判定（整机读数含其他应用写盘，无法归因） |
| 幂等 | 重复点源不报错、不重复建目录 |

**`.gitattributes`**：逐字按 S-1.1 的 5 行 `-text` 规则；另加 `*.blobs -text`、`*.sha256 -text` 两行。提交后先跑一次守卫：160/160 就什么都不用做；不是 160/160、且 `git ls-files --eol` 显示这些文件的工作区换行为 `w/crlf`（Windows 自动换行转换造成），才执行下面的一次性重新检出（这是从 git 原样取回文件，**本卷唯一允许触碰受保护文件的操作**，做完必须再跑守卫）：

```powershell
$p = 'site/src/content.json','site/src/content-pieces.json','site/src/public-content.json','site/src/scene/a31-public-ties.json','site/public/people'
Remove-Item -Recurse -Force $p
git checkout HEAD -- $p
git -c core.quotepath=false ls-files --eol site/public/people | Select-Object -First 3   # 应显示 attr/-text 且 w/lf
npm --prefix site run guard:protected
```

**`tools/protected-160.blobs`**

| 项 | 值 |
|---|---|
| 生成 | `git fetch origin tag v15-baseline`；`git -c core.quotepath=false ls-tree -r -z v15-baseline -- <INV-01 列出的 4 个文件> site/public/people`（人物文件名是中文，必须关掉路径转义并用 `-z` 读取） |
| 格式 | 每行 `<40 位 blob SHA-1> <路径>`，LF，按路径 UTF-8 字节序排序；首行注释 `# v15-baseline 432aeebc… generated <日期>`；共 160 行数据 |
| 自检 | 行数 ≠ 160 → 停机，写 `CONSTITUTION-CONFLICT: INV-01 <实测行数> 160` |

**`tools/protected-160.sha256`**：每行 `<sha256>  <路径>`（`sha256sum` 格式），排序同上；末行 `# total <64 位>`，total = 前面全部数据行（含换行）的 SHA-256。这个 total 就是以后 `manifest.v1.json` 的 `protectedSha`（§3.4）。

**`site/scripts/protected-guard.mjs`**

| 项 | 值 |
|---|---|
| 算法 | 对每个工作区文件读原始字节，计算 `sha1("blob " + 字节长度 + "\0" + 字节)`，与 `.blobs` 逐行比对 |
| 额外检查 | `site/public/people/` 下不得多出或缺少文件（多一个也算失败） |
| 输出 | 成功：`[protected-guard] 160/160 OK <total 前 12 位>`；失败：逐个列出路径与期望 / 实际 SHA，`exit 3`（与 §3.4 步 1 一致） |
| `--json` | 打印 `{ "protected160": "160/160", "total": "<64 位>", "mismatches": [] }` 供 `metrics.json` |
| 依赖 | 只用 Node 内置 `crypto`、`fs`（S-1.1）；不调用 git，不依赖 Python |
| 耗时（卷级） | ≤ 2 s |
| 作为模块 | 导出 `checkProtected(repoRoot) → { ok, count, total, mismatches }`，供 18.2b 的 `pack:sync` 步 1 直接调用 |

**`tools/v18_protected_guard.py`**（只作 Gate 复核，S-1.1）：独立重算三方——`git ls-tree -r v15-baseline` 实时结果、`.blobs` 文件、工作区文件——三者两两一致才退出 0；另核 `.sha256` 的 total。

**`tools/v18_disk_budget.py`**

| 子命令 | 作用 |
|---|---|
| `init` | 记录 B0：`v17-immersion/` 与 `website-archives/` 字节数、其中 `node_modules` 字节数、`git count-objects -v` 的 `size-pack` + `size`；写入 `CONTINUE_HERE.json` 的 `v18.disk`；B0 已存在则拒绝覆盖（加 `--force` 也只允许在 18.1a 当段内覆盖） |
| `report` | 打印并以 `--json` 输出 0.3.4 中的 `disk` 与 `distLedger` 两个对象；逐项对照 §5.3 两张表 |
| `ledger` | 只统计 `site/dist` 分账（见下） |

`site/dist` 分账规则（卷级，按路径前缀首个命中归类，每个文件只归一类）：

| 分账 | 路径规则（相对 `site/dist/`） |
|---|---|
| packs | `packs/**` |
| fonts | `fonts/**` |
| lightmaps | `v18/*/lightmap_*` |
| posters | `v18/*/poster_*`（卷二 19.3 须按此命名） |
| magazine | `v18/magazine/**` |
| v18 | `v18/**` 其余（含 `v18/aigc/**`） |
| v17 | 其余全部（V17 原有资源 + 全站 JS / CSS chunk + `share/` 等） |

`v17` 这一栏同时装着 V18 新写的 JS / CSS；报告里另列 `jsCssBytes` 供参考，判定仍按 §5.3 分账上限。

**`CONTINUE_HERE.json` 的 `v18` 段**（18.1a 建立，此后每段第 ⑥ 段更新；顶层只改 `phase`、`date`、`branch`）。下面是顶层键 `"v18"` 的值：

```json
{
  "schemaVersion": 1,
  "constitution": "交付/V18_总控与双AI自动化协作总宪法_A1.md",
  "constitutionBlob": "<git blob SHA，来自 antigravity/redesign>",
  "branch": "codex/v18-realms",
  "volume": "卷一", "stage": "18.1a",
  "stageStatus": "in_progress",
  "lastCommit": null, "lastSnapshot": null,
  "codexModel": "gpt-6.2-sol", "codexEffort": "medium",
  "gates": { "passed": [], "pending": [] },
  "redlines": { "INV-01": null, "INV-08": null, "G1": null, "G2": null, "G3": null, "G4": null, "G5": null,
                "distMB": null, "v18IncrementGB": null, "cDriveDeltaMB": null },
  "disk": { "b0Bytes": null, "b0NodeModulesBytes": null, "b0GitPackBytes": null, "b0At": null },
  "blockers": [],
  "materials": { "lighttable": "未开始", "artifacts": "未开始", "ephemera": "未开始", "now": "未开始",
                 "contentMap": "未开始", "faq50": "未开始", "textures": "未开始", "hdri": "未开始", "audio": "未开始" },
  "schedule": { "sessionsPerWeek": null, "sessionsUsed": 0, "minutesUsed": 0, "estimateWeeks": null },
  "relayCard": null
}
```

`stageStatus` 取值：`in_progress`、`done`、`paused_model_switch`、`waiting_author`、`gate_stop`、`rework`。`materials` 各栏取值：`未开始`、`候选已出`、`作者已勾选`、`已入库`（§6.12 九个栏目）。

#### ② 负面禁区

- 在仓库内写入任何缓存或临时目录；`v18_env.ps1` 写死作者用户名或 C 盘路径。
- 守卫用文本模式读文件、或做换行符归一化后再算哈希（必须是原始字节）。
- 守卫失败时自动「修复」受保护文件；任何脚本对 160 份文件有写操作（唯一例外：上面的一次性重新检出，由 Codex 手动执行并记入回执）。
- 用当前工作区文件反推生成 `.blobs`（必须取自 `v15-baseline`）。
- B0 在 18.1a 之后被覆盖。
- 改动 `CONTINUE_HERE.json` 的 V17 原有字段。

#### ③ 流程状态与打断

| 情况 | 落点 |
|---|---|
| 守卫失败（任何时候） | 退出 3，构建中止；Codex 不得继续本段，用 `git diff --stat` 与 `git show v15-baseline:<路径>` 定位原因后停机报告（INV-01 违反 = 直接 FAIL，§0.3） |
| `.blobs` 行数不是 160 | `CONSTITUTION-CONFLICT` 停机（§0.2） |
| `v18_env.ps1 -End` 报 C 盘超限（判定口径见 ① 表 `-End` 行） | 本段判 FAIL；Codex 用 `Get-ChildItem $env:LOCALAPPDATA,$env:APPDATA -Recurse` 按修改时间找出新写入的大目录，修正环境变量后重跑本段（§6.4 第 5 步，最多 2 轮） |
| Ctrl+C 中断 `disk_budget init` | 未写完不落盘（先写临时文件再改名）；重跑即可 |

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| 守卫结果 | 160/160 | `npm run guard:protected -- --json` |
| 改坏 1 字节的反例 | 退出 3，且准确报出该路径 | 临时复制工作区到 `website-cache/tmp/guard-test/` 后改一个字节（不得改真文件） |
| 多放 1 个 `people/人物999.json` 的反例 | 退出 3 | 同上 |
| CRLF 反例 | 把一份受保护文件转成 CRLF → 退出 3 | 同上 |
| Gate 复核脚本 | 退出 0 | `python tools/v18_protected_guard.py` |
| 守卫耗时 | ≤ 2 s（卷级） | `Measure-Command` 3 次取中位 |
| `npm run build` | 0 错误、0 条 `>500 kB` 告警、`base: './'`（INV-08） | 构建日志 |
| C 盘写入（盯防目录增长 + Temp 特征扫描 + 环境变量仍指 D 盘） | 按 §5.1 | `v18_env.ps1 -End` |
| B0 已记录 | `v18.disk.b0Bytes` 非空 | `v18_disk_budget.py report --json` |
| 快照可还原 `site/scripts/` | `version.py verify V18_18.1a_env-guard` 通过，ZIP 内含 `site/scripts/protected-guard.mjs` | `tools/version.py` |
| V17 回归 | 通过 | 0.3.5 |

#### ⑤ Style Frame

不适用。

#### ⑥ 执行与收尾

构建 → 机测 → `交付/V18_视觉验收/18.1a/metrics.json` → `python tools/version.py save V18_18.1a_env-guard` → commit `feat(v18): 18.1a env, protected guard, disk budget` → 推送 `codex/v18-realms` → 同档，连跑 18.1b（§6.5）。本段接力卡问作者每周会话数（0.4），但**不停机**：作者没回复时照常连跑，`sessionsPerWeek` 留空。

---

## 18.1b 核对脚本、阈值表与进度看板

**模型**：`gpt-6.2-sol / medium`　**引用宪法条款**：§0.2、§6.2、§6.4、§6.6、§6.7、§6.9、§6.10、§6.11
**改动文件**：
- `tools/v18_doc_lint.py`（新建）
- `tools/v18_gate_check.py`（新建，骨架）
- `tools/v18_thresholds.json`（新建）
- `tools/v18_board.py`（新建）
- `tools/tests/test_v18_tools.py`（新建）
- `交付/V18_进度看板.md`（新建，由 `v18_board.py` 生成后提交）
- `交付/V18_接力/README.md`（新建）
- `CONTINUE_HERE.json`（现有）

#### ① 参数表

**`tools/v18_doc_lint.py`**（§6.9 表格是上位规定，本卷补实现细节）

| 项 | 值 |
|---|---|
| 用法 | `python tools/v18_doc_lint.py <文档…> [--constitution-ref origin/antigravity/redesign:交付/V18_总控与双AI自动化协作总宪法_A1.md] [--code-ref origin/codex/v18-realms] [--thresholds tools/v18_thresholds.json] [--json]` |
| 读取方式 | 宪法与「现有」路径都用 `git show` / `git cat-file -e <ref>:<路径>` 读，不需要检出 |
| 退出码 1 · 路径 | 抓取「反引号路径 + 紧随的（现有）」；括号内自带反引号路径时（如「（现有 `site/public/stories.html`）」）以括号内路径为准：`<ref>:<路径>` 不存在 → 失败。「新建」路径若已存在于 `--code-ref` 只打印提醒，不失败 |
| 退出码 2 · 条款号 | 抓取 `§\d+(\.\d+)?`、`INV-0[1-8]`、`S-1\.[1-7]`、`U-\d+`、`G[1-5]`：须在宪法中出现为标题或表格首列 |
| 退出码 3 · 数值 | 同一行里既有条款号、又有「数字 + 单位」（条款号本身、「第 N 条 / 步 / 段 / 档」这类序号不算数值；同一行标有「卷级」的不检查）（单位集合：`kB MB GB MiB ms s px fps % 字 条 件 词 张 份`）时，该「数字 + 单位」须原样出现在被引条款的正文中（取该条款标题到下一个同级标题之间的文字）；同一行引多个条款时，任一条款含有即可。不带条款号的行视为卷级规定，不检查 |
| 检宪法本身 | 宪法是数值的源头，检宪法时只做路径、条款号、占位三类，不做数值类 |
| 退出码 4 · 占位 | 反引号行内代码以外出现 `【待美术】` 即失败（反引号内是在引用这条规则，不算；宪法 §6.2、§6.9 即如此） |
| 阈值表核对 | 带 `--thresholds` 时，阈值表每一项的 `value`+单位 须出现在其 `clause` 的正文中（卷级阈值 `clause` 写 `卷一` 等，跳过） |
| 输出 | 每个问题一行：`<文件>:<行号> [类别] <内容> — <原因>`；`--json` 输出同内容 |
| 多类错误 | 全部打印，退出码取最小（同 0.3.7） |
| 引导 | 本卷与 A1 是 doc-lint 诞生前写的；18.1b 验收时必须用它跑一遍 A1 与本卷，退出 0；不为 0 时，Codex 只报告问题清单，不改文档，接力卡写「找 Claude」（§6.9 3b） |

**`tools/v18_thresholds.json`**（机器判定的唯一阈值来源，以后每卷只追加）

```json
{
  "schema": "v18/thresholds@1",
  "items": [
    { "key": "protected160", "op": "eq", "value": "160/160", "clause": "INV-01", "fromStage": "18.1a" },
    { "key": "build.errors", "op": "eq", "value": 0, "clause": "INV-08", "fromStage": "18.1a" },
    { "key": "build.chunkWarnings", "op": "eq", "value": 0, "clause": "INV-08", "fromStage": "18.1a" },
    { "key": "build.base", "op": "eq", "value": "./", "clause": "INV-08", "fromStage": "18.1a" },
    { "key": "disk.cDriveDeltaBytes", "op": "le", "value": 50, "unit": "MB", "clause": "§5.1", "fromStage": "18.1a" },
    { "key": "disk.cTempHitBytes", "op": "le", "value": 1, "unit": "MB", "clause": "卷一", "fromStage": "18.1a" },
    { "key": "disk.envRedirectOk", "op": "eq", "value": true, "clause": "§5.1", "fromStage": "18.1a" },
    { "key": "distLedger.total", "op": "le", "value": 60, "unit": "MB", "clause": "§5.3", "fromStage": "18.1a" },
    { "key": "routes", "op": "eq", "value": "v17-regression-pass", "clause": "卷一", "fromStage": "18.1a" },
    { "key": "cost", "op": "eq", "value": "¥0", "clause": "INV-06", "fromStage": "18.1a" },
    { "key": "outbound", "op": "eq", "value": "无", "clause": "INV-06", "fromStage": "18.1a" }
  ]
}
```

Codex 在 18.1b 把 §5.3 分账表 7 行逐项、§5.3 两条增量上限、`.git` 增量上限全部补成条目；其中两条增量上限只在 `--gate` 模式判定，口径为「按 §5.4 清理后的预计增量」＝当前增量 − 本卷待清理的各段 ZIP 与 `回退预览/<段号>/` 字节；单段（`--stage`）只报告实时增量，另设卷级安全线：实时增量（不含 `node_modules`）超过 1.2 GB 即停机报告（2026-12-06 勘误）。`disk.cDriveDeltaBytes` 自 2026-12-06 第二次勘误起改记「C 盘盯防目录合计增长」（单向，不取绝对值）；整机剩余差值另记 `disk.cDriveFreeDeltaBytes`，只报告、不进阈值表。18.2b–18.4 各段再追加本段 ④ 表中带条款号的阈值。`op` 取 `eq / le / ge / lt / gt`；带 `unit` 的值在比较前按 0.3.3 换算成字节或毫秒。

**`tools/v18_gate_check.py`**（骨架）

| 项 | 值 |
|---|---|
| 用法 | `python tools/v18_gate_check.py --stage 18.1b`（单段）或 `--gate 18`（汇总本卷全部段的 `metrics.json`） |
| 判定 | 逐条读阈值表：`fromStage` 晚于当前段 → `N/A`；字段缺失或为 `null` 而该条已生效 → `FAIL（未测）`；否则按 `op` 比较 |
| 输出 | Markdown 清单：`| 条款 | 指标 | 阈值 | 实测 | 结果 |`，写到 stdout；`--gate` 时同时写 `交付/V18_视觉验收/Gate18/Gate18_machine.md` |
| 退出码 | 0 全 PASS（含 N/A）；1 有 FAIL（§6.9） |
| 19.4 补齐 | G1–G5 的阈值条目与多视口汇总逻辑留给卷二，本段只保证框架可扩展：新增条目不改代码 |

**`tools/v18_board.py`**

| 项 | 值 |
|---|---|
| 作用 | 读 `CONTINUE_HERE.json` 的 `v18` 段，生成 `交付/V18_进度看板.md` |
| 看板版式 | 依次为：①「一句话现状」（例：卷一 18.2a 进行中，Codex = sol / high）②「下一步」（最新接力卡全文，代码块原样）③ Gate 表（已过 / 待审）④ 红线现状表 ⑤ 卡点 ⑥ 素材清单 9 栏状态 ⑦ 时间表 ⑧ 最近 10 次提交（SHA、段号、一句话）。全部中文，作者打开就能看懂（§6.11） |
| `--check` | 重新渲染并与磁盘上的看板逐字节比较，不一致退出 1（防止忘了更新看板） |
| 确定性 | 不写生成时间；同一份 JSON 渲染结果逐字节一致 |

**`交付/V18_接力/README.md`**：说明文件命名 `<段号>_<两位序号>.md`（例 `18.2b_01.md`）、谁写、何时用（接力卡提示词超过 200 字时，§6.10）。

**`tools/tests/test_v18_tools.py`**（`python -m unittest`，全部在临时目录里造样例，不碰真实文档）：doc-lint 四类各 1 个正例 1 个反例；阈值表 5 种 `op` 与 `N/A`、未测 FAIL；看板确定性与 `--check`。

#### ② 负面禁区

- doc-lint 自动改写被检文档；对 `【待美术】` 只警告不失败。
- 阈值写死在 `v18_gate_check.py` 代码里（必须只来自阈值表）。
- 未测指标被当成 PASS。
- 看板里出现英文状态码而无中文说明；看板写入生成时间导致每次都有差异。

#### ③ 流程状态与打断

| 情况 | 落点 |
|---|---|
| doc-lint 跑 A1 或本卷不为 0 | 不改文档；把问题清单写进 `交付/V18_接力/18.1b_01.md`，接力卡「下一步找 Claude」；本段其余验收照常完成，⏸️ 停顿点照常输出 |
| 看板 `--check` 失败 | 重跑 `v18_board.py` 生成后再提交；提交前钩子不用（不装 git hook，避免作者本机行为变化） |

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| 单元测试 | 全部通过 | `python -m unittest tools/tests/test_v18_tools.py` |
| doc-lint 跑 A1 + 本卷 | 退出 0（见 ③） | `v18_doc_lint.py` |
| doc-lint 跑阈值表 | 退出 0 | `--thresholds` |
| gate-check 跑 18.1a 与 18.1b 的 `metrics.json` | 退出 0 | `v18_gate_check.py --stage` |
| 看板 | `--check` 退出 0 | `v18_board.py --check` |
| 构建、守卫、C 盘、V17 回归 | 同 18.1a | 同 18.1a |

#### ⑤ Style Frame

不适用。

#### ⑥ 执行与收尾

构建 → 机测 → `metrics.json` → `python tools/version.py save V18_18.1b_lint-board` → commit `feat(v18): 18.1b doc-lint, gate-check skeleton, progress board` → 推送 → **跨档 ⏸️**（`sol / medium` → `sol / high`），输出 §6.6 停顿模板，再接：

```text
🔁【接力卡 · 18.1b → 18.2a】
- 刚完成：18.1 环境、守卫、核对脚本与进度看板全部就位（提交 <SHA>）
- 下一步找：Codex
- 模型与强度：gpt-6.2-sol / high
- 复制下面这段发给它：
  「继续卷一。先读 交付/V18_进度看板.md，再按卷一 18.2a 执行（git show origin/antigravity/redesign:交付/V18_规划书/卷一_Phase18_内容管线与本地AIGC.md）。18.2a 到 18.3b 同档连跑，到 18.3b 结束的 ⏸️ 停下。」
- 需要一起给它的文件：无
- 你（作者）需要做的事：把 Codex 切到 gpt-6.2-sol / high，然后发上面这段
```

---

## 18.2a 10 份 Schema 中的前 8 份

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§3.1、§3.2、§3.3、S-1.3
**改动文件**：
- `tools/pack-schemas/common.schema.json`（新建）
- `tools/pack-schemas/volume.schema.json`（新建）
- `tools/pack-schemas/artifact.schema.json`（新建）
- `tools/pack-schemas/lighttable.schema.json`（新建）
- `tools/pack-schemas/ephemera.schema.json`（新建）
- `tools/pack-schemas/postcards.schema.json`（新建）
- `tools/pack-schemas/now.schema.json`（新建）
- `tools/pack-schemas/answers.schema.json`（新建）
- `tools/tests/test_v18_tools.py`（18.1b 新建，本段追加「Schema 与宪法逐字一致」测试）
- `CONTINUE_HERE.json`（现有）

#### ① 参数表

| 项 | 值 |
|---|---|
| 来源 | 宪法 §3.2、§3.3 中 `$id` 为 `urn:liti-shouji:v18:<名>` 的 JSON 代码块，**原文照搬**（§3.1「Schema 原文」） |
| 文件名 | `<名>.schema.json`，`<名>` 取 `$id` 最后一段（`postbox-config`、`pack-manifest` 在 18.2b） |
| 格式 | UTF-8 无 BOM、LF、2 空格缩进、键顺序与宪法相同、文件末尾一个换行 |
| 一致性判定 | 解析后与宪法代码块解析结果深度相等（不比较空白） |
| 测试 | `test_v18_tools.py` 新增：从 `git show <宪法 ref>` 抽出全部带 `$id` 的代码块，与 `tools/pack-schemas/` 中同名文件逐个深度比较；宪法里有而目录里没有的，在 18.2a 只允许是 `postbox-config`、`pack-manifest` 两份 |

#### ② 负面禁区

- 「顺手改进」Schema：加字段、放宽 `maxLength`、改 `pattern`、删 `additionalProperties`。Schema 与宪法不一致 = 修宪，必须走 §0.2。
- 发现宪法 Schema 本身有错：不改文件，写 `CONSTITUTION-CONFLICT: §3.3 <问题> <建议>` 并停机。

#### ③ 流程状态与打断

无运行时状态。测试失败 → 原地修正（§6.4 第 5 步）。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| 8 份文件与宪法深度相等 | 8/8 | `python -m unittest tools/tests/test_v18_tools.py` |
| 每份都是合法 JSON、`$schema` 为 2020-12 | 8/8 | 同上 |
| 构建、守卫、C 盘、V17 回归 | 同 18.1a | 同 18.1a |

#### ⑤ Style Frame

不适用。

#### ⑥ 执行与收尾

构建 → 机测 → `metrics.json` → `python tools/version.py save V18_18.2a_schemas` → commit `feat(v18): 18.2a pack schemas (8 of 10, verbatim from constitution)` → 推送 → 同档连跑 18.2b。

---

## 18.2b `site/content-packs/` 与 `pack:sync` 步 1–4

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§3.1、§3.2、§3.3、§3.4、§4.6、§1.8、§6.12、INV-01、INV-07、S-1.1、S-1.2、S-1.3
**改动文件**：
- `tools/pack-schemas/postbox-config.schema.json`（新建）
- `tools/pack-schemas/pack-manifest.schema.json`（新建）
- `site/scripts/pack-sync.mjs`（新建）
- `site/scripts/pack-sync.test.mjs`（新建）
- `site/content-packs/postbox.config.json`（新建，内容逐字取 §3.3 默认值）
- `site/content-packs/README.md`（新建，给作者看的白话说明）
- `site/content-packs/_drafts/.gitkeep`（新建）
- `site/package.json`（现有）：加 `ajv` 依赖；`"pack:sync": "node scripts/pack-sync.mjs"`；`"prebuild"` 改为 `npm run pack:sync -- --check`；`"test:packs": "node --test scripts/"`
- `tools/v18_thresholds.json`（18.1b 新建）：追加本段阈值
- `CONTINUE_HERE.json`（现有）

#### ① 参数表

**命令行**

| 用法 | 作用 |
|---|---|
| `npm run pack:sync` | 写入模式：执行 §3.4 全部已实现步骤，写产物 |
| `npm run pack:sync -- --check` | 只校验不写（`prebuild` 自动执行） |
| `--receipt <路径>` | 把步 9 回执写成 JSON（Codex 用来填 `metrics.json`） |
| `--repo-root <目录>`、`--packs-dir <目录>`、`--out-dir <目录>`、`--notices <文件>` | 仅测试用：把输入输出指到临时目录。默认分别为仓库根、`site/content-packs`、`site/public/packs`、`site/public/third-party-notices.txt` |

**文件与 Schema 对应（步 2）**

| 内容包文件 | Schema | 额外规则（卷级，失败均退出 2） |
|---|---|---|
| `volumes/<vol-id>/volume.json` | `volume` | 目录名 = `id` |
| `artifacts/<art-id>/artifact.json` | `artifact` | 目录名 = `id` |
| `lighttable/<lt-id>/set.json` | `lighttable` | 目录名 = `id` |
| `ephemera/<eph-id>.json` | `ephemera` | 文件名（去扩展名）= `id` |
| `postcards/approved.json` | `postcards` | — |
| `now.json` | `now` | — |
| `answers.json` | `answers` | — |
| `postbox.config.json` | `postbox-config` | 回执打印 `mode` 与 `authorizedOn`（§3.3） |
| `captions.en.json` | 无 Schema 文件 | 「字符串 → 字符串」；每条按 §4.6 的词数上限；只允许 `titleEn` 同一字符集（§3.2） |
| `empty-states.json` | 无 Schema 文件 | 「字符串 → 字符串」（§1.8）；值不得为「暂无数据」「无数据」「No data」 |

**步 2 的卷级通用规则**（全部退出 2）

- Ajv 选项：`new Ajv2020({ allErrors: true, strict: false, strictSchema: true })`，10 份 Schema 先全部 `addSchema` 再编译（`$ref` 走 `urn:`）。说明：宪法 Schema 用了 `allOf` + 外层 `required`，`strictTypes` 会误报，故只开 `strictSchema`（拼错关键字仍会报错）。
- 文件读取：允许并去掉 UTF-8 BOM（Windows 记事本会加）；非 UTF-8 → 失败。JSON 语法错误要报出行号列号。
- 全部包 `id` 不得重复；`image.file`、`video.file`、`video.captions`、`video.poster.file` 指向的文件必须在同一目录存在，文件名大小写必须完全一致（Windows 不区分大小写，GitHub Pages 区分）。
- 内容包根目录只认上表中的文件与目录、`README.md`、`_drafts/`；其余任何文件 → 失败并提示「不认识的文件，是不是拼错了名字？」。
- 符号链接、Windows 快捷方式（`.lnk`）→ 失败。
- `_drafts/` 下一律跳过，不校验、不输出（§3.4 步 2）。

**步 1**：直接调用 18.1a 导出的 `checkProtected()`；失败退出 3。

**步 3 许可**（退出 4）

- §3.4 步 3 原规则全部执行；另加卷级规则：`lighttable/` 下的图片 `license.kind` 只能是 `CC0-1.0` 或 `CC-BY-4.0`（§6.12「收藏的画」不得标成作者原创）；`procedural-original` 的 `source` 必须等于 `tools/aigc/seeds.json` 中某条目的 `id`（seeds.json 不存在时，任何 `procedural-original` 都失败）。
- `third-party-notices.txt` 的 V18 段格式（幂等重写，段外内容一字不动）：

```text
================

<<< V18 BEGIN · 由 npm run pack:sync 自动生成，请勿手改 >>>
[CC-BY-4.0] <包 id>/<文件名> — <attribution> — <url>
[CC0-1.0]   <包 id>/<文件名> — <source>
[OFL-1.1]   <字族名> — <版权行>（许可全文附后，18.3b 起）
<<< V18 END >>>
```

按「许可类别 → 包 id → 文件名」排序；段不存在则追加到文件末尾；重复运行文件字节不变。

**步 4 引用**（退出 6）：按 §3.4 步 4；`answers.json` 的 `cites` 同样走本步（§3.4 步 7）。故事 ID 取 `content.json` 的 `stories[].id`，人物别名取 `people/index.json` 的 `people[].alias`。

**写入方式（卷级）**：所有产物先写同目录临时文件再改名；中途失败时已存在的旧产物保持原样，不留半截文件。

**`site/content-packs/README.md`**（白话，≤ 1 屏半）：每种内容放哪个文件夹、最小示例各一个、怎么跑命令、报错长什么样、`_drafts/` 是什么、「`site/public/packs/` 是机器生成的，别手改」、`approved: true` 的意义（不写就不会上线）。

#### ② 负面禁区

- 校验失败时「尽量继续生成」：步 1–4 任一失败，后续步骤一律不执行、不写任何产物。
- 报错信息只给 Ajv 原文（作者看不懂）；必须按 0.3.7 的中文格式转写，原文附在 `--verbose` 里。
- 读取或输出 `_drafts/` 下任何内容。
- `pack:sync` 写入 §3.1 允许范围以外的任何路径。
- 为通过测试而在 `postbox.config.json` 里写入真实邮箱或网址（默认值逐字照 §3.3）。

#### ③ 流程状态与打断

| 情况 | 落点 |
|---|---|
| 作者改错一个 JSON 后跑 `npm run build` | `prebuild` 的 `--check` 失败，构建停止，终端显示中文错误与修改建议；作者改好重跑即可 |
| 步 1 失败 | 退出 3，后续步骤不执行（INV-01 优先于一切） |
| Ctrl+C | 临时文件在下次运行开头清理；旧产物不受影响 |

#### ④ 机测指标

`site/scripts/pack-sync.test.mjs`（`node --test`，每个用例在系统临时目录造样例，不碰真实内容包）：

| 用例 | 期望退出码 |
|---|---|
| 只有默认 `postbox.config.json` | 0 |
| 8 类内容各一个最小合法样例 | 0 |
| `volume.json` 缺 `spine` | 2，且报出文件路径与 `/spine` |
| 根目录多一个 `now.josn` | 2 |
| 目录名与 `id` 不一致；两个包 `id` 重复；图片文件名大小写不符 | 各 2 |
| 带 BOM 的合法文件 | 0 |
| `captions.en.json` 一条超过 §4.6 词数上限 | 2 |
| `answers.json` 中一条 `approved: false` | 2 |
| `_drafts/` 里放一个坏 JSON | 0 |
| 受保护文件改 1 字节（临时副本） | 3 |
| 看片台图片标 `author-original` | 4 |
| 一个 `CC-BY-4.0` 条目 → 生成 V18 段；连跑两次文件字节相同 | 0 |
| `refs.stories` 含 `P999`；`refs.people` 含 `人物999`；`refs.packs` 指向不存在的包；`answers.cites` 含 `P999` | 各 6 |
| 同时有 Schema 错与引用错 | 2（0.3.7） |

| 指标 | 阈值 | 工具 |
|---|---|---|
| 上表用例 | 全部通过 | `npm run test:packs` |
| 10 份 Schema 全部编译 | 10/10 | 同上（单独用例） |
| 真实内容包 `--check` | 退出 0 | `npm run pack:sync -- --check` |
| `--check` 耗时 | ≤ 3 s（卷级） | 3 次取中位 |
| 构建、守卫、C 盘、V17 回归 | 同 18.1a | 同 18.1a |

#### ⑤ Style Frame

不适用。

#### ⑥ 执行与收尾

构建 → 机测 → `metrics.json` → `python tools/version.py save V18_18.2b_sync-validate` → commit `feat(v18): 18.2b content-packs + pack:sync steps 1-4` → 推送 → 按 0.4 写入时间表估算 → 同档连跑 18.3a。

---

## 18.3a `pack:sync` 步 5、7、9、10：图像、manifest、检索索引、过期检测

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§3.1、§3.4、§4.3、§1.2、§1.4、§1.8、S-1.2、S-1.3、S-1.4
**改动文件**：
- `site/scripts/pack-sync/images.mjs`（新建）
- `site/scripts/pack-sync/outputs.mjs`（新建：manifest、详情数据、检索索引、答案库产物、`--check` 比对）
- `tools/v18_build_public_corpus.py`（新建）
- `site/scripts/pack-sync.mjs`（18.2b 新建，本段接入步 5、7、9、10）
- `site/scripts/pack-sync.test.mjs`（同上，追加用例）
- `site/package.json`（现有）：加 `sharp`
- `tools/v18_thresholds.json`（18.1b 新建）
- `CONTINUE_HERE.json`（现有）

生成物（不计数）：`tools/v17-public-corpus.txt.gz`、`site/public/packs/**`。

#### ① 参数表

**统一的确定性 JSON（卷级，本段所有 JSON 产物通用）**：键按 JavaScript 默认字符串排序递归排列；紧凑格式（无多余空格）；UTF-8；末尾一个 `\n`；不含时间戳、绝对路径、机器名。

**步 5 图像（`images.mjs`）**——宪法 §3.4 步 5 的宽度、质量、体积、主色、LQIP 规则原样执行，本卷补：

| 项 | 值 |
|---|---|
| 读入 | `sharp(file, { limitInputPixels: 50_000_000 })`（卷级上限 50 MP）；单个源文件 ≤ 40 MB（卷级）；超出 → 退出 5 |
| 方向与色彩 | 先 `.rotate()` 按 EXIF 摆正，再 `.toColorspace('srgb')`；不调用 `withMetadata` / `keepExif`，输出不含 EXIF、GPS、XMP |
| 最小尺寸 | 源图宽 < 960 px → 退出 5「图片太小」（卷级）；960 ≤ 宽 < 1600 时，`-1600.webp` 按原宽输出，不放大，manifest 的 `w / h` 记录实际像素 |
| 文件名 | `img/<包 id>/<源文件名去扩展名>-<480|960|1600>.webp`；manifest 中 `src` 不带宽度后缀（与 §3.4 示例一致） |
| 主色 | 先缩到 64×64（`fit: inside`，`kernel: 'nearest'`）再做 5 簇 k-means：初值用固定种子 18 的 k-means++，最多 20 轮，取面积最大簇的均值；保证同一张图永远得到同一个色值 |
| 派生缓存 | `site/public/packs/derive.v1.json`：键为源文件 SHA-256，值 `{ w, h, dominant, lqip, q, out: { "480": <sha256>, "960": <sha256>, "1600": <sha256> } }`；写入模式下源文件 SHA 已在缓存中且三张输出存在且散列一致 → 跳过重新编码 |
| 孤儿清理 | 源图删除后，对应 `img/<包 id>/` 下的旧 WebP 与缓存条目在写入模式下一并删除 |

**步 7 产物（`outputs.mjs`）**

| 产物 | 内容 |
|---|---|
| `manifest.v1.json` | §3.4 结构，须通过 `pack-manifest.schema.json`；`protectedSha` = `tools/protected-160.sha256` 的 total；`floors` 段按 §1.8 下限表逐界面计算布尔值（键：`I-03`、`I-07`、`I-08`、`I-09a`、`I-09b`、`I-10`、`I-01-now`） |
| `data/<包 id>.v1.json`（**A1 勘误第 6 条，见 0.2 补记**） | 该包源 JSON 的全部字段，每个 `image` 对象追加 `derived: { src, w, h, dominant, lqip }`；界面打开某个包的详情时才加载。另输出 `data/now.v1.json`（`now.json` 存在时）与 `data/postcards.v1.json`（`postcards/approved.json` 存在时），供活字日历与留笺箱读取 |
| 「过期」的口径（卷级） | 产物必须与日期无关，否则过几天 `--check` 就会无故失败。因此 manifest 的 `now.stale` 与 `floors["I-01-now"]` 只表示「`now.json` 缺失或 `items` 为空」；「超过 `staleAfterDays` 显示上次更新」（§3.3）由前端运行时用 `data/now.v1.json` 的 `updated` 现算。`now.json` 缺失时 manifest 写 `"now": { "updated": "", "stale": true }` |
| `search-index.v1.json` | 见下表 |
| `answers.v1.json` | `answers.json` 存在时输出（内容不变，只做确定性序列化）；不存在则不输出。gzip 后体积按 §4.3 判定，超出 → 退出 5 |

> **0.2 补记 · A1 勘误第 6 条**：§3.3 规定「界面只读 manifest」，但 manifest 只存摘要（看片台只有 `count`，卷册没有正文），界面无法显示详情。故在 §3.1 生成物清单中补 `site/public/packs/data/<id>.v1.json`，由步 7 生成、步 10 比对。此条已一并写入 A1。

**检索索引文档来源（§4.3、S-1.4；卷级映射）**

| `kind` | 来源 | `id` | `title` | `text` 的组成段 | `route` | `focusKey` |
|---|---|---|---|---|---|---|
| `story` | `content.json` `stories[]`，只收 `id` 出现在 `public-content.json` `cards[].id` 中的 | `story:<Pnnn>` | `title` | `body`；`label` | `#story=<Pnnn>` | `reader-article` |
| `piece` | `content-pieces.json` | `piece:<piece_id>` | `title` | `one_line`；`body` | `#/content/<piece_id>` | `magazine-index` |
| `public` | `public-content.json` 的 `intro` 与 `cards[]` 中 `id` 不是故事的条目（现为 P001–P004） | `public:intro`、`public:<id>` | `display_name` / `title` | `intro` / `body` | 卡片：`#story=<contextMap 中第一个引用它的故事 ID，按 ID 升序>`；无引用或 `intro`：`#cover` | `reader-article` / `study-objects` |
| `person` | `people/index.json`，只取 `alias / label / top / span`（§4.3） | `person:<alias>` | `alias` | `label`；`top`；`span` | `#/people/<alias>` | `dossier` |
| `vol` / `art` / `lt` / `eph` | 内容包 | `<包 id>` | `title` | 正文类字段（卷册页、`role`、`note`、`programNote`、`text`） | `#/shelf/<id>`、`#/vitrine/<id>`、`#/lighttable/<id>`、`#/ephemera` | `shelf-list`、`vitrine-list`、`lighttable-program`、`ephemera-list` |

- 明信片（`pc-`）**不进**检索索引：访客写的字不参与站内搜索（卷级）。
- `text` = 各组成段用「 · 」连接，再截到 §4.3 的字数上限；截断只保留前缀。
- 格式：`{ "schema": "v18/search-index@1", "docs": [ … ] }`，`docs` 按 `story → piece → public → person → 包` 再按 `id` 排序。
- **隐私子串核对（S-1.4）**：来源为受保护文件的四类（`story`、`piece`、`public`、`person`），每个组成段截断后都必须是 V17 公开语料中某一行的子串，否则退出 6 并报出 `id` 与该段前 20 字（卷级）。内容包是 V18 新内容，不做此核对。
- 体积超限时的截短顺序（§3.4 步 7「故事 > 人物 > 包」的卷级展开）：先截包，再截人物，再截 `piece` 与 `public`，最后截故事；每轮把该类 `text` 依次截到 120、80、40 字，直到达标；回执报告截短条数。

**`tools/v18_build_public_corpus.py`（一次性生成 V17 公开语料）**

| 项 | 值 |
|---|---|
| 输入 | `版本快照/立体沉浸_V17.zip`，先核对 §5.4 登记的 SHA-256，不一致即停机 |
| 抽取 | 只读 ZIP 内 `site/dist/` 下的 `.js .html .json .txt`：JSON 走解析遍历全部字符串；JS 用字符串字面量扫描（单引号、双引号、反引号，处理转义）；HTML 去标签取文本 |
| 规范化 | Unicode NFC；连续空白压成一个空格；去首尾空白。检索索引的组成段在核对前做同样处理 |
| 输出 | 两类字符串合并：① `.json` 文件里的**全部**字符串值（不论有无汉字，如人物索引的 `span`「2026-07 — 2026-11」）；② `.js` / `.html` 中至少含 2 个汉字的字符串。去重、排序，一行一条，gzip 写入 `tools/v17-public-corpus.txt.gz`；文件头注释记录 ZIP 的 SHA-256 与行数；体积 ≤ 1.5 MB（卷级） |
| 只读 | 生成后不再改动；`pack:sync` 只读它（gzip 解压在内存中完成） |

**步 9 回执**：§3.4 步 9 的字段 + `searchDocs`、`searchGzipBytes`、`searchTruncated`、`answersGzipBytes`、`maxImage1600Bytes`、`checkMs`；写到 stdout 与 `--receipt`。

**步 10 `--check`**：在内存中用派生缓存重建 manifest、全部 `data/*.v1.json`、检索索引、答案库产物，与磁盘逐字节比较；另核：每个内容包图片的源 SHA 都在派生缓存中，缓存列出的输出文件都存在。任一不符 → 退出 7，提示「内容包改了但还没同步 → 运行 npm run pack:sync」。`--check` 不调用 sharp 编码，保证 `prebuild` 快。

#### ② 负面禁区

- 检索索引存倒排表、分词结果或任何不是原文的字段（§3.4 步 7）。
- 为了让隐私核对通过而放宽规范化（如去掉标点再比较）。
- 输出图片保留 EXIF / GPS；上采样小图。
- manifest 或任何产物里出现时间戳、绝对路径、作者电脑用户名。
- 把明信片文字放进检索索引。
- `--check` 依赖 sharp 重新编码图片。

#### ③ 流程状态与打断

| 情况 | 落点 |
|---|---|
| 一张图压到质量下限仍超体积 | 退出 5，报出文件名与最终字节；作者换一张或裁小再跑 |
| 隐私核对失败 | 退出 6；这意味着受保护内容里有 V17 从未公开过的字段被选进了索引——Codex 不得改映射绕过，应停机报告（§6.9 3b 找 Claude） |
| 作者往内容包加了图却忘了 sync 就构建 | `prebuild` 退出 7，提示运行 `npm run pack:sync` |

#### ④ 机测指标

追加到 `pack-sync.test.mjs`（样例图片由 sharp 在临时目录里现画，不入库）：

| 用例 | 期望 |
|---|---|
| 2400×1600 带 GPS 的 JPEG | 三张 WebP，宽 480 / 960 / 1600，均无 EXIF / GPS |
| 1200 宽的图 | `-1600.webp` 宽 1200，manifest `w` = 1200 |
| 800 宽的图 | 退出 5 |
| 纯色 `#a88f6b` 图 | `dominant` 恰为 `#a88f6b` |
| 随机噪点 1600 宽图 | 质量降到下限仍超 → 退出 5 |
| LQIP | 以 `data:image/webp;base64,` 开头，长度合 §3.4 步 5 |
| manifest | 通过 `pack-manifest.schema.json`；`protectedSha` 与 `.sha256` total 一致 |
| 连跑两次写入模式 | `site/public/packs/**` 全部文件 SHA-256 相同 |
| 改一个卷册标题不 sync | `--check` 退出 7 |
| 新增图片不 sync | `--check` 退出 7 |
| 语料里删掉某故事正文那一行（临时语料） | 退出 6 |
| 不在 `public-content.json` 中的故事 ID | 不出现在索引里 |
| 明信片样例 | 不出现在索引里 |

| 指标 | 阈值 | 工具 |
|---|---|---|
| 上表用例与 18.2b 用例 | 全部通过 | `npm run test:packs` |
| 真实数据：检索文档数 | 按 §4.3 上限；回执记录实数（A1 实测约 210） | 回执 `searchDocs` |
| 真实数据：检索索引 gzip | 按 §3.4 步 7 | 回执 `searchGzipBytes` |
| 真实数据：`--check` 耗时 | ≤ 3 s（卷级） | 3 次取中位 |
| 语料文件 | ≤ 1.5 MB（卷级），SHA-256 记入回执 | `Get-Item` |
| 构建、守卫、C 盘、V17 回归 | 同 18.1a | 同 18.1a |

#### ⑤ Style Frame

不适用。

#### ⑥ 执行与收尾

`npm run pack:sync`（写入）→ 构建 → 机测 → `metrics.json` → `python tools/version.py save V18_18.3a_images-index` → commit `feat(v18): 18.3a images, manifest, detail data, search index, --check` → 推送 → 同档连跑 18.3b。

---

## 18.3b `pack:sync` 步 6、8：视频与字体子集

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§3.4、§4.6、§4.7、§1.8、§5.3、INV-06、INV-07、U-4
**改动文件**：
- `site/scripts/pack-sync/fonts.mjs`（新建）
- `site/scripts/pack-sync/fonts.test.mjs`（新建）
- `tools/fonts/fonts.lock.json`（新建）
- `tools/fonts/font-scopes.json`（新建）
- `tools/fonts/tygf-level1-3500.txt`（新建）
- `tools/fonts/fetch_fonts.py`（新建）
- `site/content-packs/empty-states.json`（新建，内容见附录 B）
- `site/content-packs/captions.en.json`（新建，内容见附录 B）
- `site/scripts/pack-sync.mjs`、`site/scripts/pack-sync.test.mjs`（18.2b 新建，本段接入步 6、8）
- `site/package.json`（现有）：加 `subset-font`、`fontkit`
- `tools/version.py`（现有）：名字以 `V18_` 开头的快照，`交付/` 只收 `交付/V18_*`（V17 及更早的验收材料已冻结在 git 与 V17 终包中，不再每段重复打包；2026-12-06 勘误）
- `tools/v18_thresholds.json`（18.1b 新建）、`CONTINUE_HERE.json`（现有）

生成物（不计数）：`site/public/fonts/**`、`third-party-notices.txt` 的 OFL 段。

#### ① 参数表

**分工（A1 勘误第 3 条）**：本段只做「把字切好、放好、登记好」；首屏预加载、回退字体的 `size-adjust` 等防跳动参数、按界面加载由 19.3 完成；各界面字号字重由 Antigravity 在各境 Style Frame 定稿（U-4）。

**字体源文件（`fonts.lock.json` + `fetch_fonts.py`）**

| 代号 | 文件（静态字重，不用可变字体） | 官方来源 |
|---|---|---|
| F1-400 / F1-600 | Noto Serif CJK SC Regular / SemiBold（SubsetOTF SC） | `github.com/notofonts/noto-cjk` Releases |
| F2-300 / F2-700 | Noto Sans CJK SC Light / Bold（SubsetOTF SC） | 同上 |
| F3-400 | LXGW WenKai Regular | `github.com/lxgw/LxgwWenKai` Releases |
| F4-400i / F4-400 | EB Garamond Italic / Regular（Regular 用于小型大写 `smcp`） | `github.com/octaviopardo/EBGaramond12` 或 `github.com/google/fonts`（`ofl/ebgaramond`） |
| F5-400 | IBM Plex Mono Regular | `github.com/IBM/plex` Releases |

- `fonts.lock.json` 每项：`face`、`family`、`version`、`url`、`sha256`、`bytes`、`license: "OFL-1.1"`、`licenseUrl`、`copyright`。Codex 开工时取各项目当时的最新正式版，写入精确 URL 与散列。
- `fetch_fonts.py` 下载到 `$env:V18_SOURCES\fonts\`（D 盘，计入 V18 增量，不入 git，§5.3）；已存在且散列一致则跳过；散列不符即删除重下一次，仍不符则失败。只从上表官方仓库下载；这是下载开源文件，不涉及上传或费用（INV-06）。
- 写入模式下源文件缺失 → 退出 5，提示「先运行 python tools/fonts/fetch_fonts.py」。`--check` 不需要源文件。

**各字体收哪些字（`font-scopes.json`，卷级）**

| 字体 | 收字范围 |
|---|---|
| F1-400 | 全部正文：`content.json`、`content-pieces.json`、`public-content.json` 全部字符串字段；`site/public/people/` 下 155 份人物文件全部字符串；内容包全部文字；`site/src/**/*.{js,jsx,mjs}` 中含汉字的字符串字面量 |
| F1-600 | 全部标题（故事、片段、内容包 `title`）+ `site/src` 界面字面量 + `firstScreen` 列表 |
| F2-300 | `site/src` 界面字面量 + 人物索引 `label / top / span` + 展柜 `role / note` + 剪报 `kind / medium / credit` |
| F2-700 | 全部标题 + `site/src` 界面字面量 + 数字 |
| F3-400 | `tygf-level1-3500.txt` 全部 3500 字（§4.7）+ `empty-states.json` + 已审明信片 + 剪报 `text` + `now.json` |
| F4（两款） | `captions.en.json` 全部值 + 内容包 `titleEn` |
| F5-400 | 只收拉丁字符 |
| 所有字体 | 另加基本拉丁可见字符 95 个；中文字体另加实际用到的中文标点（U+3000–U+303F、U+FF00–U+FFEF 中出现的字） |

`firstScreen`：`{ "face": "F1-600", "text": "<首屏可见标题字>" }` 与 `{ "face": "F4-400i", "text": "<首屏英文眉题>" }`。本段先填 V17 首页现有可见标题与附录 B 的 `realm.study` 题注；19.3 与 20.x 按正式首屏更新。

**切片规则（卷级）**

1. 每个字体按收字范围求出实际字符集，去掉源字体 `cmap` 里没有的字（列入回执「缺字清单」，不失败）。
2. 首屏子集单独成一个文件 `<face>-first.woff2`，体积按 §4.7 首屏上限判定。
3. 其余字符按 Unicode 码位升序排列，按连续码位段贪心切片：每片初始 180 个中文字符（拉丁字体整套一片），生成 WOFF2 后若超过 §4.7 单片上限，就把这片缩小 20%（卷级）重切，直到达标。
4. 每片的 `unicode-range` 写成该片的「最小码位-最大码位」一个区间（区间之间不重叠），样式表因此很短。
5. `subset-font` 选项：`targetFormat: 'woff2'`；中文字体加 `noHinting: true`；默认保留全部 OpenType 特性（竖排书脊要用 `vert` / `vrt2`，小型大写要用 `smcp`），超预算时才按「补救顺序」收窄。

**输出**

| 文件 | 内容 |
|---|---|
| `site/public/fonts/<face>/<face>-<两位序号>.woff2` | 切片 |
| `site/public/fonts/<face>/<face>-first.woff2` | 首屏子集（仅 F1-600 与 F4 眉题所用字款，两个文件合计计入 §2.1 首屏字体额度） |
| `site/public/fonts/<face>.css` | 该字体全部 `@font-face`：`font-family` 统一为 `V18 Serif`（F1）、`V18 Sans`（F2）、`V18 Hand`（F3）、`V18 Garamond`（F4）、`V18 Mono`（F5），用 `font-weight` / `font-style` 区分字重；`font-display: swap`；`src` 用相对路径 |
| `site/public/fonts/index.v1.json` | 每个字体：CSS 路径、切片数、总字节、字符集 SHA-256、首屏子集路径与字节、缺字清单（19.3 的加载器只读这个文件） |
| `third-party-notices.txt` V18 段 | 5 个字族各一行 `[OFL-1.1]` + 版权行，段末附 SIL OFL 1.1 全文一次（§4.7、INV-07） |

**步 6 视频**：按 §3.4 步 6 原规则只复制不转码，输出 `site/public/packs/media/<包 id>/`；`.vtt` 缺失按 18.2b 规则退出 2。

**步 8 体积**：`site/public/packs/`、`site/public/fonts/` 按 §3.4 步 8 判定，超出退出 5，并打印每个字体、每个包的字节表。

**步 10 追加**：重新计算各字体的字符集 SHA-256，与 `index.v1.json` 比较，不一致 → 退出 7（作者加了新字却没 sync）。

**超预算补救顺序（卷级，Codex 逐级尝试，每级都记回执）**：① 中文字体 `noHinting`（已默认）→ ② `keepFeatures` 收窄为 `kern, liga, vert, vrt2, locl, ccmp`（F4 另保留 `smcp, c2sc, onum`）→ ③ F1-600 与 F2-700 的收字范围去掉 `site/src` 界面字面量中长度 > 12 字的句子 → ④ 仍超：写 `CONSTITUTION-CONFLICT: §4.7 <实测字节> <建议>` 停机，不得自行删字族或改预算。

#### ② 负面禁区

- 引用任何第三方字体 CDN（§4.7、§6.8）；下载非上表官方仓库的字体文件。
- 使用可变字体再做实例化（引入不必要的变数）；用伪粗体 / 伪斜体（§4.7）。
- 子集时丢掉 `vert`（书脊竖排会变成横排标点）或 `smcp`（小型大写会退化为缩小的大写）。
- 把字体源文件提交进 git。
- 为了省体积从 F3 的 3500 字里删字（§4.7 规定必须包含）。
- 题注出现整句机翻、超过词数上限、或用生僻词（§4.6）。

#### ③ 流程状态与打断

| 情况 | 落点 |
|---|---|
| 字体首次全量切片 | 允许较慢：≤ 10 分钟（卷级）；之后按「源字体 SHA + 该片字符」缓存在 `website-cache/tmp/font-cache/`，无变化时字体步骤 ≤ 30 s（卷级） |
| 某个字在全部中文字体都缺 | 只进回执缺字清单（浏览器会用系统字体显示该字），不失败 |
| 作者新增内容带来新字 | `--check` 退出 7 → 作者跑 `npm run pack:sync` 即可，切片自动增补 |

#### ④ 机测指标

`site/scripts/pack-sync/fonts.test.mjs`（用真实源字体；源字体不在时整组跳过并在回执写「未测」，Gate 判 FAIL）：

| 用例 | 期望 |
|---|---|
| 每片 WOFF2 | 按 §4.7 单片上限 |
| 首屏子集（`F1-600-first` 与 F4 眉题子集两个文件合计） | 按 §4.7 首屏上限 |
| `site/public/fonts/` 总量 | 按 §3.4 步 8 |
| 覆盖率 | 每个字体收字范围内、源字体有的字，切片里一个不少（用 fontkit 读回 `cmap` 核对） |
| 特性保留 | 源字体有 `vert` / `vrt2` / `smcp` / `kern` 的，子集后仍有（fontkit 读 GSUB / GPOS） |
| F3 | 3500 字全部在切片中 |
| 确定性 | 连跑两次，`site/public/fonts/**` SHA-256 全同；若 WOFF2 编码器被证实不确定，改为比较「字符集 SHA + 解码后字形表 SHA」，并在回执登记原因 |
| 加一个新字到内容包不 sync | `--check` 退出 7 |
| 视频：7 MB 单文件 / 合计超限 | 退出 5 |
| `captions.en.json`、`empty-states.json` 真实文件 | 通过步 2 规则 |

| 指标 | 阈值 | 工具 |
|---|---|---|
| 全部测试 | 通过 | `npm run test:packs` |
| 各字体字节表与缺字清单 | 写入回执与 `metrics.json` 的 `packSync.fontsBytes` 等字段 | 回执 |
| `site/dist` 分账 | 按 §5.3 逐项达标 | `v18_disk_budget.py report` |
| 构建、守卫、C 盘、V17 回归 | 同 18.1a | 同 18.1a |

#### ⑤ Style Frame

不出概念图。Codex 额外生成一张**字体样张** `交付/V18_视觉验收/18.3b/font-specimen.webp`（1440 宽，用 Playwright 截本地 HTML）：五个字族各一行实际站内文字（故事标题、正文一段、纸签一句、题注两条、档案编号一组），在 `afternoon` 与 `night` 两个时段底色上各排一遍，并排一行竖排书脊示例。供 Gate 18 美术项和后续各境定字号时参考。

#### ⑥ 执行与收尾

`python tools/fonts/fetch_fonts.py` → `npm run pack:sync` → 构建 → 机测 → 样张 → `metrics.json` → `python tools/version.py save V18_18.3b_fonts` → commit `feat(v18): 18.3b self-hosted font subsets + video copy + size gates` → 推送 → **跨档 ⏸️**（`sol / high` → `astra / high`），输出 §6.6 停顿模板，再接：

```text
🔁【接力卡 · 18.3b → 18.4】
- 刚完成：内容管线（校验、图片、检索、字体）全部就位，提交 <SHA>；字体总量 <MB>，检索文档 <N> 条
- 下一步找：Codex
- 模型与强度：gpt-6.2-astra / high
- 复制下面这段发给它：
  「继续卷一。先读 交付/V18_进度看板.md，再按卷一 18.4 执行（git show origin/antigravity/redesign:交付/V18_规划书/卷一_Phase18_内容管线与本地AIGC.md）。做完产出 Gate 18 简报并停机。」
- 需要一起给它的文件：无
- 你（作者）需要做的事：把 Codex 切到 gpt-6.2-astra / high，然后发上面这段；想先看看字体效果，可以打开 交付/V18_视觉验收/18.3b/font-specimen.webp
```

---

## 18.4 本地程序化 AIGC：版画、纸纹 / 布纹法线、藏书票、邮戳与票根

**模型**：`gpt-6.2-astra / high`　**引用宪法条款**：§4.2、§6.8、§6.12、§5.3、§3.2、INV-06、INV-07
**改动文件**：
- `tools/aigc/_common.py`（新建：种子、调色板、写文件、SVG 序列化、`seeds.json` 读写）
- `tools/aigc/gen_prints.py`（新建）
- `tools/aigc/gen_paper_normals.py`（新建）
- `tools/aigc/gen_exlibris.py`（新建）
- `tools/aigc/gen_postmarks.py`（新建，邮戳与票根模板都在这里）
- `tools/aigc/contact_sheet.py`（新建）
- `tools/aigc/requirements.txt`（新建）
- `tools/aigc/test_aigc.py`（新建）
- `tools/v18_thresholds.json`（18.1b 新建）、`CONTINUE_HERE.json`（现有）

生成物（不计数）：`tools/aigc/seeds.json`、`site/public/v18/aigc/**`、`交付/V18_视觉验收/18.4/**`。

> 说明：这里的「AIGC」是**写代码画图**（程序化生成），不调用任何 AI 画图模型，不联网。宪法把它归在 AIGC 第 A 层（§4.2），许可登记为 `procedural-original`。

#### ① 参数表

**公共规则（`_common.py`，卷级）**

| 项 | 值 |
|---|---|
| 随机数 | `numpy.random.Generator(numpy.random.PCG64(seed))`；种子为非负整数；禁止用 `random` 模块或时间做种子 |
| 栅格输出 | Pillow 写 WebP，`method=6`；同一种子、同一依赖版本，输出逐字节一致 |
| SVG 输出 | 坐标保留 2 位小数；属性按固定顺序；无注释、无换行缩进；`viewBox` 固定；只用 `stroke="currentColor"` / `fill="currentColor"` / `fill="none"`，颜色由 CSS 按时段控制 |
| 调色板 | 纸 `#efe8dc`、`#e4dacf`（取自现有 `site/src/lighting/gallery-periods.js` 的 afternoon）、`#d9cbb4`；墨 `#1f1a17`、`#382b24`（dusk）；点缀 `#a4553a` 砖红、`#c89b4a` 赭黄、`#7d8a6a` 灰绿、`#3b4a63` 靛蓝 |
| `seeds.json` | 每个输出一条：`{ "id", "script", "scriptBlob", "seed", "params", "outputs": [{ "path", "sha256", "bytes" }], "license": "procedural-original" }`；`scriptBlob` = `git hash-object <脚本>`；按 `id` 排序；**不写生成时间**（§4.2 要求的「种子、参数、脚本 git SHA、输出 SHA-256」全部覆盖） |
| `id` 规则 | `aigc-<类别>-<名>-<种子>`，例 `aigc-print-linocut-window-1801`；18.2b 的许可校验靠这个 `id` 对上 `procedural-original` 的 `source` |
| 依赖 | `Pillow`、`numpy`，精确版本写 `requirements.txt`；装在 `venv-v18` |

**版画配图（`gen_prints.py`）**

| 项 | 值 |
|---|---|
| 风格 3 种 | `linocut` 麻胶版：图形剪影 + 沿形体走向的平行刀痕（刀痕宽 3–9 px，以 1600×2000 母版计），边缘用噪声位移做 1.5 px 的毛边，墨色覆盖率 35–55%；`screenprint` 丝网套色：2–3 个平涂色层，层间套色错位 2–4 px，其中一层用 45° 网点（网格 10 px）；`constructivist` 构成：6 栏瑞士网格上的圆、弧、色条，2 色 + 墨 |
| 母题 4 种 | `window` 窗格与斜光、`shelf` 书脊与书格、`leaf` 叶片与玻璃格、`stars` 星点与细连线（星点大小一律相同，避免任何「编码」暗示，§6.8） |
| 用色 | 纸 + 墨 + ≤ 2 种点缀；平涂，无渐变、无发光 |
| 候选库 | 3 风格 × 4 母题 × 3 种子 = 36 张，只输出到 `交付/V18_视觉验收/18.4/candidates/`（960 宽），不进网站 |
| 上站默认 8 张 | 每个母题取 `linocut` 与 `screenprint` 各 1 张（种子序号 0）；Gate 18 美术项可按 `id` 换选，重跑即可 |
| 上站规格 | `site/public/v18/aigc/prints/<id>-960.webp`（960×1200）与 `-480.webp`（480×600），WebP 质量 82；单张 ≤ 80 kB / ≤ 28 kB（卷级），超出则质量逐级降到 70，仍超即失败 |

**纸纹 / 布纹法线（`gen_paper_normals.py`）**

| 材质 | 结构 | 一张贴图代表的真实尺寸（卷级） | 平均坡度角（卷级） |
|---|---|---|---|
| `paper-cotton` 棉浆纸 | 细纤维噪声 + 低频起伏 | 0.20 m | 2–4° |
| `paper-laid` 直纹纸 | 横向细纹（周期整除 512）+ 纵向链线 | 0.20 m | 2–4° |
| `linen` 亚麻 | 平纹编织（经纬周期整除 512）+ 随机粗节 | 0.10 m | 6–10° |
| `kraft` 牛皮纸 | 长纤维 + 低频褶皱 | 0.25 m | 4–7° |

| 项 | 值 |
|---|---|
| 生成方式 | 先在环面（上下、左右首尾相接）上生成高度场，再求切线空间法线，保证无缝平铺 |
| 约定 | 512×512；OpenGL 约定（绿色通道 +Y 朝上，Three.js 默认） |
| 编码 | WebP 有损质量 90；单张 ≤ 110 kB（卷级），超出降到 80，仍超即失败；与浮点真值相比平均角误差 ≤ 2°（卷级） |
| 输出 | `site/public/v18/aigc/normals/<材质>-n.webp` |
| 不负责 | 粗糙度、法线强度（`normalScale`）等材质参数由卷三起各境 ① 段给出 |

**藏书票（`gen_exlibris.py`）**

| 项 | 值 |
|---|---|
| 画布 | `viewBox="0 0 100 130"`，纯线描单色（`currentColor`），线宽 0.35–1.2 |
| 构成 | 外框（双线矩形或拱顶）+ 纹饰带（玫瑰线 / 交织弧，参数由种子决定）+ 中央徽记（窗、翻开的书、叶、星四选一） |
| 文字槽 | 一个 `<rect data-slot="owner" fill="none" stroke="none">`，不小于 60×14；运行时由 DOM 叠加 F4 小型大写「EX LIBRIS」与小署名（§4.6、§6.8 名字只用小署名） |
| 数量与体积 | 12 款，`site/public/v18/aigc/exlibris/exlibris-<两位序号>.svg`；单个 ≤ 8 kB（卷级） |

**邮戳与票根（`gen_postmarks.py`）**

| 项 | 值 |
|---|---|
| 邮戳 | `viewBox="0 0 220 100"`：左侧双圆环（外半径 46、内半径 34）+ 右侧 5 道波浪注销线（振幅 3、波长 18）；用种子决定的虚线断口模拟不均匀的油墨；圆环上下各一条 `<path data-slot="place-top">` / `place-bottom`（供运行时 `textPath` 排地名），圆心一个 `data-slot="date"` 矩形（F5 日期）；6 款 |
| 票根 | `viewBox="0 0 200 90"`：外轮廓 + 一侧半圆齿孔（半径 1.2，间距 4）+ 虚线撕口 + 切角；`data-slot="title"`、`"no"`、`"date"` 三个文字槽；4 款 |
| 体积 | 单个 ≤ 6 kB（卷级） |
| 输出 | `site/public/v18/aigc/postmarks/`、`site/public/v18/aigc/stubs/` |
| 用途 | 剪报票根墙的外观（§6.12「不用照片，外观全部由 18.4 程序化生成」）、留笺箱邮戳（卷九）、运行时生成式微艺术的模板（§4.2 第 C 层，卷八 25.4） |

**总体积**：`site/public/v18/aigc/` 合计 ≤ 1.5 MB（卷级；计入 §5.3 分账表中 `public/v18/` 一栏，给三境 GLB 与色图留足余量）。

**`contact_sheet.py`（样张，只给人看，不进网站）**：用 Playwright 截一张本地 HTML，输出 `交付/V18_视觉验收/18.4/contact-sheet.webp`（2400 宽）。内容：36 张版画候选（每张下方标 `id`，上站的 8 张加框）；4 种法线各平铺 2×2，用掠射光 15° 与 45° 两种角度渲染，便于看接缝与质感；藏书票、邮戳、票根分别放在 `morning`、`dusk`、`late_night` 三个时段底色上（墨色按底色取深或浅）。

#### ② 负面禁区

- 往任何栅格图或 SVG 里写字：脚本中出现 `ImageDraw.text`、`ImageFont`、SVG `<text>`（§6.8 文字不烘进贴图；文字一律走 DOM 文字槽）。
- 人物、人脸、手、可辨认的真实建筑或商标；任何会被误读为「作者照片」的写实画面（§6.12 不冒充）。
- 渐变、发光、霓虹色、赛博风（§6.8）；版画里自带纸纹噪点（纸感由材质与 CSS 负责，自带噪点还会让文件变大）。
- SVG 引用外部资源（`<image>`、`href="http…"`、`font-family`）。
- 法线贴图有接缝、或坡度角过大导致「塑料感 / 橡胶感」。
- 用时间、进程号做种子；`seeds.json` 写入生成时间。
- 调用任何联网服务或 AI 绘图接口（INV-06）。

#### ③ 流程状态与打断

| 情况 | 落点 |
|---|---|
| 某张版画超体积 | 按 ① 降质量；仍超 → 换下一个种子（种子序号 +1，回执登记），不得放宽体积 |
| Gate 18 美术项要求换选 | Antigravity 只给 `id` 清单或参数改动；Codex 重跑 `gen_prints.py --pick <id…>`，`seeds.json` 与样张同步更新，记为 `18.4-r1` |
| 依赖版本升级导致输出变化 | 只在 Gate 之间允许；升级后全部重生成，`seeds.json` 整体更新，回执说明原因 |

#### ④ 机测指标

`tools/aigc/test_aigc.py`（`python -m unittest`）：

| 指标 | 阈值 | 说明 |
|---|---|---|
| 确定性 | 每个脚本同种子跑两次，输出 SHA-256 全同 | 写到两个临时目录比较 |
| `seeds.json` 完整 | `site/public/v18/aigc/` 每个文件都有条目，散列与字节一致；`scriptBlob` 与当前脚本一致 | — |
| 无文字 | 4 个生成脚本源码中无 `ImageDraw.text`、`ImageFont`、`<text` | 正则扫描 |
| SVG 合规 | 无 `<text`、`<image`、`http`、`font-family`；含规定的 `data-slot`；使用 `currentColor`；体积按 ① | 解析 XML |
| 法线无缝 | 首尾两列（行）的平均差 ≤ 内部相邻列（行）平均差 × 1.5（卷级） | numpy |
| 法线坡度 | 每种材质平均坡度角落在 ① 表区间 | numpy |
| 法线精度 | 与浮点真值平均角误差 ≤ 2°（卷级） | numpy |
| 版画用色 | 面积 ≥ 1% 的颜色簇 ≤ 6 个（卷级） | 量化统计 |
| 版画尺寸与体积 | 按 ① | Pillow |
| 总体积 | `site/public/v18/aigc/` ≤ 1.5 MB（卷级） | 文件系统 |
| `pack:sync` 联动 | 测试内容包中一张 `procedural-original` 图片引用真实 `seeds.json` 的 `id` → 退出 0；引用不存在的 `id` → 退出 4 | `npm run test:packs` 追加用例 |
| 构建、守卫、C 盘、V17 回归、`site/dist` 分账 | 同 18.1a；分账按 §5.3 | 同 18.1a |

#### ⑤ Style Frame

本段的「Style Frame」就是 `contact-sheet.webp` 与 18.3b 的 `font-specimen.webp`，两张图一起进 Gate 18 简报，供 Antigravity 美术审图。不另出 AI 概念图。

#### ⑥ 执行与收尾

`pip install -r tools/aigc/requirements.txt`（在 `venv-v18` 中）→ 依次运行四个生成脚本 → `contact_sheet.py` → `npm run pack:sync` → 构建 → 机测 → `metrics.json`（`aigc` 字段：各类文件数、总字节、法线坡度与误差、确定性结果）→ `python tools/version.py save V18_18.4_aigc` → commit `feat(v18): 18.4 procedural prints, normals, ex-libris, postmarks + seeds` → 推送 → **Gate 18 停机**。

---

## Gate 18 判定标准

### 机器项（`python tools/v18_gate_check.py --gate 18`，全部 PASS 才送美术审图，§6.7 第 1 条）

汇总 18.1a–18.4 共 7 段的 `metrics.json` 与阈值表，逐项必须 PASS：

| 组 | 项目 | 依据 |
|---|---|---|
| 不变量 | INV-01 160/160（另用 `tools/v18_protected_guard.py` 复核三方一致）；INV-06 费用 ¥0、外发无；INV-07 V18 段与 `seeds.json` 齐全；INV-08 构建 0 错误 0 告警 | §0.3 |
| V17 原样 | 7 段的 V17 路由回归全部通过 | 0.3.5 |
| 磁盘 | C 盘差值每段达标；V18 增量与 `.git` 增量达标；`site/dist` 分账逐项达标 | §5.1、§5.3 |
| 核对工具 | doc-lint 跑 A1 与本卷退出 0；gate-check 自测通过；看板 `--check` 通过 | §6.9、§6.11 |
| 内容管线 | 10 份 Schema 与宪法一致且全部编译；`pack:sync` 测试全部通过（退出码 2–7 每种都有用例触发）；真实数据 `--check` 退出 0 且 ≤ 3 s（卷级）；连跑两次产物逐字节一致；检索文档数、检索索引体积、答案库体积达标 | §3.4、§4.3 |
| 字体 | 总量、单片、首屏子集达标；覆盖率与特性保留测试通过；F3 含 3500 字 | §4.7、§3.4 |
| 程序化素材 | `test_aigc.py` 全部通过；总体积 ≤ 1.5 MB（卷级） | §4.2 |
| 未测项 | Phase 18 不涉及的 G1–G5 与 3D 字段为 N/A；任何已生效但缺失的字段 = FAIL | 18.1b |

### Gate 18 简报（Codex 生成）

路径 `交付/V18_视觉验收/Gate18/Gate18_brief.md`，**一页以内**，作者看得懂：

1. 一句话结论：机器项 PASS / FAIL。
2. 关键数字表：受保护文件、`site/dist` 七栏分账、V18 增量、字体各字族字节、检索文档数与体积、程序化素材体积。
3. 两张图：`font-specimen.webp`、`contact-sheet.webp`。
4. 缺字清单（若有）、超预算补救记录（若有）、被截短的检索条目数。
5. 时间表现状（0.4）。
6. 费用 ¥0；外发无。

### 美术项（Antigravity，只看两张图，不复核数字，§6.7 第 2 条）

审三件事，结论写成一页：
- 版画：上站 8 张是否保留默认，或给出换选 `id` 清单；整体是否符合「纸木、自然光、编辑式阅读」（`AGENTS.md`）的气质。
- 法线：四种材质看起来是纸和布，不是塑料或橡胶；无接缝。
- 藏书票、邮戳、票根：线条粗细与纹饰密度在三种时段底色上都耐看。
- 字体样张：五个字族搭配是否成立（字号字重不在此定，留给各境 Style Frame，U-4）。

结论二选一：**PASS**；或**美术返工单**（只允许换种子、改 ① 表中的参数值，精确到 `id` 与数值，§6.9 3a），由 Codex 以 `18.4-r1` 执行后直接回到本 Gate 的美术项。

> 2026-12-06：作者否决了首轮美术 PASS，本 Gate 改按下文「Gate 18 返工 R1」执行；本节以下关于签认与清理的规定在返工完成后照常适用。

### 作者签认后

Codex 按 §5.4 执行本卷滚动清理（删除 18.0–18.4 各段 ZIP 与 `回退预览/18.*/`，保留 Gate 18 里程碑 ZIP + 回执 + 简报引用原帧）；`v18_disk_budget.py report` 前后各跑一次写入回执；进度看板标记「Gate 18 已过」。卷二须已获作者批准才开工。

Gate 18 停机时 Codex 输出 §6.6 Gate 停机模板，再接：

```text
🔁【接力卡 · Gate 18 美术审图】
- 刚完成：卷一全部 7 段，机器项 <PASS/FAIL>（FAIL 时不送审，按 §6.9 返工）
- 下一步找：Antigravity
- 模型与强度：不用切换
- 复制下面这段发给它：
  「你是《立体手记》V18 的美术总监。请只看这两张图：font-specimen.webp、contact-sheet.webp，按卷一『Gate 18 美术项』四条审图，结论二选一：PASS，或美术返工单（只写要换的版画 id 和要改的参数值）。不用复核数字。最后按宪法 §6.10 附接力卡。」
- 需要一起给它的文件：交付/V18_视觉验收/18.3b/font-specimen.webp、交付/V18_视觉验收/18.4/contact-sheet.webp、卷一「18.4 ① 参数表」与「Gate 18 美术项」两节
- 你（作者）需要做的事：把两张图和上面这段发给 Antigravity；拿到结论后发回 Codex。美术 PASS 后，你再回复 Codex「Gate 18 通过」即完成签认
```

---

## Gate 18 返工 R1：馆藏版画、实拍质感、立体票证与字体重选（2026-12-06 新增）

**起因**：Gate 18 机器项全部 PASS，Antigravity 美术项判 PASS，但**作者否决**：样张「被框死、没有美感」。复盘的根因在规格本身，不在执行：18.4 只许写代码画几何图形，版画因此成了方块、圆和直线拼的矢量图，纸布成了灰色噪点；18.3b 只用最常见的 Noto 字族。作者于 2026-12-06 选定方向「真藏品 + 实拍质感 + 立体渲染」：¥0、不上传、来源如实标注，不改任何红线。

**总原则（本节全部条目适用）**
- 美感来自真东西：真版画（博物馆开放馆藏的公有领域作品）、真材质（实物扫描的 CC0 质感图）、真光影（Blender 离线渲染）。代码只负责搬运、裁切、压缩、登记与渲染，**不再用代码「画」上站的图**。
- 只下载、不上传：从下列官方开放接口或官网下载文件属于「下载开源文件」，不是外发（INV-06）；请求中只含检索词与馆藏编号，不含任何作者个人信息。
- 如实标注：馆藏作品一律标「收藏」，展签写作者、年代、馆藏机构、馆藏号、来源链接，不得写成作者本人作品（§6.12）。
- 不改原作：馆藏图只允许去白边裁切、等比缩放、压缩；不得调色、加滤镜、加纸纹、拼贴或局部涂改。
- 作者把关：每个返工段都先出候选或对比样张，**作者选定后**才进入上站，选定这一步写进接力卡「你需要做的事」。

返工共三段，按顺序执行；每段结束按 §6.6 输出 ⏸️ 停顿模板等作者选定，三段全部完成后回到 Gate 18（机器项 → 美术项 → 作者签认）。

| 段 | 内容 | 模型 | 段末停顿 |
|---|---|---|---|
| 18.3b-r1 | 字体重选：候选字族对比样张 → 作者选定 → 接入字体管线 | `gpt-6.2-sol / high` | ⏸️ 作者选字族组合（选定后同段继续接入，接入完再停） |
| 18.4-r1a | 馆藏版画 + 实拍纸布质感 | `gpt-6.2-sol / high` | ⏸️ Antigravity 选定材质（版画 48 件全部入候选库，作者不逐件勾选） |
| 18.4-r1b | 立体票证：藏书票、邮戳、票根的 Blender 渲染 | `gpt-6.2-sol / high` | **Gate 18 停机** |

---

### 18.3b-r1 字体重选

**改动文件**：`tools/fonts/fonts.lock.json`、`tools/fonts/font-scopes.json`、`tools/fonts/fetch_fonts.py`（18.3b 新建）；`tools/fonts/specimen_compare.py`（新建）；`site/scripts/pack-sync/fonts.mjs`、`site/scripts/pack-sync/fonts.test.mjs`（18.3b 新建，仅在字族变化时改）。

**候选字族**（全部须为 SIL OFL 1.1；Codex 下载后逐个读取仓库中的 `LICENSE` / `OFL.txt` 原文核对，不是 OFL 的当场剔除并在回执说明）

| 角色 | 候选 | 来源 |
|---|---|---|
| 中文标题 / 书脊 / 扉页（有性格的展示字） | 朱雀仿宋 Zhuque Fangsong（含 Alegreya 拉丁字形）；得意黑 Smiley Sans；思源宋体 SemiBold（现用，作对照） | `github.com/TrionesType/zhuque`；`github.com/atelier-anchor/smiley-sans`；现有 |
| 中文正文（长文阅读） | 思源宋体 Regular（现用，保留为默认）；朱雀仿宋 | 同上 |
| 中文界面小字 | 思源黑体 Light（现用）；朱雀仿宋 | 同上 |
| 手写 | 霞鹜文楷（现用） | 现有 |
| 英文题注 / 扉页 | EB Garamond（现用）；Cormorant Garamond；Fraunces；Instrument Serif | `github.com/google/fonts` 对应 `ofl/` 目录或各自官方仓库 |
| 编号 | IBM Plex Mono（现用） | 现有 |

不纳入：霞鹜新致宋（基于 IPAmj 明朝，许可非 OFL）；任何「免费商用」但许可原文不是 OFL 的字体。

**对比样张 `交付/V18_视觉验收/18.3b-r1/font-compare.webp`**（2400 宽，Playwright 截本地 HTML，只给人看）

- 组合三套，每套一列，左右并排：
  - **甲（对照）**：现行 5 字族原样。
  - **乙（文气）**：标题朱雀仿宋，正文思源宋体，界面思源黑体 Light，手写霞鹜文楷，英文 Cormorant Garamond，编号 IBM Plex Mono。
  - **丙（现代）**：标题得意黑，正文思源宋体，界面朱雀仿宋，手写霞鹜文楷，英文 Fraunces 或 Instrument Serif（两者各出一行，由作者挑），编号 IBM Plex Mono。
- 每套用同一组真实内容排出 5 个真实场景：书房首屏标题与英文眉题、一段故事正文（取 `public-content.json` 第一篇）、竖排书脊、纸签手写卡（附录 B 空态文案）、档案编号。
- 每个场景分别放在午后纸底与夜间暗底上。
- 不得在样张里用伪粗体 / 伪斜体（§4.7）。

**接入**：作者选定后，按选定组合改 `fonts.lock.json`（字族、版本、URL、SHA-256、许可原文 SHA-256）与 `font-scopes.json`（角色不变，只换字族），重跑 18.3b 全部流程与测试。§4.7 的体积数值一律不变：单片 ≤ 60 kB、首屏子集 ≤ 60 kB、`site/public/fonts/` ≤ 4.5 MB；字族上限按 §4.7 2026-12-06 补充为 6 个（第 6 个只收拉丁字母与数字）。

**作者选定（2026-12-06）**：丙套 + Fraunces。标题 / 书脊 / 扉页 = 得意黑；正文 = 思源宋体 Regular；界面小字 = 朱雀仿宋；手写 = 霞鹜文楷；英文 = Fraunces（Regular、Italic；小型大写若字体不含 `smcp` 则改用常规大写加字距）；编号 = IBM Plex Mono（只收拉丁）。`firstScreen` 子集改为得意黑首屏标题字 + Fraunces 眉题。

**缺字规则（卷级）**：展示字（朱雀仿宋、得意黑）对「标题 + `firstScreen`」实际用字的缺字率 > 0.5% 时，该字体不得担任标题，回执列出缺字；缺字率 ≤ 0.5% 时，缺的字由 CSS 回退到思源宋体，回执登记。

**④ 机测**：18.3b 原有指标全部沿用；另加 `license` 核对（每个字族的许可原文含 `SIL OPEN FONT LICENSE Version 1.1`）与缺字率。

---

### 18.4-r1a 馆藏版画与实拍纸布质感

**改动文件**：`tools/curate/fetch_museum.py`（新建）、`tools/curate/fetch_textures.py`（新建）、`tools/curate/process_prints.py`（新建）、`tools/curate/process_textures.py`（新建）、`tools/curate/registry.json`（新建，作用同 `seeds.json`）、`tools/curate/test_curate.py`（新建）、`tools/aigc/contact_sheet.py`（18.4 新建，改为新样张）；`tools/v18_thresholds.json`、`CONTINUE_HERE.json`（现有）。

生成物（不计数）：`site/public/v18/curated/**`、`交付/V18_素材候选/prints.md`、`交付/V18_视觉验收/18.4-r1a/**`。

**一、馆藏版画**

| 项 | 值 |
|---|---|
| 来源（只用这四家的官方开放接口） | 大都会艺术博物馆 Open Access（Collection API，`isPublicDomain: true`）；克利夫兰艺术博物馆 Open Access（`share_license_status: CC0`）；芝加哥艺术博物馆（`is_public_domain: true`，IIIF 图像）；荷兰国立博物馆（CC0） |
| 许可登记 | `license.kind: "CC0-1.0"`，并填 `attribution`（作者 · 年代 · 机构 · 馆藏号）与 `url`（作品页）（§3.2 结构） |
| 主题（4 组，对应三境） | ① 书房 · 文房清供：十竹斋书画谱 / 笺谱的器物、文房与博古页；② 花房 · 花鸟草木：十竹斋花卉页、日本花鸟版画（如小原古邨、歌川广重的花鸟作品）、欧洲植物图谱版画；③ 档案馆 · 星图：公有领域的天文星图版画；④ 长廊 · 器物：器物、瓷器、工具类版画 |
| 选材偏好（卷级） | 木版、铜版、石版等**版画**优先，其次为水墨、手绘图谱；静物、花鸟、器物、星图为主；不选人物肖像、宗教偶像、战争与裸体题材；画面单边原图 ≥ 1600 px |
| 候选 | 每组 ≥ 12 件，共 ≥ 48 件，写入 `交付/V18_素材候选/prints.md`：缩略图、标题、作者、年代、机构、馆藏号、作品页链接、原图尺寸；Antigravity 每组推荐 2 件并写一句理由 |
| 候选库（作者 2026-12-06 改定） | 48 件**全部**入库，不在本段挑选；库存只登记元数据与官方原图地址、SHA-256，不存原图、不上站；以后各卷做到哪个场景，由 Claude 出原型时按该场景的色板与构图从库里选，作者看原型时一并认可；库可随时增补，增补仍走本表来源与许可规则 |
| 本段上站 | 只为 Gate 18 挂墙预览取 8 件（Antigravity 每组推荐 2 件，作者复审时可换）；这 8 件按下文处理上站，其余 40 件等被场景选中时再按同一规格重取、处理、上站，体积计入那一卷 |
| 处理（每件被选中上站时） | 只做：去白边、灰边、翻拍黑边与馆方标尺；允许截取画面局部（作者 2026-12-06 认可），截局部时展签与 `attribution` 末尾加「（局部）」，`license` 另记裁切框 `crop: [x, y, w, h]`（原图像素）→ 等比缩放到长边 1200 与 600 → WebP 质量 85；**不调色、不加滤镜、不加纸纹** |
| 上站规格 | `site/public/v18/curated/prints/<id>-1200.webp` 与 `-600.webp`；单张 ≤ 160 kB / ≤ 50 kB（卷级），超出则质量逐级降到 75，仍超则缩到长边 1080 / 540 |
| `id` 规则 | `print-<机构缩写>-<馆藏号去符号>`，例 `print-met-1984123` |

**二、实拍纸布质感**

| 项 | 值 |
|---|---|
| 来源 | ambientCG 与 Poly Haven（两站全部资产为 CC0，`license.kind: "CC0-1.0"`，`url` 填资产页） |
| 材质（4 种，与 18.4 同名，便于卷三起直接替换） | `paper-cotton` 棉浆纸、`paper-laid` 直纹纸、`linen` 亚麻布、`kraft` 牛皮纸；每种先列 3 个候选资产写进 `交付/V18_素材候选/textures.md`，Antigravity 选 1 个 |
| 下载 | 2K 分辨率的 Color / Normal（OpenGL 约定）/ Roughness 三张；Normal 若只有 DirectX 约定，翻转绿色通道后登记 |
| 处理 | 缩到 1024×1024 与 512×512 两档；保持原资产的无缝平铺；Color 为 WebP 质量 85，Normal 质量 90，Roughness 单通道质量 80 |
| 上站规格 | `site/public/v18/curated/textures/<材质>-<color|normal|rough>-<1024|512>.webp`；1024 档单张 ≤ 160 kB，512 档 ≤ 50 kB（卷级） |
| 停用 | 18.4 的程序化法线不再上站：从 `site/public/v18/aigc/normals/` 删除，`gen_paper_normals.py` 保留在仓库但不再运行 |

**总体积（卷级）**：`site/public/v18/curated/` + `site/public/v18/aigc/` 合计 ≤ 3.5 MB，计入 §5.3 分账表 `public/v18/` 一栏；该栏余量留给三境 GLB 与色图。

**样张 `交付/V18_视觉验收/18.4-r1a/contact-sheet.webp`**（2400 宽）：
- 48 件版画候选按 4 组排列，每张下方标 `id`、作者、年代，挂墙预览用的 8 件加框。
- 4 种材质各用 Blender 渲染一张：一张 A5 纸 / 一块布平铺在桌面，掠射窗光 15° 与 45° 各一张，能看出纤维与起伏。
- 再附「挂墙效果」一张：挂墙预览的 8 件版画装在简单木框里，挂在 Blender 渲染的白墙上，午后侧光。

**② 负面禁区**
- 来源不在上表四家馆藏与两家质感站之内；许可字段不是 CC0 / 公有领域；用搜索引擎图片或二手转载。
- 改原作：调色、滤镜、加纸纹、拼贴、局部修补、AI 放大或补画；截了局部却不标「（局部）」。
- 展签或任何文案暗示馆藏作品是作者本人的作品或收藏的实物（只能写「我喜欢的画」或「收藏」意义上的喜欢）。
- 人物肖像、宗教偶像、战争与裸体题材。

**④ 机测**（`tools/curate/test_curate.py`）

| 指标 | 阈值 |
|---|---|
| 登记完整 | `site/public/v18/curated/` 每个文件在 `registry.json` 有条目：来源机构、作品页 / 资产页 URL、许可、原图 SHA-256、输出 SHA-256 与字节 |
| 许可 | 全部为 `CC0-1.0`；馆藏条目的 `attribution` 与 `url` 非空 |
| 未改原作 | 参考图 = 原图按同一裁切框、同一缩放算法缩到输出尺寸后无损保存；输出图与参考图逐像素平均 ΔE（CIE76）≤ 3，且两图全图 Lab 均值之差 ΔE ≤ 1（抓整体调色）（卷级；2026-12-06 勘误：原口径把缩放造成的细线模糊算成色差） |
| 无缝 | 质感图首尾两列（行）平均差 ≤ 内部相邻列（行）平均差 × 1.5（卷级，沿用 18.4） |
| 尺寸与体积 | 按上表 |
| 总体积 | ≤ 3.5 MB（卷级） |
| 构建、守卫、C 盘、V17 回归、`site/dist` 分账 | 同 18.1a；分账按 §5.3 |

---

### 18.4-r1b 立体票证

**改动文件**：`tools/blender/v18_ephemera_render.py`（新建）、`tools/blender/v18_ephemera_scene.py`（新建）、`tools/aigc/gen_exlibris.py`、`tools/aigc/gen_postmarks.py`（18.4 新建，改纹样）、`tools/aigc/test_aigc.py`（18.4 新建）、`tools/aigc/contact_sheet.py`。

**一、纹样升级**（SVG 仍是运行时第 C 层微艺术的模板，§4.2）
- 线条不再一律细线：主框线 1.6–2.4，纹饰 0.6–1.2，同一款内至少两种线宽。
- 纹饰参考公有领域藏书票与十竹斋笺谱的边框、卷草、回纹（只参考结构，不描摹任何具体作品），由种子组合生成；中央徽记从 4 种扩到 8 种（窗、书、叶、星、砚、灯、钥匙、信封）。
- 邮戳加油墨不均：圆环与注销线按种子做 10–30% 的断墨。
- 18.4 原有约束全部沿用：不写字、`currentColor`、`data-slot` 文字槽、单个体积上限。

**二、Blender 立体渲染**（静态图，上站用于剪报墙、留笺箱与卷册扉页）

| 项 | 值 |
|---|---|
| 载体 | 藏书票：卡纸 0.4 mm，四边带极轻毛边；邮戳：盖在 18.4-r1a 选定的 `paper-cotton` 信封纸上；票根：`kraft` 卡纸 0.3 mm，齿孔真实打穿 |
| 工艺 | 藏书票为凸版压印：纹样区域下压 0.08 mm，墨色只在受压面；邮戳墨层用噪声控制浓淡与晕开（晕开半径 0.1–0.2 mm） |
| 材质 | 纸面一律用 18.4-r1a 的实拍 Color / Normal / Roughness 贴图；纸面 roughness ≥ 0.6（§6.8） |
| 灯光 | 单一窗光（面光源，色温 5200 K）从左上 35° 斜射 + 弱环境光；投影柔和，可见纸张厚度 |
| 相机 | 正上方偏 12°，焦距 85 mm 等效，景深轻微 |
| 渲染 | Cycles，降噪开；分片可断点续跑（S-1.7）；输出带透明通道的 PNG，再转 WebP 质量 85 |
| 数量 | 藏书票 6 款、邮戳 4 款、票根 4 款，共 14 张；每张长边 800 px，单张 ≤ 80 kB（卷级） |
| 输出 | `site/public/v18/curated/ephemera/<id>-800.webp`；登记进 `registry.json`，`license.kind: "procedural-original"`（纹样与渲染均为原创，所用质感贴图的 CC0 来源一并列出） |
| 文字 | 渲染图上一律不出现文字；运行时仍用 DOM 文字槽叠加（§6.8） |

**样张**：`交付/V18_视觉验收/18.4-r1b/ephemera-sheet.webp`：14 张渲染图排在桌面上，另附与 18.4 线描版的左右对照。

**④ 机测**：18.4 原 `test_aigc.py` 指标沿用；另加：渲染图含透明通道、无文字（OCR 检出字符数 = 0）、体积按上表、`registry.json` 完整、Blender 渲染同参数重跑输出 SHA-256 一致（降噪种子固定）。

---

### 回到 Gate 18

三段完成后，Gate 18 按原「判定标准」重走，另做以下替换：
- 简报的两张图换为 `font-compare.webp`（标出作者选定的组合）、`18.4-r1a/contact-sheet.webp`、`18.4-r1b/ephemera-sheet.webp` 三张。
- 机器项「程序化素材」一行换为 `test_curate.py` 与新 `test_aigc.py` 全部通过、`public/v18/` 本卷素材 ≤ 3.5 MB（卷级）。
- 美术项不再只核对参数，必须回答一个问题：「这些东西挂在作者的书房里，作者会不会愿意多看一眼？」并指出最弱的 3 件及替换建议。
- **作者签认是最终判定**：美术项 PASS 而作者否决时，按作者意见返工（§6.7）。

---

## 附录 A · 本卷文件总清单

| 段 | 新建 | 改动（现有或前段已建） |
|---|---|---|
| 18.1a | `tools/v18_env.ps1`、`tools/v18_disk_budget.py`、`.gitattributes`、`tools/protected-160.blobs`、`tools/protected-160.sha256`、`site/scripts/protected-guard.mjs`、`tools/v18_protected_guard.py` | `site/package.json`、`CONTINUE_HERE.json`、`tools/version.py` |
| 18.1b | `tools/v18_doc_lint.py`、`tools/v18_gate_check.py`、`tools/v18_thresholds.json`、`tools/v18_board.py`、`tools/tests/test_v18_tools.py`、`交付/V18_进度看板.md`、`交付/V18_接力/README.md` | `CONTINUE_HERE.json` |
| 18.2a | `tools/pack-schemas/` 下 `common`、`volume`、`artifact`、`lighttable`、`ephemera`、`postcards`、`now`、`answers` 共 8 份 `.schema.json` | `tools/tests/test_v18_tools.py`、`CONTINUE_HERE.json` |
| 18.2b | `tools/pack-schemas/postbox-config.schema.json`、`tools/pack-schemas/pack-manifest.schema.json`、`site/scripts/pack-sync.mjs`、`site/scripts/pack-sync.test.mjs`、`site/content-packs/postbox.config.json`、`site/content-packs/README.md`、`site/content-packs/_drafts/.gitkeep` | `site/package.json`、`tools/v18_thresholds.json`、`CONTINUE_HERE.json` |
| 18.3a | `site/scripts/pack-sync/images.mjs`、`site/scripts/pack-sync/outputs.mjs`、`tools/v18_build_public_corpus.py` | `site/scripts/pack-sync.mjs`、`site/scripts/pack-sync.test.mjs`、`site/package.json`、`tools/v18_thresholds.json`、`CONTINUE_HERE.json` |
| 18.3b | `site/scripts/pack-sync/fonts.mjs`、`site/scripts/pack-sync/fonts.test.mjs`、`tools/fonts/fonts.lock.json`、`tools/fonts/font-scopes.json`、`tools/fonts/tygf-level1-3500.txt`、`tools/fonts/fetch_fonts.py`、`site/content-packs/empty-states.json`、`site/content-packs/captions.en.json` | `site/scripts/pack-sync.mjs`、`site/scripts/pack-sync.test.mjs`、`site/package.json`、`tools/v18_thresholds.json`、`CONTINUE_HERE.json`、`tools/version.py` |
| 18.4 | `tools/aigc/_common.py`、`tools/aigc/gen_prints.py`、`tools/aigc/gen_paper_normals.py`、`tools/aigc/gen_exlibris.py`、`tools/aigc/gen_postmarks.py`、`tools/aigc/contact_sheet.py`、`tools/aigc/requirements.txt`、`tools/aigc/test_aigc.py` | `tools/v18_thresholds.json`、`CONTINUE_HERE.json` |

全卷不触碰：160 份受保护文件、`site/src/**`（V17 源码）、`site/vite.config.js`。

---

## 附录 B · 空态文案与英文题注初稿（作者批准本卷即批准这两份初稿，之后随时可改）

由 Claude 起草（§4.6、§1.8）。18.3b 原样写入，键名供以后各卷的界面代码引用；后续卷新增界面文字时只追加键，不改已有键。

**`site/content-packs/empty-states.json`**（宪法已定的 4 句逐字照抄，其余为初稿）

```json
{
  "shelf.bay.empty": "这一格还在慢慢长",
  "shelf.below-floor": "书架才刚开始摆，先从目录里翻翻看",
  "vitrine.closed": "整理中",
  "vitrine.closed.hint": "展柜还在布置，先看看作品目录",
  "ephemera.sparse": "墙上先钉着这些，其余的还在路上",
  "timeline.as-list": "日子还不够多，先按月份排成一列",
  "postbox.first": "第一张明信片，等你来写",
  "now.stale": "上次更新：{date}",
  "guide.no-result": "没找到，换个说法，或看目录"
}
```

**`site/content-packs/captions.en.json`**（每条 ≤ 6 词，美术馆展签式小题注，不是翻译）

```json
{
  "realm.study": "The Reading Room",
  "realm.conservatory": "The Glasshouse",
  "realm.archive": "An Archive of People",
  "i01.now": "Now, in Movable Type",
  "i02.reader": "On the Desk",
  "i03.shelf": "A Shelf That Grows",
  "i04.wall": "Constellations",
  "i05.catalog": "Card Catalogue",
  "i06.dossier": "Dossier",
  "i07.vitrine": "Things I Made",
  "i08.lighttable": "Pictures I Keep",
  "i09a.ephemera": "Clippings & Stubs",
  "i09b.timeline": "A River of Months",
  "i10.postbox": "Leave a Postcard",
  "i11.magazine": "The Magazine",
  "status.shipped": "Shipped",
  "status.prototype": "Prototype",
  "status.attempt": "Attempt",
  "status.wish": "Wish",
  "month.01": "Jan", "month.02": "Feb", "month.03": "Mar", "month.04": "Apr",
  "month.05": "May", "month.06": "Jun", "month.07": "Jul", "month.08": "Aug",
  "month.09": "Sep", "month.10": "Oct", "month.11": "Nov", "month.12": "Dec",
  "exlibris": "Ex Libris",
  "colophon": "A Notebook in Three Rooms"
}
```

用法示例（§4.6 排版规则）：「采光书房 · The Reading Room」「看片台 · Pictures I Keep」「原型 · Prototype」。「Pictures I Keep」与「我收藏的画」对应，强调是收藏，不是作者画的（§6.12）。

---

## 附录 C · 现在这一步的接力卡

```text
🔁【接力卡 · 卷一 待批准】
- 刚完成：卷一规划书（7 段 + Gate 18）写完；A1 随附 6 条勘误（不放宽任何红线）
- 下一步找：作者本人 → 然后 Codex
- 模型与强度：gpt-6.2-sol / medium
- 复制下面这段发给它：
  「开始 V18。读取桌面 V18_资料 里的《卷一_Phase18_内容管线与本地AIGC.md》，从 18.0 开工前检查做起：先把修订 A1 和卷一原样推送到 antigravity/redesign，再做 V17 公网验收并列出清理清单，然后停下等我确认。」
- 需要一起给它的文件：V18_总控与双AI自动化协作总宪法_A1.md、卷一_Phase18_内容管线与本地AIGC.md（都在桌面 V18_资料 文件夹）
- 你（作者）需要做的事：已于 2026-12-06 批准卷一（含 A1 与附录 B 文案初稿）；把 Codex 切到 gpt-6.2-sol / medium，发上面这段
```

---

## 勘误记录

| 日期 | 位置 | 说明 |
|---|---|---|
| 2026-12-06 | 18.0 ④「清理后实际释放」 | 原为双向「相差 ≤ 1 MB」，18.0 实测释放比清单多 145.592 MB（小文件占满磁盘分配单元，属正常）而误停；改为单向判定。作者已于 18.0 回执按实测值登记 |
| 2026-12-06 | 18.3a ①「V17 公开语料」输出规则 | 原规则只收含 ≥ 2 个汉字的字符串，导致 67 个 `person.span`（纯日期，V17 已公开）被误判为未公开而退出 6；改为 `.json` 中的字符串值全部收录，JS / HTML 仍只收含汉字的。隐私核对本身不放宽：每段仍须逐字是 V17 已公开字符串的子串 |
| 2026-12-06 | 18.1b 阈值表口径；18.3b 改动文件 | 18.3b 预检发现：不含 `node_modules` 的实时增量已 772 MB，主因是每段快照都重复打包约 170 MB 的冻结 V17 验收材料。改为：①增量上限按「过 Gate 滚动清理后」口径在 Gate 判定，单段只报告并设 1.2 GB 安全线；② V18 快照只打包 `交付/V18_*`。红线数值不变 |
| 2026-12-06 | 18.1a ①④「C 盘差值」；阈值表 | 18.4 三轮实测整机 C 盘剩余依次 −2,342 MB、−717 MB、+283 MB，同期有其他应用写盘，且守卫对变化取了绝对值。整机读数无法归因到本项目，改为：① 断言环境变量仍指 D 盘；② 只量本项目工具会写的 C 盘缓存目录，单向计增长，上限 50 MB 不变；③ 原 C 盘 Temp 按工具名特征扫描新条目；整机差值只报告。数值不放宽 |
| 2026-12-06 | 新增「Gate 18 返工 R1」；Gate 18 美术项 | 作者否决首轮美术 PASS（样张「被框死、没有美感」），选定「真藏品 + 实拍质感 + 立体渲染」：版画改用博物馆公有领域馆藏，纸布改用 CC0 实拍质感，票证改用 Blender 立体渲染，字体出三套对比样张由作者选定。¥0、不上传，红线与 §4.7 数值不变；本卷素材体积卷级上限由 1.5 MB 调为 3.5 MB，仍在 §5.3 `public/v18/` 一栏内 |
| 2026-12-06 | 18.3b-r1「接入」 | 作者选定丙套 + Fraunces，登记各角色字族；字族上限随 A1 §4.7 改为 6（第 6 个只收拉丁），体积上限不变 |
| 2026-12-06 | 18.4-r1a 版画 | 作者改定：48 件全部入候选库，不再每组勾 2 件；各卷按场景从库里选，选中才上站并计入当卷体积；本段只为 Gate 18 挂墙预览上站 8 件（Antigravity 推荐，作者可换） |
| 2026-12-06 | 18.4-r1a 处理 | 作者认可：可去灰边、翻拍黑边与馆方标尺，可截画面局部；截局部须标「（局部）」并登记裁切框 |
| 2026-12-06 | 18.4-r1a「未改原作」 | 勘误：原口径「缩回原尺寸再比」会把缩放带来的细线模糊计为色差，细线铜版画无损仅缩放也达 ΔE 6–7；改为与同尺寸无损参考图比较，并加全图均值 ΔE ≤ 1 检查调色 |
