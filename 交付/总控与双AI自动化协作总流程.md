# 立体手记 · 整站全面跃升总控与双 AI 自动化协作总流程（完整版 · 11 大阶段 / 34 小阶段）

> **定位**：本文档是「立体手记」整站全面升级的**总控指挥手册**，覆盖仓库内全部 **74 个源码模块**、**674 个已核静态资产**（含 4 个独立 3D 场景、155 份化名人物档案、200+ 矢量意象插画、6 枚自然声景资产、无 JS 纯文字页与打印样式），并与 [五卷深度执行规划书](整站全面跃升总规划/) 构成完整体系。  
> **核心价值**：将长达 **34 个精细小阶段** 的庞大工程，收敛为 **「1 次一次性点火（Gate 0）+ 4 个全自动双 AI 连跑批次 + 仅 4 次极简作者审核门（Gate 1~4）」**。作者无需来回切换页面复制粘贴，绝大多数开发、构建、回归、修 Bug 与快照留档全部由 **Antigravity（总控兼前端负责人）↔ 本机 Codex CLI（工程执行、测试与后端负责人）** 自动对话完成。

---

## 一、五卷深度执行规划索引（按需分批读取，绝不撑爆上下文）

遵循 `START_HERE.md` 与 `context-checkpoint` 原则，每轮执行时仅读取**总流程 + 当前所在分卷的对应小阶段**，每个小阶段均含现状深度诊断、源码定位、美术/工程细则、建议 Skill、建议模型档位与 **700–1200 字可直接执行的深度提示词**：

| 分卷 | 涵盖大阶段 | 小阶段数 | 核心改造对象（覆盖整站 100% 模块） | 对应审核门 |
| --- | --- | --- | --- | --- |
| [卷一：双 AI 基建与首页三维书桌重塑](整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md) | `Phase 0` (`0.1~0.3`)<br/>`Phase 1` (`1.1~1.5`) | 8 | 链路点火与本机 Codex 守护、自动化视觉/指标验收引擎 `tools/site_audit.py`、`design-tokens.css` 统一、书本左页肌理/书沟 AO/切口纸叠、全时段光影同源对齐、零开销窗影/台灯呼吸、390/360 窄屏重平衡、（可选）Blender 重烘底板 | `Gate 0` → 自动批次 1 → **`Gate 1`** |
| [卷二：动效物理、编辑阅读与散页重构](整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md) | `Phase 2` (`2.1~2.3`)<br/>`Phase 3` (`3.1~3.3`)<br/>`Phase 4` (`4.1~4.3`) | 9 | 首页开卡 72% 黄金接棒、独立 3D 手记 `BookScenePreview` 全面翻新、贴纸 `P102` 与翻页卷曲物理、全 12 篇出版级中文阅读＋道林纸纤维、`SlotImage` 与活版「文字卡」、`FirstVisitCard` 引导卡、星图 `Atlas` 麻线重绘、根治散页 `.stage-aside` / 贴纸重叠、目录书目化 | 自动批次 2 → **`Gate 2`** |
| [卷三：六空间纸木屋与人物关系图板](整站全面跃升总规划/卷三_Phase5-6_六空间纸木屋与人物关系图板.md) | `Phase 5` (`5.1~5.3`)<br/>`Phase 6` (`6.1~6.3`) | 6 | 复用已核 `v13/` 橡木/纸边/布纹 PBR 贴图升级 `room-c2.glb`、6 物件镜头与桌面默认展开 3D 房间、六空间文字侧与 390 顶栏零裁切、3D 图板织物纽带与纸牌各向异性锐化、155 份档案检索与实体带双向联动、根治 390 头部孤字换行与档案卡精修 | 自动批次 3（上半） |
| [卷四：近况搜索问路、声景与纯文字兜底](整站全面跃升总规划/卷四_Phase7-8_近况搜索问路_声景光影与纯文字兜底.md) | `Phase 7` (`7.1~7.3`)<br/>`Phase 8` (`8.1~8.3`) | 6 | `ContentLayer` 杂志专栏化与整站返回语境统一、`GlobalSearch` 检索抽屉＋安全 `<mark>` 高亮、「问路」`a34-lookup` 全面翻新、`site-audio` 渐入淡出与 404 静默容错、`LightingControl` 跨页同步与 `theme-color` 联动、`stories.html` / `audio-credits.html` 与 `@media print` 打印样式 | 自动批次 3（下半）→ **`Gate 3`** |
| [卷五：极限性能工程、无障碍与 V16 封包](整站全面跃升总规划/卷五_Phase9-10_极限性能工程_无障碍合规与V16封包.md) | `Phase 9` (`9.1~9.3`)<br/>`Phase 10` (`10.1~10.2`) | 5 | Codex 操刀 Vite 分包瘦身（消灭 >500kB 告警）、省流友好空闲预取、4 个 WebGLRenderer 显存零泄漏循环压测、5 类破坏性故障注入验收、WCAG AA 对比度与零鼠标纯键盘漫游、公开数据防篡改比对与 `终版候选_V16` 封包 | 自动批次 4 → **`Gate 4`（终审）** |

---

## 二、全流程推进拓扑图（自动连跑 vs 作者 4 个极简审核门）

```mermaid
flowchart TD
  G0["Gate 0 · 一次性点火（仅今天做一次）<br/>1. 跑通 1.0-baseline 链路<br/>2. 本机启动幂等 Codex 守护进程"] --> B1

  subgraph AUTO1 ["自动批次 1（双 AI 无人值守连跑 · 7 个小阶段）"]
    B1["0.2 Codex建自动化验收引擎 → 0.3 全站设计Token<br/>→ 1.1 左页肌理/书沟AO/纸叠 → 1.2 全时段光影统一<br/>→ 1.3 零开销窗影/台灯呼吸 → 1.4 390/360窄屏重平衡"]
  end

  B1 --> G1{{"★ 作者审核 Gate 1（3 分钟简报）★<br/>① 拍板首页版式（融合/实物/编辑）<br/>② 决定是否做 1.5 Blender 重烘底板"}}
  G1 -- "选做 1.5" --> S15["1.5 Blender 离线重烘底板"] --> B2
  G1 -- "跳过 1.5" --> B2

  subgraph AUTO2 ["自动批次 2（双 AI 无人值守连跑 · 9 个小阶段）"]
    B2["2.1 首页开卡72%接棒 → 2.2 独立3D手记翻新 → 2.3 动效物理统一<br/>→ 3.1 12篇出版级正文 → 3.2 配图与活版文字卡 → 3.3 FirstVisitCard<br/>→ 4.1 星图麻线重构 → 4.2 根治散页/贴纸重叠 → 4.3 目录书目化"]
  end

  B2 --> G2{{"★ 作者审核 Gate 2（3 分钟简报）★<br/>一次性体验开卡、3D手记、正文、散页与星图质感"}}
  G2 --> B3

  subgraph AUTO3 ["自动批次 3（双 AI 无人值守连跑 · 12 个小阶段）"]
    B3["5.1 复用v13 PBR升房间材质 → 5.2 六物件与桌面默认3D → 5.3 六空间排版<br/>→ 6.1 图板织物/各向异性 → 6.2 155档案双向联动 → 6.3 根治390孤字换行<br/>→ 7.1 近况专栏化 → 7.2 全局搜索高亮 → 7.3 问路翻新<br/>→ 8.1 声景淡入容错 → 8.2 时钟光照同步 → 8.3 纯文字页与打印样式"]
  end

  B3 --> G3{{"★ 作者审核 Gate 3（3 分钟简报）★<br/>整站功能全貌过目（六空间/图板/近况/搜索/声景/纯文字）"}}
  G3 --> B4

  subgraph AUTO4 ["自动批次 4（双 AI 深度工程收官 · 5 个小阶段）"]
    B4["9.1 Codex分包瘦身消500kB告警 → 9.2 空闲预取与4场景WebGL显存压测<br/>→ 9.3 五类故障注入验收 → 10.1 WCAG对比度与零鼠标键盘总检<br/>→ 10.2 合规防篡改比对与 终版候选_V16 封包"]
  end

  B4 --> G4{{"★ 作者审核 Gate 4（终审与发布授权）★<br/>真机/Safari/读屏 5 分钟手测 + 核对最终 SHA256<br/>决定是否另行授权合并 main 与公网发布"}}
```

---

## 三、双 AI 无人值守协作协议（修正版 A · V2）

### 1. 严格分支与文件所有权隔离（根除冲突）
- **`main` 分支**：永久只读基线（`432aeebc`），双方严禁修改。
- **`antigravity/redesign` 分支**：**Antigravity 独占写权限**，负责前端美术/3D/CSS/React 实现、`CONTINUE_HERE.json`、`交付/codex_tasks/*.md`、截屏证据、以及审阅合入 Codex 的工程分支。
- **`handoff/codex-reviews` 分支**：**Codex 独占写权限**，只存唯一机器 JSON 报告 `reviews/<stage>-r<round>-<candidateSha前8位>.json`。
- **`codex/<stage>-<slug>` 分支**：当任务单为 `kind: "engineering"`（如 `0.2` 验收脚本、`9.1` Vite 分包重构、或后续实际需要的后端接口）时，**Codex 独占写权限**，开发自测完成后推送该分支，并在 JSON 报告里附 `deliveryBranch` 与 `deliverySha`，由 Antigravity 拉取审阅后合入 `antigravity/redesign`。

### 2. 统一机器交接 JSON 规范（`CONTINUE_HERE.json` → `reviews/*.json`）
- **发单方（`CONTINUE_HERE.json` 的 `handoff` 对象）**：
  ```json
  "handoff": {
    "protocol": "plan-a-revised-v2",
    "stage": "1.1",
    "round": 1,
    "kind": "review",
    "owner": "codex",
    "status": "ready_for_review",
    "taskFile": "交付/codex_tasks/1.1-r1.md",
    "candidateBranch": "antigravity/redesign",
    "reviewBranch": "handoff/codex-reviews",
    "reviewPathFormat": "reviews/1.1-r1-<short8>.json",
    "supportedVerdicts": ["PASS", "FIX", "BLOCKED"]
  }
  ```
- **回执方（`origin/handoff/codex-reviews:reviews/<stage>-r<round>-<short8>.json`）**：
  ```json
  {
    "candidateSha": "<40位完整SHA>",
    "stage": "1.1",
    "round": 1,
    "kind": "review",
    "verdict": "PASS",
    "summary": "构建与 10 条核心路线及 390 窄屏全部通过，0 报错 0 告警",
    "deliveryBranch": null,
    "deliverySha": null,
    "blockingIssues": [],
    "nonBlockingNotes": [],
    "metrics": { "buildMs": 2100, "maxChunkKb": 420, "consoleErrors": 0 },
    "untested": ["真机手机", "Safari", "读屏软件", "真实设备听感"]
  }
  ```

### 3. 五大自动化稳定器（防超时、防死循环、省额度）
1. **两段式自动续等（7 分钟 × 2 = 14 分钟）**：云端 VM 单条后台命令约 9 分钟上限，因此 Antigravity 每次轮询固定设为 7 分钟（21 次 × 20 秒）；若首段结束分支仍未更新且无网络错误，静默自动续挂第二段 7 分钟，彻底避免重型构建测试超时断开。
2. **本机幂等状态去重**：本机 Codex 守护脚本以 `${candidateSha}:${stage}:${round}` 为唯一键记录已处理清单（`.codex-processed.json`），哪怕电脑休眠、网络抖动或中途退出重启，都绝不漏检也不重复消耗额度。
3. **2 轮自动熔断机制**：同一小阶段双 AI 自动修补最多往返 **2 轮**；若第 2 轮仍为 `FIX`、或遇到 `BLOCKED`（环境/权限故障）、或触发审美分歧/额外付费/扩大资料范围，立刻暂停交由作者裁决。
4. **经济模型分级策略**：常规 CSS 排版、文档、控件与标准测试小阶段（如 `0.3`、`1.3`、`1.4`、`2.3`、`3.1~3.3`、`4.1~4.3`、`5.3`、`6.3`、`7.1~7.3`、`8.1~8.3`、`9.3`、`10.1~10.2`）推荐用经济档 `flash`；涉及 3D GLSL 着色器、PBR 贴图管线、动画/路由状态机或 WebGL 显存审计的复杂小阶段（`1.1`、`1.2`、`1.5`、`2.1`、`2.2`、`5.1`、`5.2`、`6.1`、`6.2`、`9.2`）自动升级至 `pro`。
5. **每小阶段独立可回滚快照 + 3 分钟《Gate 审核简报》**：每个小阶段通过 Codex `PASS` 后立即执行 `tools/version.py save <快照名>`；到达 Gate 1/2/3/4 时自动压缩输出一页简报（核心前后对比帧索引 + 指标 Diff + 最多 3 个拍板题），让作者 3 分钟完成审核。

---

## 四、全程仅需复制的 6 段核心启动词（其余 34 小阶段均自动流转）

### 启动词 ① · Gate 0（发给 Codex，今天唯一一次手动点火验证）
> 基线已推送。请按修正版 A 对私库 `antigravity/redesign` 分支当前 HEAD 的 `stage=1.0-baseline`、`round=1` 执行独立基础复验（任务单见仓库内 `交付/codex_tasks/1.0-baseline-r1.md`）。请从远端拉取实际最新提交并读取完整 40 位 `candidateSha`，在独立目录构建并抽查核心路线，将唯一机器报告写到 `handoff/codex-reviews` 分支的 `reviews/1.0-baseline-r1-<candidateSha前8位>.json`（包含完整 `candidateSha`、`stage`、`round`、`verdict: PASS|FIX|BLOCKED` 与 `blockingIssues`）并推送。不动 `main` 和 `antigravity/redesign`，不部署。

### 启动词 ② · Gate 0 验通后（发给本机 Codex，一次性启动免传话守护进程）
> `1.0-baseline` 链路已验证自动接回成功。请在你本机非仓库发布路径（严禁修改 `main`）创建一个幂等守护脚本 `codex-handoff-daemon` 并保持运行：
> 1. 每 30 秒执行 `git fetch origin antigravity/redesign`，读取 `origin/antigravity/redesign:CONTINUE_HERE.json` 的 `handoff` 对象与远端 HEAD 的 40 位完整 `candidateSha`。
> 2. 用本机状态文件 `.codex-processed.json` 按 `${candidateSha}:${stage}:${round}` 去重；仅当未处理且 `owner === "codex"` 且 `status === "ready_for_review"` 时触发本机新版 Codex CLI 非交互模式（不使用已移除的 `--full-auto`），读取 `handoff.taskFile` 执行：
>    - 若 `kind === "review"`：在隔离临时目录检出该 `candidateSha`，构建并复验任务单清单，将机器 JSON 推至 `origin/handoff/codex-reviews:reviews/<stage>-r<round>-<short8>.json`；
>    - 若 `kind === "engineering"`：从该 `candidateSha` 切出独立分支 `codex/<stage>-r<round>` 完成工程/测试/后端开发并自测通过，推送该分支，并在上述 JSON 报告中填入 `deliveryBranch` 与 `deliverySha` 推送至 `origin/handoff/codex-reviews`。
> 3. 若发生网络、环境或权限异常，如实写 `verdict: "BLOCKED"` 与错误摘要，严禁触碰 `main` 与 `antigravity/redesign`。写好并启动守护后告诉我「守护已就绪」。

### 启动词 ③ · 自动批次 1（发给 Antigravity，全自动连跑 `0.2 ~ 1.4` 直达 Gate 1）
> `/goal` 本机 Codex 守护已就绪。请以「立体手记」总控兼前端负责人身份，读取 `CONTINUE_HERE.json` 与 `交付/总控与双AI自动化协作总流程.md`，留在 `antigravity/redesign` 分支，按《卷一》连续自动推进【自动批次 1：`0.2` 自动化验收引擎（派单给 Codex）→ `0.3` 全站设计系统 Token → `1.1` 左页肌理/书沟 AO/切口纸叠 → `1.2` 全时段光影物理统一 → `1.3` 零开销窗影/台灯呼吸 → `1.4` 390/360 窄屏重平衡】。
>
> 每个小阶段都严格执行完整闭环：按卷一规范实现（`0.2` 发 `kind=engineering` 任务单审阅合入）→ 本地构建与 `tools/site_audit.py` 实测 → 推送短任务单至 `antigravity/redesign` → 两段式轮询（7 分钟×2）自动接回 Codex JSON 报告 → 若 `FIX` 自主修复重推（最多 2 轮）→ `PASS` 后保存阶段快照并自动进入下一小阶段。全部完成后产出《Gate1 审核简报》并停在 **Gate 1** 等我拍板首页版式及是否启用 `1.5` Blender 重烘。遇 `BLOCKED` 或 2 轮未过则暂停汇报。保留 `main`，不部署，中文回复。

### 启动词 ④ · 自动批次 2（Gate 1 拍板后发给 Antigravity，全自动连跑 `2.1 ~ 4.3` 直达 Gate 2）
> `/goal` Gate 1 审定意见：首页版式最终定为【融合候选 / 实物手记 / 编辑式手记（留一个）】，1.5 Blender 离线重烘【跳过 / 启用，.blend 路径：...】。请按《卷二》留在 `antigravity/redesign` 分支连续自动推进【自动批次 2：（如启用则先做 1.5）→ `2.1` 首页开卡 72% 黄金接棒 → `2.2` 独立 3D 手记 `BookScenePreview` 翻新 → `2.3` 动效与贴纸物理统一 → `3.1` 全 12 篇出版级中文正文与纸纤维 → `3.2` 配图与活版「文字卡」 → `3.3` `FirstVisitCard` 引导卡 → `4.1` 星图麻线重构 → `4.2` 根治散页/贴纸重叠 → `4.3` 目录书目化】。
>
> 每小阶段均与本机 Codex 守护自动完成「推送任务单 → 两段式轮询接回 → 必要自修（最多 2 轮）→ 保存独立快照」，全部通过后产出《Gate2 审核简报》并停在 **Gate 2** 等我中期审核。保留 `main`，不部署，中文回复。

### 启动词 ⑤ · 自动批次 3（Gate 2 放行后发给 Antigravity，全自动连跑 `5.1 ~ 8.3` 直达 Gate 3）
> `/goal` Gate 2 整体通过【若有微调意见可附 1–2 句，无则删此括号】。请按《卷三》与《卷四》留在 `antigravity/redesign` 分支连续自动推进【自动批次 3：`5.1` 复用 `v13/` PBR 贴图升级六空间房间 → `5.2` 六物件镜头与桌面默认展开 3D → `5.3` 六空间文字侧与 390 顶栏零裁切 → `6.1` 图板织物纽带与纸牌各向异性锐化 → `6.2` 155 份档案检索与实体带双向联动 → `6.3` 根治 390 孤字换行与事件档案卡精修 → `7.1` 近况作品杂志专栏化 → `7.2` 全局搜索高亮与空态 → `7.3`「问路」`a34-lookup` 翻新 → `8.1` 自然声景淡入与 404 容错 → `8.2` 全站时钟光照与 `theme-color` 联动 → `8.3` 无 JS 纯文字页 `stories.html`、许可页与打印样式】。
>
> 每小阶段均与本机 Codex 守护自动闭环复验并保存独立快照，全部通过后产出《Gate3 审核简报》并停在 **Gate 3** 等我整站功能过目。保留 `main`，不部署，中文回复。

### 启动词 ⑥ · 自动批次 4（Gate 3 放行后发给 Antigravity，全自动连跑 `9.1 ~ 10.2` 直达 Gate 4 终审）
> `/goal` Gate 3 整体通过【若有微调意见可附 1–2 句，无则删此括号】。请按《卷五》留在 `antigravity/redesign` 分支连续自动推进【自动批次 4：`9.1` 派单 Codex 操刀 Vite 分包瘦身消灭 >500kB 告警 → `9.2` 省流友好空闲预取与 4 个 WebGL 场景显存零泄漏压测 → `9.3` 五类破坏性故障注入全链路验收 → `10.1` WCAG AA 对比度全检与零鼠标纯键盘漫游 → `10.2` 公开数据防篡改比对、终极前后对照图集与 `终版候选_V16` 封包】。
>
> 全部通过并收到 Codex 终审 `PASS` 后，保存并校验快照 `终版候选_V16`，输出《Gate4 终审与发布授权简报》（含完整 SHA256、与 `远程起点` 量化对比、以及 5 分钟真机/Safari/读屏手测清单）并更新 `CONTINUE_HERE.json`，绝不合并 `main` 或公网部署，停在 **Gate 4** 等我最终审定授权。中文回复。
