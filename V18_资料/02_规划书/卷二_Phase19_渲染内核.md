# 《立体手记》V18 规划书 · 卷二 · Phase 19 渲染内核

> **上位文件**：`交付/V18_总控与双AI自动化协作总宪法_A1.md`（下称「宪法」）。本卷与宪法冲突时以宪法为准；本卷只在宪法未规定处给出数值（§0.1 第 3 级）。
> **撰写**：Claude（全卷，§6.2）｜**日期**：2026-12-06｜**代码基线**：`origin/codex/v18-realms` `10c7e344`（卷一结项）｜**状态**：作者已批准（2026-12-06）→ Codex 原样推送到 `antigravity/redesign` 的 `交付/V18_规划书/卷二_Phase19_渲染内核.md`（§6.1）。
> **本卷引用条款**：§0.3（INV-01、INV-06）、§1.6、§1.7、§1.8、§2.1–§2.9、§4.6、§4.7、§4.8、§5.1、§5.3、§5.4、§6.2（含 2026-12-06 补充）、§6.3–§6.12、S-1.5、S-1.7、U-1、U-2、U-3、U-4。
> **本卷不重述宪法数值**：凡写「按 §x.y」处，以宪法原文为准；本卷新出现的数值均为卷级规定，在首次出现处标「卷级」。
> **必读**：所有参与本卷的 AI 开工前先读 `交付/V18_审美与决策备忘.md`（§6.2 补充）。

---

## 给作者的一页说明（白话版）

**卷二盖的是整座房子的「电路和骨架」，外加你第一眼看到的门面。** 做完以后：

1. **一块画布走遍三境**：全站只用一块 3D 画布。从一个房间走到另一个房间时，先推镜头，把当前画面定格成一张静图盖住，后台把旧房间彻底清空、换上新房间，再把静图淡掉。手机不会因为越走越卡而崩溃。这一卷先拿 V17 的书桌和微缩屋当两个临时房间来练。
2. **看设备给画质**：打开网站的 0.2 秒内测一下设备，分成电影、轻盈、纯读三档；用着卡了自动降一档。什么都不动的时候画面一帧都不画，不耗电、不发烫。
3. **配色会跟着场景走**：卷一定下的六套配色（群青、石绿、胭脂、黛青、缃色、米棕）这一卷真正接进网站。换场景时网页颜色和 3D 墙面一起慢慢变过去。
4. **第一眼的门面**：打开网站不到半秒，先出现一张 Blender 渲染的书房角落：胡桃木桌、墙上挂两幅卷一选的版画、桌上散着藏书票和票根，叠上得意黑的标题。3D 加载好后无缝替换。这张图有七个时段的版本，早晚光线不同。正式书房在卷三建好后再换。
5. **弱设备和出错时也好看**：看不了 3D 的设备看到的是一页排得很讲究的「纸本杂志」，不是一个报错框。断网、模型没加载、画面崩了，每种情况都有一句人话和一个能点的按钮。
6. **先验证尺子再量东西**：卷一两次返工都因为「尺子本身不准」。这一卷每个新指标正式算数前，都先拿一个好样本、一个坏样本试一遍，证明它量得准。

**和最初计划相比，多了什么**：19.0 的「测法自证」与体积重算（作者已选方案丙：总上限加到 63.5 MB，卷一素材单列 3.5 MB）；配色系统接入；首屏海报改用卷一成果做的临时书房角落（不再用 V17 旧书桌）；首屏出来后加一次你看样的停顿；纯读档和出错页按审美标准做；Claude 出两轮网页原型给 Codex 照着做。

**你需要亲手做的事**：

| 什么时候 | 做什么 |
|---|---|
| 现在 | 读完本卷，回复「批准卷二」（连同 0.2 的宪法勘误） |
| 开工前 | 看 Claude 的两轮网页原型（在浏览器里直接打开），回复「可以」或提意见；之后整卷交给 Orca 自动跑 |
| 19.3b 结束 | 看首屏七时段样张（和反重力一起），回复「继续」或提意见 |
| Gate 19 | 用 iPhone 按清单测 30 分钟以内；手机 4G 和家里宽带各打开一次；看简报签认 |

**大约要跑**：Codex 8 段（19.0 + 7 个小阶段），切换 1 次模型；中间只停 1 次等你（19.3b 首屏看样），最后 Gate 19。每个看得见的阶段做完，Orca 里的 Claude 会先替你做一次审美复核，有问题先让 Codex 改，再给你看。

---

## 第 0 节 · 卷二总览

### 0.1 阶段表

按 S-1.7 把 19.1、19.3、19.4 各拆为 a / b 两段；模型沿用 §6.5 原行。「停」列中的 ⏸️ 为模型切换停顿，「看样」与「定」为本卷新增的作者停顿（0.2 勘误）。

| 段 | 内容 | 模型 / 强度 | 完成后动作 | 返工升档 | 快照名 | 新建 / 改动 |
|---|---|---|---|---|---|---|
| 19.0 | 开工前检查（§5.2）+ 推送本卷 + `v18_perf_gate.py` 与 G1 测法自证 + `site/dist` 分账实测与重算 | `gpt-6.2-sol / medium` | 连跑 | `sol / high` | `V18_19.0_preflight` | 4 / 2 |
| 19.1a | `realm-host.mjs` 状态机与意图分派、`resource-ledger.mjs`（含 `SharedLedger`）、串行队列与 generation 作废 | `gpt-6.2-astra / high` | 连跑 | 保持 | `V18_19.1a_host-ledger` | 6 / 1 |
| 19.1b | 定格覆盖层与 `handoff()`、两个临时境、色谱库与配色过渡、G2 测法自证 | `gpt-6.2-astra / high` | 连跑；完成后 Claude 审美复核（0.5） | 保持 | `V18_19.1b_handoff` | 7 / 4 |
| 19.2 | `tier-probe.mjs` 三档 + 运行时降档 + `scheduler.mjs` 0 fps + 画质三选一 + KTX2 评估 + G3 / G4 测法自证 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 | `V18_19.2_tier-scheduler` | 5 / 4 |
| 19.3a | 首屏骨架：静态 DOM 入口、Poster 管线、分包与预取、`vendor-motion` 按需、`v18-routes.mjs`、首屏字体预加载、分享预览 | `gpt-6.2-sol / high` | 连跑 | `astra / high` | `V18_19.3a_first-screen` | 5 / 5 |
| 19.3b | 临时书房角落 Poster（Blender，7 时段 × 2 视口）+ 首屏文字层（按原型 R1）+ 分享图 | `gpt-6.2-sol / high` | Claude 审美复核（0.5）→ **看样：作者 + Antigravity** | `astra / high` | `V18_19.3b_poster` | 2 / 4 |
| 19.4a | `v18_gate_check.py` 补齐 G1–G5、5 类故障注入、30 轮压测工装、`?debug=hud` | `gpt-6.2-sol / high` | 连跑 | `astra / high` | `V18_19.4a_gate-rig` | 4 / 4 |
| 19.4b | 纯读档 `#/magazine` 双视图 + 5 类故障与空态 DOM 页（按原型 R2）+ 作者实机清单 | `gpt-6.2-sol / high` | Claude 审美复核（0.5）→ **Gate 19 停机** | `astra / high` | `V18_19.4b_read-mode` | 6 / 4 |

「新建 / 改动」按卷一 0.3.6 计数口径；生成物（Poster、分享图、验收截图、`metrics.json`、快照）不计。

**Claude 原型两轮（§6.2 补充，每卷上限 2 轮）**：

| 轮 | 内容 | 何时交 | 放哪 | 给谁用 |
|---|---|---|---|---|
| R1 | 「首屏与切境」：Poster → 3D 淡入；标题 / 副题 / DOM 入口在 Poster 上的排版（七时段各取配色）；切境 APPROACH → FREEZE → 等待线 → REVEAL 的节奏与配色过渡；`reduced-motion` 版 | 卷二开工前出，作者回「可以」后才启动 Orca | 作者桌面 `V18_资料/原型/卷二/R1_首屏与切境.html` → Codex 原样复制到 `交付/V18_原型/卷二/` | 19.1b（转场与配色过渡）、19.3b（首屏文字层） |
| R2 | 「纸本杂志与出错页」：`#/magazine` 双视图排版；5 类故障与空态页；纯读档顶部轻提示 | 与 R1 同时出、同时看 | 同上 `R2_纸本杂志与出错页.html` | 19.4b |

原型是参考件，不进 `site/`；原型里定下的数值已写进本卷对应段 ①，Codex 以本卷为准，原型用于看动态手感和整体观感。两者不一致时回报，不自行取舍。

### 0.2 本卷随附的宪法勘误（作者批准本卷即同时批准）

| 位置 | 原文 | 改为 | 原因 |
|---|---|---|---|
| §6.5 新增 19.0 行 | 无 | 19.0 开工前检查 + G1 测法自证 + `site/dist` 分账实测，`sol / medium`，停：作者定分账 | 卷一教训：测法先自证（备忘 P-1）；体积先算账（备忘 P-8） |
| §6.5 19.3 行 | 「先用 V17 书桌渲染临时 Poster 验证 G1」 | 「先用卷一素材在 Blender 摆临时书房角落做 Poster 验证 G1」；19.3 拆 a / b，b 段完成后作者看样 | 作者 2026-12-06 决定（备忘 D-12） |
| §1.6 第 1 段 | 宿主持有「调度器、时段与导航状态」 | 「调度器、时段、**当前配色**与导航状态」 | §4.8 色谱库的代码落地由本卷指定 |
| §5.3 分账表 `public/v18/` 行 | 8 MB 含三境 GLB + 色图 + 本地 AIGC | 新增一行「`public/v18/curated/` 卷一馆藏版画、实拍纸布贴图、立体票证 3.5 MB」，原行注明不含 `curated/`；`site/dist` 总上限 60 → 63.5 MB（§5.3 与 §6.4 第 3 步、§6.5 27.1 行同步） | 卷一素材已占 3.47 MB，原行余量按 §2.5「境全量包」估算装不下三境；作者 2026-12-06 选方案丙（卷级记录） |

### 0.3 公共约定（全部小阶段适用）

沿用卷一 0.3 全部公共约定（D 盘环境、受保护文件守卫、快照、接力卡、进度看板、计数口径），另加四条：

1. **测法自证（卷级，备忘 P-1）**：本卷每个新指标第一次生效前，先跑「好样本 × 2 次 + 坏样本 × 1 次」：好样本两次都 PASS 且读数差 ≤ 阈值的 10%，坏样本必须 FAIL。结果写进该段回执的 `calibration` 表（指标｜好样本读数 ×2｜坏样本读数｜判定）。坏样本没 FAIL，说明尺子不灵，先修尺子，不得继续施工。
2. **计时类指标取中位数（卷级）**：G1 各项与切境耗时每个档案跑 5 次取中位数判定，同时报告最小与最大值；单次超限不判 FAIL，但最大值超阈值 50% 以上要在回执里解释原因。
3. **看得见的东西都出样张（备忘 P-2）**：凡改动访客看得见的画面，回执附 1440 与 390 两个视口截图；切境转场另附逐帧序列（每 40 ms 一帧，拼成一张长图）。
4. **配色取值以 `palettes.v1.json` 为唯一来源**：CSS 变量与 3D 材质颜色都从它读，代码里不得出现第二份硬编码色值（时段底色 `gallery-clock` 沿用 §0.4 七时段锚点，不在此列）。

### 0.4 Orca 试点（视作者批准修订 A2 而定）

- A2 获批：本卷由 Orca 协调者按 A2 第 6.13 节自动推进；两轮原型在启动 Orca 之前由作者会话中的 Claude 交齐、作者看过；Orca 运行中只有 19.3b 看样（H-4）与 Gate 19（H-1）两处停给作者。19.1b、19.3b、19.4b 完成后由协调者开 Claude 工人做审美复核（0.5）。
- A2 未获批：沿用作者转接力卡，流程不变。
- 两种方式下，阶段内容、模型与停顿点都按本卷 0.1，不因传话方式而变。A2 未获批时，审美复核改由作者把样张转给会话中的 Claude。

### 0.5 Claude 审美复核（卷级，§6.2 补充）

| 项 | 规定 |
|---|---|
| 何时 | 19.1b、19.3b、19.4b 各一次，在该段机测全部通过之后、交给作者或进入下一段之前；另加 19.2 后一次只读「找茬复核」（见下方「找茬复核」） |
| 谁 | Orca 里的 Claude 工人（A2 第 6.13.6 节）；开工先读 `交付/V18_审美与决策备忘.md` 与本卷对应段 ①② |
| 看什么 | 只看该段回执附的截图与逐帧长图（0.3 第 3 条），不读代码、不跑构建（省额度） |
| 产出 | `交付/V18_接力/<段号>_claude-review.md`：判定 PASS / 需修改；需修改时逐条写「哪张图、哪里、改成什么」，可直接交 Codex 执行；备忘里没有依据的口味判断写成 `question` 交作者，不自行定；末尾必须有一行「本段最该记住的一条」，协调者记入进度看板「本卷教训」栏 |
| 需修改之后 | 协调者开同一模型的 Codex 工人按复核单返工 1 次（§6.9 第 1 级），返工后 Claude 复看 1 次；仍不 PASS 则停机交作者（H-2） |
| 额度 | 每卷最多 4 次复核（含找茬复核）+ 4 次复看；审美复核只看截图 |

**找茬复核（作者 2026-12-06 追加）**：19.2 完成并核对通过后、暂停切换到 `sol / high` 之前，协调者再开一个 Claude 工人（只读，不改任何文件），复核 19.1a 到 19.2 的提交差异，只查逻辑与性能：资源台账泄漏、串行队列死锁或竞态、调度器在低档设备上的行为、与本卷正文不一致处。产出 `交付/V18_接力/19.2_claude-audit.md`，按「高 / 中 / 低」列清单并给文件与行号。有「高」才开一次同模型 Codex 返工，返工后 Claude 复看 1 次，仍有「高」则按 H-2 停机。该次复核不算一个小阶段，不计入 H-7 的 6 段上限。

**互补小结（作者 2026-12-06 追加）**：协调者每次停机回复里，在接力卡前写三行：① 本段复核单问题的新增 / 已解决 / 重复出现各几条；② 本段返工次数，与上次复核相比更少、持平或更多；③ 本段教训一条。没有复核的段落写「本段无复核」。

---

## 19.0 开工前检查、G1 测法自证与体积重算

**模型**：`gpt-6.2-sol / medium`　**引用宪法条款**：§2.1、§5.1、§5.2、§5.3、§6.4、S-1.7
**改动文件**：
- `tools/v18_perf_gate.py`（新建；§2.1 指定路径；Playwright Chromium + CDP 节流，三档案 NET-A / NET-M / NET-S）
- `tools/v18_calibration/g1_fixtures.py`（新建；G1 坏样本注入：Poster 延迟、主线程长任务、入口静态引入 three）
- `tools/v18_calibration/README.md`（新建；本卷测法自证的统一说明与运行命令）
- `交付/V18_规划书/卷二_Phase19_渲染内核.md`（新建；原样推送本卷）
- `tools/v18_disk_budget.py`（现有；增加 `--dist-ledger`：按 §5.3 分账表逐行实测 `site/dist`）
- `tools/v18_gate_check.py`（现有；登记 `calibration` 结果读取，缺表即 FAIL）

#### ① 精确参数表

| 项 | 值 |
|---|---|
| 开工检查 | 按 §5.2 与卷一 18.0 同口径：工作副本干净、HEAD = `10c7e344` 或其后继、受保护文件 160/160、C / D 盘余量、Edge 回归 14/14 |
| G1 好样本 | 当前 V17 首屏（`#/`），每档案 5 次，取中位数（0.3 第 2 条）；本段只**记录**读数作为 V17 基线，不判 G1 通过与否（V18 首屏 19.3 才建） |
| G1 坏样本 ①（卷级） | CDP 拦截 Poster 请求延迟 1500 ms → NET-A「Poster 可见」读数必须 ≥ 1500 ms 并判 FAIL |
| G1 坏样本 ②（卷级） | 首屏注入 1 段 300 ms 同步忙循环 → 长任务计数比好样本多 ≥ 1，NET-A「长任务」若超限判 FAIL；读数必须反映这次注入 |
| G1 坏样本 ③（卷级） | 构建一个入口静态 `import 'three'` 的变体 → §2.1 构建检查（Vite manifest）判 FAIL |
| 分账实测 | `site/dist` 按 §5.3 七行逐项实测（字节 + 占上限百分比）；`public/v18/` 一行再细分 `curated/`、`aigc/`、其他 |
| 三境需求估算 | 用 V17 现有 GLB（`site/src/scene/assets/*.glb`）与 §2.5「境全量包」上限，估三境 GLB + 色图（桌面 + 移动）需要的字节区间；写明估算方法 |

**体积分账（作者 2026-12-06 已选方案丙，随本卷勘误生效）**：`public/v18/curated/` 单列 3.5 MB，`public/v18/` 三境一行 8 MB 不含 `curated/`，`site/dist` 总上限 63.5 MB。19.0 按新分账表实测，并用 V17 现有 GLB 校准「三境需求估算」，写进回执，供卷三起各境预算参考。

#### ② 负面禁区
- 坏样本没有 FAIL 却继续往下做；把好样本单次读数当结论。
- 为了让 V17 基线「好看」改动 V17 代码或节流参数。
- 分账实测只报总数、不分行。
- 测量脚本、缓存、浏览器配置写到 C 盘（§5.1）。

#### ③ 状态与停顿
- 本段无界面，完成后连跑 19.1a。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| G1 三个坏样本 | 全部 FAIL | `python tools/v18_perf_gate.py --calibrate g1` |
| G1 好样本两次读数差 | 每项 ≤ 该项阈值的 10% | 同上 |
| 分账实测 | 七行全有读数；`public/v18/` 细分三项 | `python tools/v18_disk_budget.py --dist-ledger` |
| 受保护文件 / Edge 回归 | 160/160、14/14 | 沿用 |

#### ⑤ Style Frame
- 不适用（无画面）。

#### ⑥ 执行与收尾
- 快照 `V18_19.0_preflight`；回执附 `calibration` 表、V17 首屏 G1 基线、分账实测表、三境需求估算；连跑 19.1a。

---

## 19.1a 境宿主状态机、资源账本与串行队列

**模型**：`gpt-6.2-astra / high`　**引用宪法条款**：§1.6、§1.7、§2.2、S-1.7
**改动文件**：
- `site/src/realms/host/realm-host.mjs`（新建；§1.6 状态机全部状态与转移、`request()` / `dispatch()` / `handoff()` 骨架，`handoff()` 的定格与挂载在 19.1b 接实）
- `site/src/realms/host/resource-ledger.mjs`（新建；`ResourceLedger` 与 `SharedLedger`，§2.2 伪代码）
- `site/src/realms/host/serial-queue.mjs`（新建；同一时刻 1 个 GPU 交接，锁在 `finally` 释放）
- `site/src/realms/host/intents.mjs`（新建；`Intent` 结构、§1.6 意图分派表、`Superseded` 与 `withTimeout`（`document.hidden` 期间暂停计时））
- `site/src/realms/host/host.test.mjs`（新建；`node --test`，不需要浏览器）
- `site/src/realms/host/README.md`（新建；给后续各卷的接入说明：`RealmModule` 接口、账本用法、禁止事项）
- `site/package.json`（现有；新增 `"test:realms": "node --test \"src/realms/**/*.test.mjs\""`）

#### ① 精确参数表

| 项 | 值 |
|---|---|
| 状态集合 | 按 §1.6 状态图，一个不少；非法转移抛 `IllegalTransition` 并记录（`?debug=1` 可读） |
| 意图分派 | 按 §1.6 意图分派表六行，顺序不可调换 |
| 超时 | 按 §1.6 时序表「超时判 FAILED」：桌面 / 移动两值；`document.hidden` 期间暂停 |
| 账本 kind | `geometry`、`material`、`texture`、`imageBitmap`、`objectURL`、`listener`、`renderTarget`、`still`（卷级；新 kind 须在 README 登记） |
| `SharedLedger` 释放时点 | 按 §2.5 说明：引用计数归零后延迟到下一次 REVEAL 完成 |
| `generation` | 每次 `request()` 自增；旧 job 在每个 `await` 后 `check()` |

#### ② 负面禁区
- 在本段创建 `WebGLRenderer` 以外的任何 GPU 对象之前不经过账本。
- React 组件直接调用境的方法（只能 `host.request(intent)`，§1.6）。
- 用 `setTimeout` 链代替状态机；吞掉 `IllegalTransition`。
- `dispose()` 非幂等；工厂半途失败不 drain 自身账本（§2.2）。

#### ③ 状态机与打断
- 单元测试覆盖：① 连续 5 次 `request()` 只交付最后一次；② 切境中途 `AbortError`、`TimeoutError`、`Superseded` 三种异常的落点（后两者按 §2.2 伪代码 catch 分支）；③ `READ_ONLY` 下任何意图都走 `openDomRoute`；④ `global` 意图进入 `HIDDEN` 并在关闭后回 `LIVE_IDLE`；⑤ 非法转移被拒。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| 单元测试 | 全部通过，覆盖 ③ 五组 | `npm run test:realms` |
| 状态转移覆盖 | §1.6 状态图每条边至少被 1 个测试走到 | 测试内统计，回执列表 |
| 受保护文件 / Edge 回归 | 160/160、14/14 | 沿用 |

#### ⑤ Style Frame
- 不适用。

#### ⑥ 执行与收尾
- 快照 `V18_19.1a_host-ledger`；连跑 19.1b。

---

## 19.1b 定格覆盖层、串行切境、两个临时境与配色系统

**模型**：`gpt-6.2-astra / high`　**引用宪法条款**：§1.6、§1.7、§2.2、§4.6、§4.8、S-1.5
**改动文件**：
- `site/src/realms/host/freeze-cover.mjs`（新建；`captureStill()`、覆盖层 DOM、等待线、REVEAL 淡出）
- `site/src/realms/temp/v17-desk.realm.mjs`（新建；临时境 `study`：包装 V17 书桌资产）
- `site/src/realms/temp/v17-room.realm.mjs`（新建；临时境 `conservatory` 与 `archive`：同一份 V17 微缩屋资产，两个机位、两套配色）
- `site/src/theme/palettes.v1.json`（新建；§4.8 色谱库，初值见下表）
- `site/src/theme/palette-runtime.mjs`（新建；读色谱库 → CSS 变量 + 3D 材质颜色，OKLCH 插值过渡）
- `site/src/theme/palettes.test.mjs`（新建；结构校验 + 每套 `paper` / `ink` 对比度）
- `tools/v18_calibration/g2_leak_fixture.mjs`（新建；故意漏释放 1 张贴图的坏样本境）
- `tools/v18_calibration/README.md`（本卷 19.0 新建；补 G2 一节）
- `site/src/realms/host/realm-host.mjs`（本卷 19.1a 新建；接实 `handoff()`）
- `site/src/main.jsx`（现有；`history.scrollRestoration = 'manual'` 最早执行（§1.7）、挂载宿主、`?v18=1` 开关）
- `site/src/App.jsx`（现有；`?v18=1` 时 React 层只经 `host.request()` 发意图；不带参数时 V17 行为一字不变）

#### ① 精确参数表

**转场节奏**（在 §1.6 允许范围内取定，卷级；R1 原型据此制作）：

| 段 | 桌面 | 移动 | `reduced-motion` |
|---|---|---|---|
| APPROACH | 650 ms，ease 按 §1.6 | 550 ms | 0 ms（卷级） |
| FREEZE | 按 §1.6 | 按 §1.6 | 同左 |
| 等待线 | 400 ms 后出现；1 px，颜色 = 目标配色 `ink` 40% 不透明；0 → 70% 宽 1800 ms `ease-out`，70% → 92% 再用 6000 ms 线性，REVEAL 开始时 120 ms 补满到 100% 后随覆盖层淡出 | 同左 | 静态文字「正在走过去…」（§1.6），字体朱雀仿宋，颜色同左（卷级） |
| REVEAL | 160 ms | 160 ms | 0 ms |
| 配色过渡 | 从 APPROACH 开始到 REVEAL 结束，CSS 变量与 3D 材质颜色在 OKLCH 空间线性插值；FREEZE–FETCH 期间覆盖层上的定格保持旧配色，网页 UI 已在过渡中 | 同左 | 直接切换 |

**色谱库初值**（`palettes.v1.json`；卷级初值，各境 Style Frame 阶段由 Antigravity 定稿；增改只需作者同意，§4.8）：

| `id` | `dominant` | `support` | `accent` | `paper` | `ink` | `night.dominant` | `night.accent` | `night.paper` | `night.ink` |
|---|---|---|---|---|---|---|---|---|---|
| `qunqing` 群青 | `#34488c` | `#e6dfd0` | `#b8412f`（朱砂） | `#efe8da` | `#1f2433` | `#1c274f` | `#c9573f` | `#24252e` | `#e6e0d2` |
| `shilv` 石绿 | `#5b8a76` | `#e5e0d1` | `#d9a23a`（藤黄） | `#f1ecdf` | `#22302a` | `#2a4037` | `#d09a32` | `#212827` | `#e3e0d3` |
| `yanzhi` 胭脂 | `#8c2e3a` | `#ece2d8` | `#2f6f8f`（石青） | `#f3ebe3` | `#2b1c1e` | `#4b1a22` | `#4f93b2` | `#282023` | `#ecdfd9` |
| `daiqing` 黛青 | `#3d4b54` | `#d8d2c6` | `#a3552f`（赭石） | `#ebe6dc` | `#1d2328` | `#1f292f` | `#b9673d` | `#1e2326` | `#dcd7cc` |
| `xiangse` 缃色 | `#e3cf96` | `#f3ead6` | `#2f3e5c`（黛蓝） | `#f7f1e3` | `#2a2620` | `#5e4f30` | `#8ea2c6` | `#28241e` | `#efe6d0` |
| `mizong` 米棕 | `#e8e2d7` | `#d8ccb8` | `#6b4a32` | `#f3eee5` | `#2e241c` | `#201711` | `#b08d57` | `#29211b` | `#e8e0d2` |

`support` 的夜间值取 `night.dominant` 与 `night.paper` 的 OKLCH 中点（卷级），不单列。七时段中 `dusk`、`night`、`late_night`、`predawn` 用 `night` 一组，其余用日间一组；时段之间按 §0.4 锚点渐变。

**临时境**：

| 境 id | 资产 | 默认配色（§4.8 界面默认搭配） | 接配色的材质（卷级） | 机位 |
|---|---|---|---|---|
| `study` | V17 书桌（`site/src/desk/` 现有资产与 `home-scene.js` 的场景构建部分） | 白天 `xiangse`，傍晚起 `qunqing` | 背景幕（V17 cyclorama）→ `dominant` | 沿用 V17 桌面 / 竖屏机位 |
| `conservatory` | V17 微缩屋 `room-c2.glb` | `xiangse`（花房墙面不用绿，§4.8） | 墙面材质 → `dominant` | 微缩屋正面 |
| `archive` | 同一份 `room-c2.glb` | `daiqing` | 墙面材质 → `dominant` | 微缩屋俯视 |

V17 模块若自行创建 `WebGLRenderer`，临时境适配器只取其场景构建部分，或直接加载 GLB 自建场景；**不得改动 V17 模块文件**（§5.3「V17 继承，冻结」）。`archive` 与 `conservatory` 共用同一份字节，正好用来验证「同一资产重复挂载后账本仍归零」。

#### ② 负面禁区
- 第二个 `WebGLRenderer` / 第二个 WebGL 上下文 / `preserveDrawingBuffer: true` / `toBlob`（§2.2）。
- 覆盖层还没可见就开始释放旧境；REVEAL 后定格 canvas 不归零。
- 配色在 FREEZE 瞬间跳变；任何代码里出现 `palettes.v1.json` 以外的硬编码配色值（0.3 第 4 条）。
- 等待线出现百分比数字、转圈图标或进度文字（§1.6）。
- 不带 `?v18=1` 时 V17 任何行为发生变化（Edge 回归必须 14/14）。

#### ③ 状态机与打断
- 按 §1.7 界面五态与回焦规则；切境中途连点另一境：覆盖层保持，只交付最后一次意图（§1.6 串行化）。
- `reduced-motion`：APPROACH / REVEAL 为 0，配色直接切换，等待线换静态文字。
- 失败（超时、404）：清理已分配资源 → `READ_ONLY` → DOM 路径（本段先用 V17 现有页面，19.4b 换成正式纯读页）。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| G2 测法自证 | 好样本（临时境往返 10 次）× 2 次全 PASS；`g2_leak_fixture` 判 FAIL | `python tools/v18_perf_gate.py --calibrate g2` |
| G2 释放验收 | §2.2「释放验收」表五项，三个临时境 `study → conservatory → archive → study` 往返 10 轮 | `window.__v18Debug` + Playwright |
| 切境耗时 | §1.6 RELEASE + FETCH + MOUNT 总耗时，桌面 / 移动档案各 5 次取中位数 | 同上 |
| 回焦与回滚动 | §1.7 规则 1 断言 `scrollY` 差 0、`activeElement` 正确 | Playwright |
| 色谱库 | 结构校验通过；每套日夜两组 `paper` / `ink` 对比度 ≥ WCAG 2.2 AA（§4.8） | `npm run test:realms` |
| 转场逐帧 | 附长图（0.3 第 3 条）：配色过渡无跳变；覆盖层可见前旧境未释放 | 截图序列 |
| Edge 回归（不带 `?v18=1`） | 14/14 | 沿用 |

#### ⑤ Style Frame
- 不新建场景，不需要 Antigravity 概念图；转场观感以原型 R1 为准。

#### ⑥ 执行与收尾
- 快照 `V18_19.1b_handoff`；Claude 审美复核（0.5，看转场逐帧长图与配色过渡）PASS 后连跑 19.2。

---

## 19.2 三档自检、运行时降档、0 fps 调度器与 KTX2 评估

**模型**：`gpt-6.2-astra / high`　**引用宪法条款**：§2.3、§2.4、§2.5、§2.9、U-3
**改动文件**：
- `site/src/realms/host/tier-probe.mjs`（新建；§2.4 伪代码）
- `site/src/realms/host/scheduler.mjs`（新建；§2.3 活动原因集合，包装现有 `site/src/scene/demand-frames.js`，不改原文件）
- `site/src/realms/host/scheduler.test.mjs`（新建）
- `tools/v18_calibration/g34_fixtures.mjs`（新建；G3 / G4 坏样本）
- `tools/v18_ktx2_eval.py`（新建；KTX2 评估，产出报告）
- `site/src/realms/host/realm-host.mjs`（本卷前段新建；`PROBE` 状态接 `probeTier()`、帧时间窗口与降档、`v18:gpu-init-pending`）
- `site/src/lighting/LightingControl.jsx`（现有；新增「画质」三选一，写 `v18:tier:1`，§2.4）
- `site/src/main.jsx`（现有；GPU 初始化标记写入与首帧后删除，§2.7「失败保护」）
- `tools/v18_calibration/README.md`（本卷前段新建；补 G3 / G4 一节）

#### ① 精确参数表

| 项 | 值 |
|---|---|
| 自检、降档、档位定义 | 全部按 §2.4（含 `?grade=` 调试强制、`lite` 子档、P95 窗口规则） |
| 调度原因与 0 fps 判定 | 全部按 §2.3 |
| 「画质」三选一文案（卷级） | 「电影」「轻盈」「纸本」；字体朱雀仿宋；当前项用当前配色 `accent` 下划线 2 px，不用色块按钮 |
| 档位上限 | 按 §2.9 设备与浏览器表 |
| G3 坏样本（卷级） | 注册一个永不结束的 `ambient` 原因 → 无输入 20 s 后 10 s 窗口 rAF 回调数必须 > 10 并判 FAIL |
| G4 坏样本（卷级） | `?grade=cinema` + CPU 6× 降速 + 每帧注入 30 ms 工作 → 必须在 2 个窗口内降一级；好样本（无注入）2 次都不降档 |
| KTX2 评估对象 | 卷一 24 张实拍纸布贴图（`site/public/v18/curated/textures/`）+ V17 现有色图；格式 UASTC（法线）与 ETC1S（颜色） |
| KTX2 评估项 | 线上字节差、GPU 显存差（按 §2.5 公式，分 ASTC / BC7 / ETC2 三类 GPU）、transcoder wasm 字节、NET-M 档案下首次转码耗时、**200% 局部观感**（纸纤维与帘纹是否出现块状或糊化，并排截图）（卷级） |
| KTX2 采用条件 | 按 §2.5「贴图格式决策」；另加卷级一条：200% 局部观感出现可见块状即不采用（备忘 T-6：材质要看起来像它本来的样子） |

#### ② 负面禁区
- 用 rAF 间隔代替单帧工作时间判降档（§2.4）；同一会话自动升档。
- 降档时整页重载或闪白；降档后不保留当前机位与界面状态。
- KTX2 transcoder 进入首屏包；只报省了多少字节、不报观感。
- 改动 `demand-frames.js`、`scene-quality.js` 等 V17 文件（只包装）。

#### ③ 状态机与打断
- 降档：在下一次 `LIVE_IDLE` 时生效，不打断进行中的补间；降到 `read` 时按 §1.6 `READ_ONLY` 路径，焦点落到纯读页标题。
- 访客手动选「纸本」：同上；选回「电影」「轻盈」：经 `READ_ONLY → LOADING` 重建（§1.6）。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| G3 / G4 测法自证 | 坏样本 FAIL，好样本 2 次 PASS | `python tools/v18_perf_gate.py --calibrate g3,g4` |
| G3 | §2.3 全部判定项，三个临时境各测 | Playwright rAF 计数 |
| G4 | `PROBE` ≤ 200 ms（§2.4）；四档 `?grade=` 强制各进一次，§2.4 档位表各项生效 | Playwright + `__v18Debug` |
| KTX2 报告 | 完整填写 ① 评估项，结论「采用 / 不采用」及理由；U-3 关闭 | `python tools/v18_ktx2_eval.py` → `交付/V18_视觉验收/19.2/ktx2-eval.md` |
| 单元测试 / 受保护文件 / Edge 回归 | 全过 / 160/160 / 14/14 | 沿用 |

#### ⑤ Style Frame
- 不适用；「画质」三选一截图附回执（1440 与 390）。

#### ⑥ 执行与收尾
- 快照 `V18_19.2_tier-scheduler`；输出 §6.6 ⏸️ 模板，切 `gpt-6.2-sol / high` 进入 19.3a。

---

## 19.3a 首屏骨架：静态入口、Poster 管线、分包与旧深链

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§1.6、§1.7、§2.1、§2.8、§4.7、U-4
**改动文件**：
- `site/src/realms/host/poster.mjs`（新建；按当前时段 × 视口档选 Poster、`img.decode()`、3D 首帧后淡出）
- `site/src/realms/v18-routes.mjs`（新建；规范路由、V17 旧深链（含无斜杠写法）→ 意图映射，§1.7 `routes`）
- `site/src/realms/v18-routes.test.mjs`（新建）
- `tools/v18_poster_build.py`（新建；Blender 输出 PNG → 两档 WebP、体积检查、清单 `posters.v1.json`）
- `site/src/realms/first-screen.css`（新建；首屏文字层与 DOM 入口样式，19.3b 按原型 R1 填值）
- `site/index.html`（现有；静态 `<nav data-focus-key="study-objects">`、内联时段底色与当前配色变量、首屏字体 `preload`、`<title>` / description / Open Graph（§2.8））
- `site/vite.config.js`（现有；分包：`vendor-three-*` 与 `vendor-motion` 移出入口；入口静态 import 图检查，§2.1「构建检查」）
- `site/src/main.jsx`（现有；React 接管同一 DOM 节点，不重建）
- `site/src/App.jsx`（现有；`motion` 改为按需 `import()`）
- `site/package.json`（现有；`test:realms` 已含新测试，无需改则不改）

#### ① 精确参数表

| 项 | 值 |
|---|---|
| 首屏时序与传输预算 | 全部按 §2.1（0–300 ms / 300–1200 ms 规则、预取条件、各项字节上限） |
| Poster 规格 | 当前时段 × `1440w` / `780w` 两档；字节按 §2.1 与 §5.3 Poster 一行 |
| 字体首屏 | 按 §4.7 与 U-4：只 `preload` 得意黑首屏标题子集与 Fraunces 眉题子集；`font-display: swap`；回退字体用 `size-adjust` / `ascent-override` 调到与正式字体同宽同高（卷级：替换前后标题行宽差 ≤ 2%），保证 CLS 按 §2.1 |
| 配色变量 | 内联脚本在首绘前按时段写入当前配色的 CSS 变量（读 `palettes.v1.json` 的构建期内联副本，不额外请求） |
| 旧深链 | V17 全部路由（以 Edge 回归 14 条与 `App.jsx` 现有路由为准）一一映射；无法映射的列表交回执，不得 404 |
| Poster → 3D | 3D 首帧绘制后 Poster 淡出 400 ms（卷级；`reduced-motion` 0 ms）；Poster 机位与临时境 `study` 机位一致（19.3b） |

#### ② 负面禁区
- 入口静态 import 图里出现 `vendor-three-*` 或 `vendor-motion`（§2.1）。
- React 挂载时重建或替换静态入口节点（闪烁）；首屏文字烘进 Poster 图里（§6.8）。
- 为了凑预算删减首屏文字或 DOM 入口的可达性；不带 `?v18=1` 时 V17 首页变化。

#### ③ 状态机与打断
- `BOOT → POSTER → SHELL → PROBE` 按 §1.6；`PROBE` 判 `read` 时 Poster 保留为纯读首屏背景，不进入 `LOADING`。
- 首屏阶段键盘 Tab 第一站为 DOM 入口第一个按钮；Poster 不可聚焦。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| G1（本段先用占位 Poster：临时境 `study` 的一张截图） | §2.1 指标表三档案，5 次中位数 | `python tools/v18_perf_gate.py --gate g1 --url "/?v18=1"` |
| 首屏传输预算 | §2.1 预算表逐项 | 同上（读 Vite manifest 与网络日志） |
| 入口构建检查 | 无 `vendor-three-*` / `vendor-motion` | 同上 |
| 旧深链 | 全部映射，0 个 404 | `npm run test:realms` + Playwright 逐条打开 |
| 分享预览 | `og:*` 四项齐全，description ≤ 70 字（§2.8） | 解析 `dist/index.html` |
| 受保护文件 / Edge 回归 | 160/160、14/14 | 沿用 |

#### ⑤ Style Frame
- 不适用（首屏观感在 19.3b 定）。

#### ⑥ 执行与收尾
- 快照 `V18_19.3a_first-screen`；连跑 19.3b。

---

## 19.3b 临时书房角落 Poster 与首屏文字层

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§2.1、§2.6、§2.8、§4.6、§4.7、§4.8、§6.7、§6.8
**改动文件**：
- `tools/blender/v18_poster_study.py`（新建；临时书房角落场景与七时段渲染，沿用 `tools/blender/v17_pbr_materials.py` 材质库与 V17 书桌 Blender 资产）
- `tools/v18_poster_sheet.py`（新建；七时段 × 两视口带文字层的审图拼版，截图取自真实页面）
- `site/src/realms/first-screen.css`（本卷 19.3a 新建；按 ① 填值）
- `site/index.html`（现有；首屏文字层 DOM）
- `site/src/realms/host/poster.mjs`（本卷前段新建；读 `posters.v1.json`）
- `tools/v18_poster_build.py`（本卷前段新建；分享图裁切）
- 生成物（不计数）：`site/public/v18/poster/study-<period>-<1440w|780w>.webp` × 14、`site/public/share/og-1200x630.webp`

#### ① 精确参数表

**场景**（卷级；备忘 D-12、T-1、T-2）：

| 项 | 值 |
|---|---|
| 构图 | 桌面前沿在画面下三分之一；墙面占上方约 60%；**不对称**：两幅书房组版画（`print-rijks-rpp1953185` 文房工具、`print-rijks-rpp19133589` 叠书）一大一小、上下错开，挂在画面右半；左半墙面留空给标题（竖屏：上方 35% 留空给标题，版画移到中段右侧） |
| 桌上 | V17 胡桃木桌与台灯、V17 主角书（`build_v17_hero_book.py` 资产）摊开；卷一立体票证取 3 件（藏书票 1、票根 1、邮戳信封 1），自然散放，彼此不平行、不对齐 |
| 纸布 | 摊开的书页用 `paper-cotton`；信封用 `paper-cotton`；票根用 `kraft`（Paper004）；桌角压一块 `linen` |
| 墙面颜色 | 白天三时段（`morning`、`noon`、`afternoon`）用 `xiangse.dominant`；其余四时段用 `qunqing.night.dominant`（§4.8 I-01 默认搭配） |
| 版画 | 原样（备忘 D-4），细木框，与 18.4-r1a 挂墙预览同款 |
| 机位 | 与临时境 `study` 的桌面 / 竖屏机位一致（同 FOV、位置、目标）；轻微景深，焦点在桌面前沿 |
| 色彩映射 | AgX（备忘 D-10）；浅色物件 RGB ≥ 250 像素占比 0（备忘 P-6） |

**七时段光线**（卷级）：

| 时段 | 主光 | 色温 | 入射角 | 台灯 |
|---|---|---|---|---|
| `morning` | 窗光 | 5600 K | 30° | 关 |
| `noon` | 窗光 | 5800 K | 60° | 关 |
| `afternoon`（代表帧，分享图来源） | 窗光 | 4800 K | 35° | 关 |
| `dusk` | 窗光 + 台灯 | 3400 K / 2700 K | 15° | 开 |
| `night` | 台灯为主，窗外微光 | 2700 K / 8000 K | — | 开 |
| `late_night` | 台灯（调暗） | 2700 K | — | 开，强度为 `night` 的 60% |
| `predawn` | 天光 | 9000 K | 10° | 关 |

**首屏文字层**（DOM，不进图；数值在原型 R1 中试定后回填本表，作者看 R1 时一并认可）：

| 元素 | 字体（§4.7） | 位置 | 颜色 |
|---|---|---|---|
| 眉题「A Notebook in Three Rooms」（`captions.en.json` 的 `colophon`） | Fraunces Italic | 标题上方 | 当前配色 `accent` |
| 标题「随意走走」（V17 站名；「立体手记」只是项目名，不上首屏） | 得意黑 | 桌面：左半墙面留空区，左对齐；竖屏：上方留空区 | 白天 `ink`，夜间 `night.ink` |
| 副题「从六条线索、一些写下的片段和一个没想完的问题，随意走走。」（V17 站点描述） | 思源宋体 Regular | 标题下方 | 同标题，75% 不透明 |
| DOM 入口（`study-objects`） | 朱雀仿宋 | 桌面：左下；竖屏：底部 | 同标题；当前项 `accent` 下划线 2 px |

眉题与副题文字沿用 V17 首页现有文案，不新写；标题下方若底图对比不足 4.5:1，加一层由当前配色 `paper` 做的柔和渐变遮罩（不透明度 ≤ 35%，无硬边），**不加实心底框或卡片**（备忘 T-1）。字号按 §4.7 上限。（卷级）

#### ② 负面禁区
- 对称构图、版画居中并排、物件排成一列（备忘 T-1）。
- 标题或任何文字烘进 Poster（§6.8）；给文字加实心底框。
- 版画调色、加滤镜（备忘 D-4）；浅色物件过曝（备忘 P-6）。
- 墙面用上表两套以外的颜色（换色须作者同意，§4.8）。
- Poster 体积超限后靠大幅降画质硬塞；超限时先报告，作者定。

#### ③ 状态机与打断
- 同 19.3a；本段只换 Poster 内容与文字层样式。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| Poster 体积 | 单张与均值按 §5.3 Poster 一行 | `python tools/v18_poster_build.py --check` |
| G1（正式临时 Poster） | §2.1 三档案，5 次中位数 | `python tools/v18_perf_gate.py --gate g1 --url "/?v18=1"` |
| 文字对比度 | 标题、副题、DOM 入口在 14 张 Poster 上取文字所在区域实测 ≥ 4.5:1 | `tools/v18_poster_sheet.py` 附表 |
| 过曝 | 14 张 RGB ≥ 250 像素占比 0 | 同上 |
| Blender 可复现 | 同参数重跑 SHA-256 一致（降噪种子固定） | 沿用卷一做法 |
| 分享图 | 1200×630、≤ 150 kB、不含人名（§2.8） | 同上 |

#### ⑤ Style Frame
- 本段即首屏的 Style Frame：`交付/V18_视觉验收/19.3b/first-screen-sheet.webp`（七时段 × 桌面 / 竖屏，带文字层，取自真实页面截图）+ Poster → 3D 替换的逐帧长图。

#### ⑥ 执行与收尾
- 回执须含「真实渲染 vs 原型 R1」同一时段并排对照图：七个时段的桌面版各一张，加竖屏的午后和夜晚各一张，存 `交付/V18_接力/19.3b_对照/`（不进 `site/dist`，不计站点体积），先于 Claude 复核生成并交给复核工人作为主要依据。
- 快照 `V18_19.3b_poster`；Claude 审美复核（0.5）PASS 后**停，看样**：「下一步找」写「作者本人：把 first-screen-sheet 与 Claude 复核单转给 Antigravity 审图，并自己看一遍，回复『继续』或修改意见」。

---

## 19.4a G1–G5 判定、故障注入、30 轮压测工装与调试面板

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§2.1–§2.7、U-1、U-2
**改动文件**：
- `tools/v18_fault_inject.py`（新建；§2.7 五类故障注入）
- `tools/v18_stress.py`（新建；§2.7 路线与打断，Playwright Chromium + WebKit）
- `tools/v18_calibration/g5_fixtures.py`（新建；G5 好 / 坏样本 GLB：有 / 无第二 UV、实时灯超数）
- `site/src/realms/host/debug-hud.mjs`（新建；`?debug=hud`）
- `tools/v18_gate_check.py`（现有；补齐 G1–G5 阈值读取与判定，读各段 `calibration` 表）
- `tools/v18_perf_gate.py`（本卷前段新建；接入压测与故障注入结果）
- `site/src/realms/host/realm-host.mjs`（本卷前段新建；暴露 HUD 所需计数，仅 `?debug=` 时启用）
- `tools/v18_calibration/README.md`（本卷前段新建；补 G5、故障注入、压测一节）

#### ① 精确参数表

| 项 | 值 |
|---|---|
| G1–G4 阈值 | 按 §2.1–§2.4；G2 按 §2.2「释放验收」；单境预算按 §2.5（临时境只验「不逐轮增长」，不验三境绝对上限） |
| G5 | 本卷无正式烘焙境：只验**检查器本身**（§2.6 规则逐条可判定），用 `g5_fixtures` 跑测法自证；正式判定从 Gate 20 起 |
| 故障注入 | §2.7 五类全部，每类落到可读、可操作、可返回的 DOM 路径（19.4b 换成正式页面后复跑） |
| 压测 | §2.7 路线：`study → conservatory → archive → study` 为 1 轮，共 30 轮；时段交替、横竖屏、前后台、快速连点打断次数按 §2.7；Chromium 与 WebKit 各跑一遍（WebKit 只算回归信号，§2.7） |
| 证据口径 | 按 §2.7「证据边界」与 U-1：只写「应用侧零遗留 + 观测趋势」，不得写「显存已测」 |
| HUD 内容（卷级） | 档位、宿主状态、`generation`、当前境账本各 kind 计数、存活定格数、`renderer.info`（几何 / 贴图 / 程序）、单帧工作时间 P95、每秒 rAF 数、当前配色 id |
| HUD 样式（卷级） | 右上角，IBM Plex Mono 11 px，`tabular-nums`；底色当前配色 `paper` 85% 不透明，字色 `ink`；`pointer-events: none`；不进入无障碍树（`aria-hidden`） |

#### ② 负面禁区
- 坏样本不 FAIL 就把检查器当可用（0.3 第 1 条）。
- 压测只跑无打断的顺路；WebKit 结果当作 iOS 通过证据（§2.7）。
- HUD 在不带 `?debug=` 时加载任何代码（必须按需 `import()`）。

#### ③ 状态机与打断
- 压测中每轮结束断言 §2.7「结果」各项；任一轮失败记录轮次、状态、账本快照后继续跑完，最后汇总。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| G5 测法自证 | `g5_fixtures` 坏样本 FAIL、好样本 PASS | `python tools/v18_perf_gate.py --calibrate g5` |
| 故障注入 | 5/5 落到 DOM 路径 | `python tools/v18_fault_inject.py` |
| 压测 | §2.7「结果」各项，Chromium 30 轮全过；WebKit 结果单列 | `python tools/v18_stress.py` |
| Gate 检查器 | `--gate 19` 能读到 19.0–19.4a 全部 `calibration` 表并逐项判定 | `python tools/v18_gate_check.py --gate 19 --dry-run` |
| 受保护文件 / Edge 回归 | 160/160、14/14 | 沿用 |

#### ⑤ Style Frame
- HUD 截图（1440 与 390）附回执。

#### ⑥ 执行与收尾
- 快照 `V18_19.4a_gate-rig`；连跑 19.4b。

---

## 19.4b 纸本杂志页、故障与空态页、作者实机清单

**模型**：`gpt-6.2-sol / high`　**引用宪法条款**：§1.6、§1.7、§1.8、§2.4、§2.7、§2.9、§4.7、§4.8（I-11）
**改动文件**：
- `site/src/read/MagazineView.jsx`（新建；`#/magazine`）
- `site/src/read/magazine.css`（新建）
- `site/src/read/FaultPage.jsx`（新建；五类故障与空态的统一页面组件）
- `site/src/read/read-copy.v1.json`（新建；附录 B 文案）
- `交付/V18_视觉验收/19.4b/iphone-checklist.md`（新建；作者实机清单，§2.7 Gate 19 冒烟测试）
- `交付/V18_视觉验收/19.4b/realnet-checklist.md`（新建；实网清单，§2.8）
- `site/src/realms/host/realm-host.mjs`（本卷前段新建；`openDomRoute` 指向正式纯读页与故障页）
- `site/src/realms/v18-routes.mjs`（本卷前段新建；登记 `#/magazine`）
- `site/src/App.jsx`（现有；`#/magazine` 路由，按需加载）
- `site/src/main.jsx`（现有；内置浏览器识别与顶部轻提示，§2.9）

#### ① 精确参数表

**双视图**（卷级解释，卷九 26.4 收口时可调）：桌面宽屏为「对开跨页」（左右两页，瑞士网格），手机为「单页纵向」；两者内容相同，只是版式不同。

| 项 | 值 |
|---|---|
| 底色与强调色 | 白底 + 单一 `accent`（§4.8 I-11）；`accent` 取访客当前时段所在境的配色 |
| 字体 | 按 §4.7 I-11 一行：大标题得意黑、正文思源宋体、期号页码 IBM Plex Mono、目录编号同左；同屏 ≤ 3 种（§4.7） |
| 网格（卷级，原型 R2 试定后回填） | 桌面 12 栏，外边距 64 px，栏间距 24 px；手机 4 栏，外边距 20 px，栏间距 16 px；基线 8 px |
| 静图槽位 | 三境静图槽先用 V17 原帧与 19.3b 的 `afternoon` Poster；三境正式静图由 20.1b / 22.1b / 23.1b 补齐（§6.5） |
| 内容下限与空态 | 按 §1.8 |
| 故障页 | 五类故障各一页，文案见附录 B；每页 1 句说明 + 1–2 个按钮；按钮用文字加下划线，不用色块；配色同纯读页 |
| 顶部轻提示 | 按 §2.9 原文；朱雀仿宋，单行，可关闭，不弹窗 |
| 体积 | 纯读静图按 §5.3 `#/magazine` 一行 |

#### ② 负面禁区
- 报错框、弹窗、红色感叹号、技术错误码直接给访客看。
- 纯读页做成「降级版」观感：灰底、系统字体、无排版（备忘 T-1、P-2）。
- 每张卡片都加边框底色、所有东西装进同尺寸格子（备忘 T-1）。
- 因内置浏览器屏蔽任何内容（§2.9）。

#### ③ 状态机与打断
- `READ_ONLY` 页面焦点落到页面标题（`tabindex=-1`，§1.7）；「重试 3D」→ `READ_ONLY → LOADING`（§1.6）；返回键回到进入前的路由与 `scrollY`（§1.7）。

#### ④ 机测指标

| 指标 | 阈值 | 工具 |
|---|---|---|
| 故障注入（正式页面） | 5/5，每类截图（1440 与 390） | `python tools/v18_fault_inject.py` |
| 纯读页 | 390 / 360 无横向溢出；触点 ≥ 44 px；正文对比度 AA；`?grade=read` 下 0 个 WebGL 上下文 | Playwright |
| 回焦与回滚动 | §1.7 规则 1 | Playwright |
| 体积 | §5.3 `#/magazine` 一行 | `python tools/v18_disk_budget.py --dist-ledger` |
| 受保护文件 / Edge 回归 | 160/160、14/14 | 沿用 |

#### ⑤ Style Frame
- `交付/V18_视觉验收/19.4b/read-mode-sheet.webp`：杂志双视图（桌面对开 + 手机单页）+ 五类故障页，取自真实页面截图。

#### ⑥ 执行与收尾
- 快照 `V18_19.4b_read-mode`；Claude 审美复核（0.5）PASS 后 **Gate 19 停机**，生成 Gate 19 简报（附三份复核单）。

---

## Gate 19 判定标准

### 机器项（`python tools/v18_gate_check.py --gate 19`，全部 PASS 才送审，§6.7 第 1 条）

| 项 | 标准 |
|---|---|
| 测法自证 | 19.0–19.4a 各段 `calibration` 表齐全，坏样本全部 FAIL、好样本全部 PASS |
| G1 | `?v18=1` 首屏，§2.1 三档案，5 次中位数 |
| G2 | 三个临时境往返 10 轮，§2.2 释放验收五项 |
| G3 / G4 | §2.3、§2.4 全部判定项 |
| G5 | 检查器测法自证通过（正式判定自 Gate 20 起） |
| 故障注入 / 压测 | 5/5；Chromium 30 轮全过，WebKit 结果单列 |
| 体积 | `site/dist` 按 §5.3（含本卷勘误）逐行达标 |
| 守卫与回归 | 受保护文件 160/160；不带 `?v18=1` 的 Edge 回归 14/14；构建告警、控制台报错、外域请求均为 0 |

### Gate 19 简报（Codex 生成，`交付/V18_视觉验收/Gate19/Gate19_brief.md`）

一页：机器项表、三张审图图（`first-screen-sheet.webp`、切境逐帧长图、`read-mode-sheet.webp`）、KTX2 结论、体积分账、iPhone 与实网两份清单的链接；末尾附 A2 若获批时的「编排记录」（A2 第 6.13.7 节）。

### 美术项（Antigravity 审三张图 + Claude 审美复核，§6.7 第 2 条、§6.2 补充）

| 看什么 | 判定 |
|---|---|
| 首屏七时段 | 有没有摆脱「被框死」；文字与画面的关系；早晚光线是否可信 |
| 切境转场 | 节奏是否从容；配色过渡有无跳变；等待线是否安静 |
| 纸本杂志与故障页 | 是否像一本排得用心的杂志，而不是降级页 |

### 作者项

1. 按 `iphone-checklist.md` 用 iPhone 做冒烟测试（§2.7：临时境 10 轮 + 5 分钟停留，≤ 30 分钟），开 `?debug=hud`，把截图或读数发回。
2. 实网（§2.8）：需要一个线上候选地址。部署属于公网发布（INV-06），Codex 届时单独请求授权；作者不授权则本 Gate 只在局域网测，实网一栏记「未测」，不阻塞签认。
3. 看简报与三张图，回复「Gate 19 通过」或指出问题。

### 作者签认后

- 按 §5.4 滚动清理（列清单、只删规定可删项）；Claude 按备忘「维护」规则补充本卷的新判断；进度看板登记结项；Claude 根据 Gate 19 反馈出卷三调整清单。

---

## 附录 A · 本卷文件总清单

| 段 | 新建 | 改动现有 |
|---|---|---|
| 19.0 | `tools/v18_perf_gate.py`、`tools/v18_calibration/g1_fixtures.py`、`tools/v18_calibration/README.md`、`交付/V18_规划书/卷二_Phase19_渲染内核.md` | `tools/v18_disk_budget.py`、`tools/v18_gate_check.py` |
| 19.1a | `site/src/realms/host/{realm-host,resource-ledger,serial-queue,intents}.mjs`、`host.test.mjs`、`README.md` | `site/package.json` |
| 19.1b | `site/src/realms/host/freeze-cover.mjs`、`site/src/realms/temp/{v17-desk,v17-room}.realm.mjs`、`site/src/theme/{palettes.v1.json,palette-runtime.mjs,palettes.test.mjs}`、`tools/v18_calibration/g2_leak_fixture.mjs` | `tools/v18_calibration/README.md`、`realm-host.mjs`、`site/src/main.jsx`、`site/src/App.jsx` |
| 19.2 | `site/src/realms/host/{tier-probe,scheduler}.mjs`、`scheduler.test.mjs`、`tools/v18_calibration/g34_fixtures.mjs`、`tools/v18_ktx2_eval.py` | `realm-host.mjs`、`site/src/lighting/LightingControl.jsx`、`site/src/main.jsx`、`tools/v18_calibration/README.md` |
| 19.3a | `site/src/realms/host/poster.mjs`、`site/src/realms/{v18-routes.mjs,v18-routes.test.mjs,first-screen.css}`、`tools/v18_poster_build.py` | `site/index.html`、`site/vite.config.js`、`site/src/main.jsx`、`site/src/App.jsx`、`site/package.json`（如需） |
| 19.3b | `tools/blender/v18_poster_study.py`、`tools/v18_poster_sheet.py` | `site/src/realms/first-screen.css`、`site/index.html`、`poster.mjs`、`tools/v18_poster_build.py` |
| 19.4a | `tools/{v18_fault_inject,v18_stress}.py`、`tools/v18_calibration/g5_fixtures.py`、`site/src/realms/host/debug-hud.mjs` | `tools/v18_gate_check.py`、`tools/v18_perf_gate.py`、`realm-host.mjs`、`tools/v18_calibration/README.md` |
| 19.4b | `site/src/read/{MagazineView.jsx,magazine.css,FaultPage.jsx,read-copy.v1.json}`、`交付/V18_视觉验收/19.4b/{iphone-checklist,realnet-checklist}.md` | `realm-host.mjs`、`site/src/realms/v18-routes.mjs`、`site/src/App.jsx`、`site/src/main.jsx` |

均在 S-1.7 上限内（新建 ≤ 8、改动 ≤ 6）。

## 附录 B · 纯读档与故障页文案初稿（作者批准本卷即批准初稿，之后随时可改）

| 情形 | 一句说明 | 按钮 |
|---|---|---|
| WebGL 不可用 | 这台设备暂时看不了立体的房间，内容都在，换成纸本来读。 | 「开始阅读」 |
| 画面中断（context lost） | 画面刚刚停了一下，你看到的内容都还在。 | 「重试 3D」「继续阅读」 |
| 模型或贴图没加载到（404） | 这个房间的东西没有送到，先看纸本版吧。 | 「继续阅读」「再试一次」 |
| 声音没加载到 | 不出提示；声音开关显示为不可用，悬停说明「声音暂时不可用」 | — |
| 目录没加载到（manifest 404） | 目录没有加载出来，先从这几篇读起。（下方列首页固定的 3 篇） | 「再试一次」 |
| 纯读档顶部轻提示（内置浏览器） | 按 §2.9 原文 | 「知道了」 |
| 切境等待（`reduced-motion`） | 正在走过去…（§1.6 原文） | — |

文案规则：说人话、不道歉过度、不出现错误码与技术词；每句 ≤ 30 字。

## 附录 C · 现在这一步的接力卡

```
【接力卡 · 卷二 19.0】
模型：gpt-6.2-sol / medium
前提：作者已批准卷二与其随附宪法勘误（0.2）。散列见作者交付消息。
1. 核对散列后，将本卷原样推送到 antigravity/redesign 的 交付/V18_规划书/卷二_Phase19_渲染内核.md；宪法勘误版同样原样推送；跑 doc-lint，回读散列。
2. 先读 交付/V18_审美与决策备忘.md。
3. 执行卷二 19.0 全部内容（开工检查、G1 测法自证、site/dist 分账实测、三境需求估算），然后按 0.1 连跑。
4. Orca 模式下本卡由协调者提示词代替（A2）。
```

## 勘误记录

| 日期 | 位置 | 改动 |
|---|---|---|
| 2026-12-06 | — | 初稿 |
| 2026-12-06 | 0.1、0.2、0.4、0.5、19.0、Gate 19、附录 C | 作者批准并选体积方案丙；两轮原型提前到开工前交齐；新增 0.5 Claude 审美复核（Orca 内 Claude 工人，每卷 ≤ 3 次） |
| 2026-12-06 | 0.5、19.3b ⑥ | 作者批准追加：19.2 后只读找茬复核（额度改为 4+4）、复核单末尾教训、停机互补小结、19.3b 对照图 |
