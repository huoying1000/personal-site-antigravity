# 立体手记 · 总控与双 AI 自动化协作总流程（修正版 A 升级方案）

> **核心原则**：作者只做**极少数关键决策**（全流程仅 **3 次常规审核** + 一次性点火），日常开发、独立工程复验、缺陷回流修复与快照留档全部由 **Antigravity（总控兼前端负责人）↔ 本机 Codex CLI（工程执行、构建测试与后端负责人）** 通过私有 GitHub 仓库自动闭环，不需要作者反复复制粘贴或在页面间来回搬运。

---

## 一、三方权责与分支隔离协议（零冲突底线）

| 角色 | 职责边界 | 独占写权限（Git 分支 / 文件） | 严禁越界 |
| --- | --- | --- | --- |
| **作者（决策者）** | 审美拍板、方向取舍、真机抽检、额外付费与公网发布最终授权 | 最终合并/发布决定权 | 无需搬运代码、截图或审查意见 |
| **Antigravity（总控兼前端负责人）** | 维护规划书与总进度、前端美术与 3D/排版/交互实现、发短任务单、合入 Codex 工程代码、整体验收、保存快照与私有预览 | 独占 `antigravity/redesign`、`CONTINUE_HERE.json`、`交付/codex_tasks/`、`交付/` 截屏与总结 | 不改 `main`、不写 `handoff/codex-reviews`、不公网部署 |
| **Codex CLI（工程与后端负责人）** | 隔离目录构建、390/桌面自动化测试、性能与分包排查、数据/代码梳理、实际需要的后端或构建脚本实现 | 复验报告独占 `handoff/codex-reviews`（`reviews/*.json`）；写代码时独占独立分支 `codex/<stage>-<slug>` | 不直接 push `antigravity/redesign`、不改 `main`、不改 `CONTINUE_HERE.json` |

### 唯一机器交接契约
1. **发单**：Antigravity 每次提交并推送 `antigravity/redesign` 后，在 `交付/codex_tasks/<stage>-r<round>.md` 写明目标、验收条件与回执位置，并在 `CONTINUE_HERE.json` 的 `handoff` 字段声明 `stage`、`round`、`kind`（`review` 或 `engineering`）与 `reviewPathFormat`。
2. **回执（只认一份机器 JSON）**：Codex 仅输出 `origin/handoff/codex-reviews:reviews/<stage>-r<round>-<candidateSha前8位>.json`，正文字段：
   - `candidateSha`（40 位完整提交 SHA，不在候选提交内自引用）
   - `stage`、`round`
   - `verdict`：`PASS`（通过，进下一小阶段） / `FIX`（代码需修，附 `blockingIssues`） / `BLOCKED`（环境/权限/超时阻塞，避免误当代码修）
   - 若为工程/后端交付任务，额外附 `deliveryBranch`（如 `codex/5.1-chunking`）与 `deliverySha`，由 Antigravity 拉取审阅后合入 `antigravity/redesign`。
3. **自动熔断护栏**：同一小阶段自动往返上限 **2 轮**；遇 `BLOCKED`、连续 2 轮 `FIX` 未过、或涉及审美分歧/额外付费/扩大公开资料范围时，自动停机交作者裁决。

---

## 二、全项目推进地图：自动推进 vs 作者审核（仅 3 次核心审核）

将 [整站美术与体验深化规划书.md](整站美术与体验深化规划书.md) 的 5 大阶段 / 12 小阶段划分为 **1 次链路点火 + 3 次作者审核门（Gate 1~3）**，门与门之间全自动连跑：

```mermaid
flowchart TD
  G0["Gate 0 · 一次性点火<br/>跑通 1.0-baseline 链路 + 启动本机 Codex 守护进程"] --> B1["【自动批次 1】首页三维书桌重塑<br/>1.1 书页左页/书沟AO → 1.2 日夜光域 → 1.3 390窄屏定版<br/>(每步：AG实现 → Codex自动验 → AG自修 → 存快照)"]
  B1 --> G1{{"★ 作者审核 Gate 1 ★<br/>1. 拍板首页版式(融合/实物/编辑)<br/>2. 决定是否做 1.4 Blender 重烘底板"}}
  G1 -- "选做 1.4 (提供.blend)" --> S14["1.4 Blender 离线重烘底板"] --> B2
  G1 -- "跳过 1.4" --> B2["【自动批次 2】全站核心体验深化<br/>2.1 开卡节拍 → 2.2 12篇正文质感 → 2.3 散页重构<br/>→ 3.1 六空间3D房间 → 3.2 人物052/005图板联动"]
  B2 --> G2{{"★ 作者审核 Gate 2 ★<br/>一次性体验整站核心交互与视觉质感<br/>(确认细节微调项或直接放行收口)"}}
  G2 --> B3["【自动批次 3】功能收口与性能封包<br/>4.1 近况/搜索/导航 → 4.2 预取/加载态/回退<br/>→ 5.1 Codex协助分包瘦身 + 合规总检 + 终版候选_V16"]
  B3 --> G3{{"★ 作者审核 Gate 3（终审）★<br/>真机/Safari 抽检 + 核对最终 SHA256<br/>决定是否另行授权公网发布"}}
```

### 各阶段分工明细

| 批次 | 包含小阶段 | 推进方式 | Antigravity 做什么 | Codex 做什么 | 作者需要做什么 |
| --- | --- | --- | --- | --- | --- |
| **链路点火** | `1.0-baseline` | 人工触发 1 次 | 推送现状与任务单，自动限时接回 JSON 报告 | 独立构建与基础路线抽查，写回 `reviews/*.json` | 通知 Codex 一次，验证回执后启动本机守护 |
| **自动批次 1** | `1.1` → `1.2` → `1.3` | **双 AI 自动连跑** | 左页肌理/书沟 AO、日夜光域对齐、390 窄屏重构与截屏 | 每步独立构建 + 390 溢出/核心路线/帧耗回归 | **零介入**（除非触发熔断） |
| **Gate 1** | 阶段一审定（含 `1.4` 取舍） | **作者审核 #1** | 汇总 1440/390 日夜对照与 3 版式实帧供快速决策 | — | 选定首页版式；拍板是否提供 `.blend` 做 `1.4` |
| **自动批次 2** | `2.1` → `2.2` → `2.3` → `3.1` → `3.2` | **双 AI 自动连跑** | 开卡节拍、正文肌理、修散页重叠、六空间木纹、图板联动 | 每步独立回归 P110/P105 往返、六物件闭合、事件双入口 | **零介入**（除非触发熔断） |
| **Gate 2** | 阶段二三审定 | **作者审核 #2** | 汇总整站核心页面变化对照表与可点预览 | — | 整体过目交互与审美，给微调意见或放行收口 |
| **自动批次 3** | `4.1` → `4.2` → `5.1` | **双 AI 自动连跑（含 Codex 工程协作）** | 近况/搜索/导航统一、加载态优化、合入分包优化并封包 `V16` | 承接 `5.1` Vite 分包瘦身/性能脚本/全量故障回退与合规核查 | **零介入** |
| **Gate 3** | 终版总审 | **作者审核 #3** | 交付 `终版候选_V16` 快照、SHA256 清单与未测项说明 | 输出最终独立复验 `PASS` 报告 | 真机/Safari/读屏抽检，决定是否授权发布 |

---

## 三、总流程可继续提升的 5 项工程优化

1. **彻底消灭人工传话：本机轻量 Codex 守护脚本（1.0-baseline 验通后启用）**
   - 在作者本机常驻一个极简轮询脚本（按 `candidateSha + stage + round` 写入本地状态文件 `.codex-processed.json` 做幂等去重，绝不漏检也不重复检；使用新版无 `--full-auto` 的 `codex exec` 命令）。
   - 以后 Antigravity 每推一个新提交＋任务单，本机 Codex 30 秒内自动拉取并推回 `handoff/codex-reviews`，Antigravity 在同一网页会话内自动接回——**作者全程只需在 Gate 1 / 2 / 3 出现**。
2. **突破单次后台超时：两段式自动续等（7 分钟 × 2 = 14 分钟）**
   - 实测云端 VM 单次后台命令约 9 分钟上限；后续轮询统一设为 7 分钟一段，若首段结束仍未出报告且零网络错误，Antigravity 自动静默续挂第二段 7 分钟（共 14 分钟），稳定接住 Codex 的重型 Playwright/构建任务。
3. **双任务类型路由（复验单 vs 工程/后端单）**
   - `CONTINUE_HERE.json` 中 `handoff.kind` 区分两种模式：
     - `"review"`：Codex 只做独立测试，写 `handoff/codex-reviews:reviews/*.json`。
     - `"engineering"`：Codex 在独立分支 `codex/<stage>-<slug>` 编写后端/构建/测试代码，推完后同样在 `handoff/codex-reviews:reviews/*.json` 写入 `deliveryBranch` 与 `deliverySha`，由 Antigravity 自动拉取、评审、合入 `antigravity/redesign` 并整体验收。
4. **单轮批次连续推进（配合 `/goal`）**
   - 在每个 Gate 之间，作者只需给 Antigravity 发一次对应批次的启动词（推荐前置 `/goal`），Antigravity 即可连续执行「小阶段实现 → 推送任务单 → 等本机 Codex 自动复验 → 自动修复 → 保存快照 → 自动进入下一小阶段」，直达下一个 Gate 才停机汇报。
5. **面向作者的「3 分钟审核简报」规范**
   - 每次到达 Gate 1 / 2 / 3 时，Antigravity 必须生成一页浓缩简报（放在 `交付/Gate<N>_审核简报.md`）：只放最关键的前后对比帧索引、硬指标变化表（清晰度、体积、0 报错状态）、以及**不超过 3 个明确的拍板选择题**，大幅降低作者审核负担。

---

## 四、各节点可直接复制的启动提示词

### 1. Gate 0（现在）：给 Codex 的一次性点火与链路验证词
（只需发给 Codex 这一回；验证通过后，再启用本机自动守护）
> 基线已推送。请按修正版 A 对私库 `antigravity/redesign` 分支当前 HEAD 的 `stage=1.0-baseline`、`round=1` 执行独立基础复验（任务单见仓库内 `交付/codex_tasks/1.0-baseline-r1.md`）。请从远端拉取实际最新提交并读取完整 40 位 `candidateSha`，在独立目录构建并抽查核心路线，将唯一机器报告写到 `handoff/codex-reviews` 分支的 `reviews/1.0-baseline-r1-<candidateSha前8位>.json`（包含完整 `candidateSha`、`stage`、`round`、`verdict: PASS|FIX|BLOCKED` 与 `blockingIssues`）并推送。不动 `main` 和 `antigravity/redesign`，不部署。

### 2. Gate 0 验通后：给本机 Codex 的「免传话自动守护」搭建词（一次性，此后无需再切去 Codex）
> `1.0-baseline` 链路已跑通。请在你的本机工作目录（不提交到 `main`）创建一个幂等守护脚本 `codex-handoff-daemon`：每 30 秒执行 `git fetch origin antigravity/redesign`，读取 `origin/antigravity/redesign:CONTINUE_HERE.json` 中的 `handoff` 字段与对应最新提交完整 `candidateSha`；按 `candidateSha + stage + round` 在本机状态文件去重，发现未处理且 `owner === "codex"` 的新任务单（`交付/codex_tasks/<stage>-r<round>.md`）时：
> - 若 `kind === "review"`，在隔离目录检出该 `candidateSha` 自动构建复验并推送报告至 `origin/handoff/codex-reviews:reviews/<stage>-r<round>-<short8>.json`；
> - 若 `kind === "engineering"`，从该 `candidateSha` 切出独立分支 `codex/<stage>-r<round>` 完成工程/后端任务并推送，再将 `deliveryBranch`、`deliverySha` 与自测结果写入上述 JSON 报告推送。
> 使用当前本机新版 Codex CLI 非交互参数（不使用已移除的 `--full-auto`），严禁修改 `main` 与 `antigravity/redesign`。写完后启动守护并告诉我已就绪。

### 3. 自动批次 1 启动词（发给 Antigravity，连跑 1.1 → 1.2 → 1.3 直达 Gate 1）
> `/goal` 本机 Codex 守护已就绪。请以总控兼前端负责人身份，从 `CONTINUE_HERE.json` 与 `交付/总控与双AI自动化协作总流程.md` 接续，留在 `antigravity/redesign` 分支，按规划书自动连续推进【自动批次 1：1.1 书页左页/书沟AO/纸边 → 1.2 日夜光域统一与克制呼吸 → 1.3 390 窄屏重平衡】。
>
> 每个小阶段完成后：自主构建、采集 1440/390 前后原帧与 390 夜灯 1:1 裁图、放入短任务单推送 `antigravity/redesign`，通过两段式限时轮询（7 分钟×2）自动接回 `handoff/codex-reviews` 的机器报告；若返回 `FIX` 则自主修复并重推（单阶段最多 2 轮），返回 `PASS` 后保存阶段快照并自动进入下一小阶段。直到 1.1~1.3 全部通过后停在 **Gate 1**，输出《Gate1 审核简报》供我一次拍板首页版式及是否做 1.4。遇 `BLOCKED` 或 2 轮未过则暂停向我汇报。保留 `main`，不部署，中文回复。

### 4. 自动批次 2 启动词（Gate 1 拍板后发给 Antigravity，连跑 2.1 → 3.2 直达 Gate 2）
> `/goal` 我已完成 Gate 1 审定：首页版式定为【融合候选 / 实物手记 / 编辑式手记（留一个）】，1.4 Blender 重烘底板【暂跳过 / 已提供源文件路径：...】。
> 请按 `交付/总控与双AI自动化协作总流程.md`，留在 `antigravity/redesign` 分支自动连续推进【自动批次 2：2.1 开卡节拍 → 2.2 全 12 篇正文质感 → 2.3 散页与星图重构 → 3.1 六空间 3D 房间微质感与桌面默认展开 → 3.2 人物 052/005 图板联动与 390 头部修复】。
> 每个小阶段都与本机 Codex 守护自动完成「推送任务单 → 自动接回 JSON 报告 → 必要自修（最多 2 轮）→ 保存独立快照」闭环，全部通过后停在 **Gate 2**，输出《Gate2 审核简报》与可操作预览供我一次性过目。保留 `main`，不部署，中文回复。

### 5. 自动批次 3 启动词（Gate 2 放行后发给 Antigravity，连跑 4.1 → 5.1 直达 Gate 3 终审）
> `/goal` Gate 2 整体通过【如有微调意见可附 1–2 句，无则删此括号】。请按 `交付/总控与双AI自动化协作总流程.md`，留在 `antigravity/redesign` 分支自动连续推进【自动批次 3：4.1 近况/搜索/导航语境统一 → 4.2 空闲预取/加载态/全链路故障回退 → 5.1 性能分包瘦身、合规总检与终版候选 V16 封包】。
> 其中 5.1 的 Vite 分包瘦身与全量自动化性能/故障回归脚本可发 `kind=engineering` 任务单交由 Codex 在独立分支实现，由你审核合入 `antigravity/redesign` 并整体验收。全部通过后保存并校验 `终版候选_V16` 快照，停在 **Gate 3**，输出最终审核简报、完整 SHA256 与未测项清单（真机/Safari/读屏/听感），绝不合并 `main` 或部署。中文回复。
