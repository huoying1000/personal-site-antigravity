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
    "codexModel": "gpt-6.2-sol",
    "codexReasoningEffort": "medium",
    "codexFallbackChain": ["gpt-6.2-sol", "gpt-6.1-sol", "default"],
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
    "execution": {
      "requestedModel": "gpt-6.2-sol",
      "actualModel": "gpt-6.2-sol",
      "requestedEffort": "medium",
      "actualEffort": "medium",
      "sessionId": "<codex-thread-id>",
      "durationSec": 94,
      "usage": {
        "inputTokens": 48200,
        "cachedInputTokens": 31000,
        "outputTokens": 3850
      }
    },
    "untested": ["真机手机", "Safari", "读屏软件", "真实设备听感"]
  }
  ```

### 3. 六大自动化稳定器（防超时、防死循环、控额度、可审计）
1. **两段式自动续等（7 分钟 × 2 = 14 分钟）**：云端 VM 单条后台命令约 9 分钟上限，因此 Antigravity 每次轮询固定设为 7 分钟（21 次 × 20 秒）；若首段结束分支仍未更新且无网络错误，静默自动续挂第二段 7 分钟，彻底避免重型构建测试超时断开。
2. **本机幂等状态去重**：本机 Codex 守护脚本以 `${candidateSha}:${stage}:${round}` 为唯一键记录已处理清单（`.codex-processed.json`），哪怕电脑休眠、网络抖动或中途退出重启，都绝不漏检也不重复消耗额度。
3. **2 轮自动熔断机制**：同一小阶段双 AI 自动修补最多往返 **2 轮**；若第 2 轮仍为 `FIX`、或遇到 `BLOCKED`（环境/权限/额度故障）、或触发审美分歧/额外付费/扩大资料范围，立刻暂停交由作者裁决。
4. **双端经济模型分级与自动降级**：Antigravity 与 Codex 均按小阶段难度分层用模（详见第四节 34 小阶段全表）；Codex 守护按 `codexModel` + `codexReasoningEffort` 调用，若当前账号套餐或 CLI 版本无首推模型则按 `codexFallbackChain` 自动平滑降级并如实回写 `actualModel`。
5. **额度告急自动刹车（零额外付费护栏）**：守护脚本捕获 `rate limit` / `usage limit` 报错时，严禁循环重试，直接写 `verdict: "BLOCKED"`（原因 `codex_quota_limit`）并停手；Antigravity 收到后立即暂停等额度重置或作者指示。
6. **每小阶段独立可回滚快照 + 3 分钟《Gate 审核简报》（含 Token 账单）**：每个小阶段通过 Codex `PASS` 后立即执行 `tools/version.py save <快照名>`；到达 Gate 1/2/3/4 时自动压缩输出一页简报（核心前后对比帧索引 + 指标 Diff + **本批次 Codex 实际模型/强度/耗时/Token 消耗汇总表** + 最多 3 个拍板题），让作者 3 分钟完成审核。

---

## 四、全 34 小阶段 Codex 模型与推理强度配置矩阵

### 1. Codex CLI 官方模型与强度调用规范（基于 2026-12 最新 Codex 体系）
- **命令行传参方式**（不使用已移除的 `--full-auto`）：
  ```bash
  codex exec -m <model> -c 'model_reasoning_effort="<effort>"' --json ...
  ```
  - 推理强度 CLI 配置值与客户端界面对应关系：`low`（客户端显示 `Light`） / `medium`（`Medium`） / `high`（`High`） / `xhigh`（`Extra High`）。
  - **严格禁开规则**：全流程 **默认不启用 `Max` 与 `Ultra`（多子代理并发）**，避免单次复验无谓成倍消耗 5 小时/每周配额；仅当同一小阶段进入第 2 轮 `FIX` 且根因隐蔽时，允许将当前强度临时上调一档（如 `medium → high`）。
- **四级档位与自动降级链**（不同 ChatGPT 套餐或 CLI 版本可用模型存在差异；注：使用 `gpt-6.2-*` 需本机 Codex CLI `>= 0.166.0`，可用 `codex --version` 核对）：
  - **L1 轻检经济档**：`gpt-6-luna` + `medium`（降级链：`["gpt-6-luna", "gpt-6.1-sol", "default"]`）——用于规则清晰、脚本断言为主的 CSS/文案/纯静态/基础路线复验，速度最快、最省额度。
  - **L2 主力均衡档**：`gpt-6.2-sol` + `medium`（降级链：`["gpt-6.2-sol", "gpt-6.1-sol", "default"]`）——主力日常代码与多路线/WebGL/视觉指标复验，单 Token 信用点低于 Astra。
  - **L3 深度逻辑档**：`gpt-6.2-sol` + `high`（降级链：`["gpt-6.2-sol", "gpt-6.1-sol", "default"]`）——用于状态机竞态、155 条大数据联动、五类破坏性故障注入、WCAG 对比度与键盘焦点总检。
  - **L4 旗舰工程/终审档**：`gpt-6.2-astra` + `high`（降级链：`["gpt-6.2-astra", "gpt-6-astra", "gpt-6.2-sol", "gpt-6.1-sol", "default"]`）——**全程仅 4 个核心关口使用**（`0.2` 造验收引擎、`9.1` Vite 分包重构、`9.2` 4 场景显存压测、`10.2` V16 终审防篡改封包）。

### 2. 全 34 个小阶段逐项模型与强度对照表

| 批次 | 小阶段 | 核心任务摘要 | Codex 任务类型 | Antigravity 建议档位 | Codex 推荐模型 (`-m`) | Codex 推理强度 (`effort`) | 第 2 轮 `FIX` 升档策略 | 选档理由（质量 vs 额度平衡） |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gate 0 | `0.1` | `1.0-baseline` 链路点火与守护落地（**已完成**） | `review` | `flash` | `gpt-6.2-sol` | `low` | —（已通过） | 已实测两轮闭环通过 |
| 批次 1 | `0.2` | 编写 `tools/site_audit.py` 自动化视觉/性能验收引擎 | **`engineering`** | `pro` | **`gpt-6.2-astra`** | **`high`** | 保持 `astra/high` | 后续 32 阶段共同底座，需一次写稳 Playwright/裁图/断言 |
| 批次 1 | `0.3` | 全站设计系统 `design-tokens.css` 与 CSS 清理 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 纯 CSS Token 映射与常规构建/路线回归，极省额度 |
| 批次 1 | `1.1` | 书本左页肌理、书沟物理 AO、切口纸叠 | `review` | `pro` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 涉及 Three.js 着色器与 560×380 像素裁图核验 |
| 批次 1 | `1.2` | 全 5 时段时钟光影物理统一与接缝色温消除 | `review` | `pro` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 需核对 5 时段 RGB 跳变与光源投影对齐 |
| 批次 1 | `1.3` | 零开销窗影慢曳 & 台灯微呼吸 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 重点验证纯 CSS 合成、零 WebGL 重绘与 `reduced-motion` |
| 批次 1 | `1.4` | 390/360 窄屏首屏重平衡与 Gate 1 关口核验 | `review` | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | Gate 1 前总检 390/360 热区、三模式对照与零重叠 |
| 可选 | `1.5` | （可选）Blender 离线重烘环境底板与木纹 | `review` | `pro` | `gpt-6.2-sol` | `high` | 升至 `gpt-6.2-astra/high` | 需严查烘培贴图体积、透明通道与旧版无损回退 |
| 批次 2 | `2.1` | 首页开卡 72% 黄金接棒与中途打断状态机 | `review` | `pro` | `gpt-6.2-sol` | **`high`** | 升至 `gpt-6.2-astra/high` | 涉及路由/动画异步竞态、连点打断与焦点回归 |
| 批次 2 | `2.2` | 独立 3D 手记 `BookScenePreview` 翻新 | `review` | `pro` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 核验 `book-p110.glb` DPR、阴影与销毁释放 |
| 批次 2 | `2.3` | 全站动效物理曲线、页角卷曲与贴纸手感 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 动效曲线与减弱动态无障碍边界检查 |
| 批次 2 | `3.1` | 全 12 篇出版级中文阅读与道林纸纤维 | `review` | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 重点严查 P110/P105 390 返回滚动与焦点（防晚注入 CSS） |
| 批次 2 | `3.2` | 配图 `SlotImage` 与活版「文字卡」兜底 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 图片加载失败回退与插画色调常规复验 |
| 批次 2 | `3.3` | `FirstVisitCard` 首访引导卡与阅读关联路径 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 首访/回访存储读写与零阻断关闭验证 |
| 批次 2 | `4.1` | 星图 `Atlas` 手工麻线美学重构 | `review` | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | SVG 连线坐标、390 紧凑排布与节点联动核查 |
| 批次 2 | `4.2` | 散页 `.scatter-stage` 防重叠根治与贴纸 `P102` | `review` | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 须做 DOM BoundingBox 碰撞零重叠断言 |
| 批次 2 | `4.3` | 目录 `.story-index` 书目化与 Gate 2 关口核验 | `review` | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | Gate 2 前整批阅读/散页/星图联合回归 |
| 批次 3 | `5.1` | 复用已核 `v13/` PBR 贴图升级 `room-c2.glb` | `review` | `pro` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 核对素材来源合规、Three.js 贴图加载与 0 报错 |
| 批次 3 | `5.2` | 六物件镜头构图与桌面端默认展开 3D 房间 | `review` | `pro` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 6 个空间热点切换、镜头切换与移动端兼容验证 |
| 批次 3 | `5.3` | 六空间文字侧编排与 390 顶栏零截断 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 390/360 顶栏水平溢出与文字列表可达性检查 |
| 批次 3 | `6.1` | 3D 图板织物纽带、软木底板与纸牌各向异性 | `review` | `pro` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | WebGL 织物/橡木材质与 2× DPR 清晰度复验 |
| 批次 3 | `6.2` | 155 份档案双向高亮联动与浏览性能优化 | `review` | `pro` | `gpt-6.2-sol` | **`high`** | 升至 `gpt-6.2-astra/high` | 155 份数据高频筛选、Canvas/DOM 双向同步与卡顿审计 |
| 批次 3 | `6.3` | 根治 390 孤字换行与事件档案卡精修 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 390 孤字换行断言 + 两条已核事件锚点定位检查 |
| 批次 3 | `7.1` | 近况作品 `ContentLayer` 杂志专栏化 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 排版与统一返回语境常规回归 |
| 批次 3 | `7.2` | 全局搜索 `GlobalSearch` 与安全 `<mark>` 高亮 | `review`（可切 `engineering`） | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 审查零 XSS（禁 `innerHTML`）、匹配准确率与空态体验 |
| 批次 3 | `7.3` | 「问路」`a34-lookup`（`?ask=1`）全面翻新 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 深链参数、索引命中与键盘可达性常规核验 |
| 批次 3 | `8.1` | 自然声景淡入淡出与 404 静默容错 | `review` | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | 严查首访静音底线、音频 404 不报错与用户开启切换 |
| 批次 3 | `8.2` | 全站时钟光照跨页同步与 `theme-color` 联动 | `review` | `flash` | `gpt-6-luna` | `medium` | 升至 `gpt-6.2-sol/medium` | 跨路由状态持久化与浏览器顶栏主题色核验 |
| 批次 3 | `8.3` | 无 JS `stories.html`、许可页与打印样式（Gate 3） | `review` | `flash` | `gpt-6.2-sol` | `medium` | 升至 `gpt-6.2-sol/high` | Gate 3 前全站功能、无 JS 静态页与 `@media print` 复验 |
| 批次 4 | `9.1` | Vite 生产分包瘦身（彻底消灭 >500kB 告警） | **`engineering`** | `pro` | **`gpt-6.2-astra`** | **`high`** | 保持 `astra/high` | Rollup/Vite 拆包重构与依赖图分析，严防循环引用或白屏 |
| 批次 4 | `9.2` | 空闲温和预取与 4 场景 WebGL 显存零泄漏压测 | `review` | `pro` | **`gpt-6.2-astra`** | **`high`** | 保持 `astra/high` | 跨 4 个 `WebGLRenderer` 反复切换的显存与上下文泄漏深审 |
| 批次 4 | `9.3` | 五类破坏性故障注入全链路验收 | `review` | `flash` | `gpt-6.2-sol` | **`high`** | 升至 `gpt-6.2-astra/high` | WebGL 禁用/断网/坏存储/缺图/非法深链五重破坏性实测 |
| 批次 4 | `10.1` | WCAG AA 对比度全检与零鼠标纯键盘漫游 | `review` | `flash` | `gpt-6.2-sol` | **`high`** | 升至 `gpt-6.2-astra/high` | 自动化对比度计算、焦点陷阱与可访问性树审计 |
| 批次 4 | `10.2` | 公开数据防篡改比对与 `终版候选_V16` 终审（Gate 4） | `review` | `pro` | **`gpt-6.2-astra`** | **`high`** | 保持 `astra/high` | 终审总关：逐字节核对公开数据、0 调试残留、0 告警与 SHA256 封包 |

> **配额分布总览**：34 个小阶段中，**10 个**走最省额度的 `gpt-6-luna (medium)`，**15 个**走均衡档 `gpt-6.2-sol (medium)`，**5 个**走深度逻辑档 `gpt-6.2-sol (high)`，**仅 4 个最核心工程/压测/终审关口**启用旗舰 `gpt-6.2-astra (high)`（含 `0.1` 已完成）。整体兼顾工程可靠性与 ChatGPT 订阅配额耐久度。

---

## 五、如何在 ChatGPT 客户端 / 本机实时看见 Codex 在工作 & 检查额度消耗

### 1. 先讲清关键区别：为什么 `codex exec` 不会出现在普通 ChatGPT 聊天列表？
- **ChatGPT 网页端（`chatgpt.com`）普通 Chat 列表**：**不会显示**本机终端里运行的 `codex exec` 任务（网页侧栏只同步云端普通 Chat 与 Codex Cloud 任务）。
- **ChatGPT 桌面客户端（Windows/macOS 统一版，已将原 Codex App 合并为左侧 `Codex` 视图）**：
  - 在桌面端里手动发起的交互式 Codex 对话会显示在 **Codex 侧栏**；
  - 但后台守护脚本通过 **`codex exec`（非交互模式）** 启动的自动化任务标记为 `source: "exec"`，**桌面端默认会过滤隐藏**，避免把侧栏刷屏（部分版本需先将本机项目目录加入桌面端 Projects，且不会同步进普通 ChatGPT 聊天记录）。
- 因此，想**100% 实时看见 Codex 确实在干活**，同时在 **ChatGPT 客户端里核对真实消耗**，请用下面 **四重监控组合**：

### 2. 四重实时可见性与额度核查入口

| 监控目的 | 具体操作路径 | 你能直接看到什么 |
| --- | --- | --- |
| **① 在 ChatGPT 客户端里核对总配额、重置时间与按模型消耗** | **桌面客户端（推荐）**：打开 ChatGPT Desktop → 左侧切换 **Codex** → **Settings（设置）** → **Usage & billing（用量与计费）** → **Analytics（分析）**。<br/>**网页端 / 个人套餐**：打开 `chatgpt.com` → **Settings → Usage**，或直接访问 `chatgpt.com/codex/settings/usage`。 | 1. **5 小时滚动额度 & 每周限额（5-hour & weekly limits）** 剩余百分比与下次重置时间；<br/>2. **Usage history → By model**：直接核对本次是否真的按计划调用了 `gpt-6-luna` / `gpt-6.2-sol` / `gpt-6.2-astra`；<br/>3. **Top chats → Credits used**：展开单条高耗任务查看其模型与推理强度（如有）。 |
| **② 在本机 CLI 一键查当前配额剩余** | 任意新开一个 Windows 终端，进入仓库目录运行 `codex`，输入 `/status` 回车。 | 立刻打印当前登录账号、默认模型，以及实时的 **5 小时 / 每周额度进度条与重置倒计时**。 |
| **③ 实时“监工屏”：亲眼看见本机 Codex 正在执行哪一阶段** | 1. 保持本机守护进程 `codex-handoff-daemon` 在一个可随时切出查看的 Windows Terminal 窗口运行；<br/>2. 脚本调用 `codex exec --json` 并实时将进度打印到终端与 `codex-daemon.log`（显示：`[时间] 接单 stage=1.1 r1 | model=gpt-6.2-sol effort=medium | 正在构建/跑 Chrome 回归... | 完成 verdict=PASS 耗时 94s Tokens=48.2k/3.8k`）；<br/>3. 可选开启 Windows 桌面右下角 Toast 通知（每轮完成弹一条）；<br/>4. 事后想回放某次自动化任务的完整思考与命令记录：终端运行 `codex resume --all --include-non-interactive`，或直接查看 `%USERPROFILE%\.codex\sessions\` 下的 `.jsonl` 原始会话日志。 | 每一秒都能确认守护活着、正在跑哪个 SHA、调用了什么模型/强度、当前卡在哪一步；彻底告别“黑盒盲等”。 |
| **④ 在 GitHub 仓库与每轮《Gate 简报》中审阅精确 Token 账单** | 1. 查看私有仓库 `handoff/codex-reviews` 分支最新 `reviews/<stage>-r<round>-<short8>.json` 的 `execution` 字段；<br/>2. 每次到达 **Gate 1~4** 时，直接看 Antigravity 自动汇总的《Gate 审核简报》。 | 逐阶段精确留档 `requestedModel`、`actualModel`、`actualEffort`、`sessionId`、`durationSec` 及 `inputTokens / cachedInputTokens / outputTokens` 累计账单，永久可追溯。 |

### 3. 零额外付费自检清单（重要）
- **确认走订阅内含额度，不扣按量 API 钱**：ChatGPT Plus / Pro / Business 套餐的 **ChatGPT Work 与 Codex 共享内含额度池**。请确保启动守护的终端环境变量中**没有**设置 `OPENAI_API_KEY` 或 `CODEX_API_KEY`（可用 `echo $env:OPENAI_API_KEY` 确认为空），并在 ChatGPT 的 **Settings → Usage** 中确认未购买/未开启自动扣费 Credits。
- **防空转规则**：如果某天 5 小时额度见底，本机守护捕获限流后会自动写入 `verdict: "BLOCKED"` 并停手，Antigravity 同步暂停汇报，等你查看 `Settings → Usage` 确认重置后再一句继续即可。

---

## 六、全程仅需复制的 6 段核心启动词（其余 34 小阶段均自动流转）

### 启动词 ① · Gate 0（发给 Codex，已完成可跳过）
> 基线已推送。请按修正版 A 对私库 `antigravity/redesign` 分支当前 HEAD 的 `stage=1.0-baseline`、`round=1` 执行独立基础复验（任务单见仓库内 `交付/codex_tasks/1.0-baseline-r1.md`）。请从远端拉取实际最新提交并读取完整 40 位 `candidateSha`，在独立目录构建并抽查核心路线，将唯一机器报告写到 `handoff/codex-reviews` 分支的 `reviews/1.0-baseline-r1-<candidateSha前8位>.json`（包含完整 `candidateSha`、`stage`、`round`、`verdict: PASS|FIX|BLOCKED` 与 `blockingIssues`）并推送。不动 `main` 和 `antigravity/redesign`，不部署。

### 启动词 ② · Gate 0 验通后（发给本机 Codex，一次性启动带模型分级与实时监工看板的守护进程）
> `1.0-baseline` 链路已验证自动接回成功。请先核对本机 `codex --version` 和可用模型列表，然后在我本机非仓库发布路径（严禁修改 `main`，且不设置 `OPENAI_API_KEY`，只复用已登录 ChatGPT 套餐额度）创建一个幂等守护脚本 `codex-handoff-daemon` 并保持在前台终端窗口运行：
> 1. 每 30 秒执行 `git fetch origin antigravity/redesign`，读取 `origin/antigravity/redesign:CONTINUE_HERE.json` 的 `handoff` 对象与远端 HEAD 的 40 位完整 `candidateSha`。
> 2. 用本机状态文件 `.codex-processed.json` 按 `${candidateSha}:${stage}:${round}` 去重；仅当未处理且 `owner === "codex"` 且 `status === "ready_for_review"` 时触发任务。
> 3. **模型与推理强度调度**：读取 `handoff.codexModel`（缺省 `gpt-6.2-sol`）、`handoff.codexReasoningEffort`（缺省 `medium`）和 `handoff.codexFallbackChain`，使用新版非交互命令 `codex exec -m <model> -c 'model_reasoning_effort="<effort>"' --json`（不使用已移除的 `--full-auto`；默认不开 `Max`/`Ultra`）。若首推模型不被当前套餐/CLI 支持，按降级链依次回退至可用模型。
> 4. **实时可见性与日志**：终端窗口实时打印当前轮询心跳、接单的 `stage/round/SHA`、实际使用的 `model/effort`、正在执行的子步骤、完成耗时与从 `--json` 的 `turn.completed` 事件解析出的 Token 用量，并同步写入 `codex-daemon.log`（每完成一轮可弹一次 Windows 桌面通知）。
> 5. **执行与回执**：
>    - 若 `kind === "review"`：在隔离临时目录检出该 `candidateSha`，按 `handoff.taskFile` 构建并复验，将机器 JSON 推至 `origin/handoff/codex-reviews:reviews/<stage>-r<round>-<short8>.json`；
>    - 若 `kind === "engineering"`：从该 `candidateSha` 切出独立分支 `codex/<stage>-r<round>` 完成工程/测试/后端开发并自测通过，推送该分支，并在 JSON 报告中填入 `deliveryBranch` 与 `deliverySha`。
>    - 报告必须包含 `execution` 对象（`requestedModel`、`actualModel`、`requestedEffort`、`actualEffort`、`sessionId`、`durationSec`、`usage: { inputTokens, cachedInputTokens, outputTokens }`）。
> 6. **异常与额度刹车**：若遇到限流/配额耗尽（rate limit / usage limit）、网络或环境异常，严禁死循环重试，立即如实写入 `verdict: "BLOCKED"` 与错误摘要并停止本轮处理。严禁触碰 `main` 与 `antigravity/redesign`。写好并启动守护后告诉我「守护已就绪」以及你本机实测可用的模型清单。

### 启动词 ③ · 自动批次 1（发给 Antigravity，全自动连跑 `0.2 ~ 1.4` 直达 Gate 1）
> `/goal` 本机 Codex 守护已就绪。请以「立体手记」总控兼前端负责人身份，读取 `CONTINUE_HERE.json` 与 `交付/总控与双AI自动化协作总流程.md`，留在 `antigravity/redesign` 分支，按《卷一》连续自动推进【自动批次 1：`0.2` 自动化验收引擎（派单给 Codex）→ `0.3` 全站设计系统 Token → `1.1` 左页肌理/书沟 AO/切口纸叠 → `1.2` 全时段光影物理统一 → `1.3` 零开销窗影/台灯呼吸 → `1.4` 390/360 窄屏重平衡】。
>
> 每个小阶段都严格执行完整闭环：按卷一规范实现（`0.2` 发 `kind=engineering` 任务单审阅合入）→ 本地构建与 `tools/site_audit.py` 实测 → 按总流程第四节模型/强度矩阵在 `CONTINUE_HERE.json` 写入 `codexModel` / `codexReasoningEffort` 并推送短任务单至 `antigravity/redesign` → 两段式轮询（7 分钟×2，使用显式 refspec）自动接回 Codex JSON 报告 → 若 `FIX` 自主修复重推（最多 2 轮，第 2 轮按表升档）→ `PASS` 后保存阶段快照并自动进入下一小阶段。全部完成后产出《Gate1 审核简报》（含本批次 Codex 模型/强度/Token 消耗账单）并停在 **Gate 1** 等我拍板首页版式及是否启用 `1.5` Blender 重烘。遇 `BLOCKED`（含额度告急）或 2 轮未过则暂停汇报。保留 `main`，不部署，中文回复。

### 启动词 ④ · 自动批次 2（Gate 1 拍板后发给 Antigravity，全自动连跑 `2.1 ~ 4.3` 直达 Gate 2）
> `/goal` Gate 1 审定意见：首页版式最终定为【融合候选 / 实物手记 / 编辑式手记（留一个）】，1.5 Blender 离线重烘【跳过 / 启用，.blend 路径：...】。请按《卷二》留在 `antigravity/redesign` 分支连续自动推进【自动批次 2：（如启用则先做 1.5）→ `2.1` 首页开卡 72% 黄金接棒 → `2.2` 独立 3D 手记 `BookScenePreview` 翻新 → `2.3` 动效与贴纸物理统一 → `3.1` 全 12 篇出版级中文正文与纸纤维 → `3.2` 配图与活版「文字卡」 → `3.3` `FirstVisitCard` 引导卡 → `4.1` 星图麻线重构 → `4.2` 根治散页/贴纸重叠 → `4.3` 目录书目化】。
>
> 每小阶段均按总流程第四节模型/强度矩阵派单，与本机 Codex 守护自动完成「推送任务单 → 两段式轮询接回 → 必要自修（最多 2 轮）→ 保存独立快照」，全部通过后产出《Gate2 审核简报》（含本批次 Codex 模型/Token 账单）并停在 **Gate 2** 等我中期审核。保留 `main`，不部署，中文回复。

### 启动词 ⑤ · 自动批次 3（Gate 2 放行后发给 Antigravity，全自动连跑 `5.1 ~ 8.3` 直达 Gate 3）
> `/goal` Gate 2 整体通过【若有微调意见可附 1–2 句，无则删此括号】。请按《卷三》与《卷四》留在 `antigravity/redesign` 分支连续自动推进【自动批次 3：`5.1` 复用 `v13/` PBR 贴图升级六空间房间 → `5.2` 六物件镜头与桌面默认展开 3D → `5.3` 六空间文字侧与 390 顶栏零裁切 → `6.1` 图板织物纽带与纸牌各向异性锐化 → `6.2` 155 份档案检索与实体带双向联动 → `6.3` 根治 390 孤字换行与事件档案卡精修 → `7.1` 近况作品杂志专栏化 → `7.2` 全局搜索高亮与空态 → `7.3`「问路」`a34-lookup` 翻新 → `8.1` 自然声景淡入与 404 容错 → `8.2` 全站时钟光照与 `theme-color` 联动 → `8.3` 无 JS 纯文字页 `stories.html`、许可页与打印样式】。
>
> 每小阶段均按总流程第四节模型/强度矩阵派单，与本机 Codex 守护自动闭环复验并保存独立快照，全部通过后产出《Gate3 审核简报》（含本批次 Codex 模型/Token 账单）并停在 **Gate 3** 等我整站功能过目。保留 `main`，不部署，中文回复。

### 启动词 ⑥ · 自动批次 4（Gate 3 放行后发给 Antigravity，全自动连跑 `9.1 ~ 10.2` 直达 Gate 4 终审）
> `/goal` Gate 3 整体通过【若有微调意见可附 1–2 句，无则删此括号】。请按《卷五》留在 `antigravity/redesign` 分支连续自动推进【自动批次 4：`9.1` 派单 Codex 操刀 Vite 分包瘦身消灭 >500kB 告警 → `9.2` 省流友好空闲预取与 4 个 WebGL 场景显存零泄漏压测 → `9.3` 五类破坏性故障注入全链路验收 → `10.1` WCAG AA 对比度全检与零鼠标纯键盘漫游 → `10.2` 公开数据防篡改比对、终极前后对照图集与 `终版候选_V16` 封包】。
>
> 全部通过并收到 Codex 终审 `PASS` 后，保存并校验快照 `终版候选_V16`，输出《Gate4 终审与发布授权简报》（含完整 SHA256、与 `远程起点` 量化对比、全 34 阶段 Codex 模型/Token 消耗总账单，以及 5 分钟真机/Safari/读屏手测清单）并更新 `CONTINUE_HERE.json`，绝不合并 `main` 或公网部署，停在 **Gate 4** 等我最终审定授权。中文回复。
