# 卷一 · Phase 0–1：双 AI 工程基建、设计系统重构与首页三维书桌电影级重塑

> **本卷覆盖**：`Phase 0`（`0.1`、`0.2`、`0.3`）与 `Phase 1`（`1.1`、`1.2`、`1.3`、`1.4`、`1.5`），共 **8 个小阶段**。  
> **终审关口**：`Gate 0`（一次性链路点火与本机 Codex 守护就绪）→ 自动连跑 `0.2 ~ 1.4` → **`Gate 1`（作者首次集中审定：拍板首页版式 + 决定是否做 1.5 Blender 重烘）**。  
> **核心目标**：先建立永不冲突的双 AI 自动化流水线、视觉/性能度量引擎与全站统一设计 Token；再把访客第一眼看到的「三维书桌」从可运行的 V15 技术原型跃升为接近 `参考/图/01_已选午后纸木.png` 级别的可信纸木空间。

---

## Phase 0 · 双 AI 协作基建、自动化验收引擎与全站设计 Token 底座

### 小阶段 0.1：`1.0-baseline` 链路点火与本机 Codex 幂等守护进程落地

- **阶段定位**：全自动化协作的「发动机点火」。跑通一次「Antigravity 推候选与短任务单 → 本机 Codex 独立构建复验并写回 `handoff/codex-reviews` → Antigravity 网页端自动轮询接回」，随后在作者本机部署一次性的幂等守护进程，彻底消除后续 33 个小阶段中作者的人工复制粘贴与跨页传话。
- **涉及文件与分支**：
  - 候选分支：`antigravity/redesign`（`CONTINUE_HERE.json`、`交付/codex_tasks/1.0-baseline-r1.md`）
  - 审查分支：`handoff/codex-reviews`（`reviews/1.0-baseline-r1-<short8>.json`）
  - 本机工作区（不提交至 `main`）：`codex-handoff-daemon`（含本机状态文件 `.codex-processed.json`）
- **双 AI 分工**：
  - **Antigravity**：发布任务单与完整 40 位 `candidateSha`，启动两段式限时轮询（7 分钟 × 2）自动接回 JSON 报告，核对 `candidateSha / stage / round / verdict` 并在网页会话回报「已自动接回」。
  - **Codex CLI**：在独立目录检出 `candidateSha`，完成构建与基础路线抽查，推送唯一机器报告；链路通过后在本机启动 30 秒周期幂等守护，自动响应后续所有 `kind=review` 与 `kind=engineering` 任务单。
- **关键工程规范**：
  1. 严格禁止双写同一分支：Antigravity 独占 `antigravity/redesign` 与 `CONTINUE_HERE.json`；Codex 复验独占 `handoff/codex-reviews`，写代码独占 `codex/<stage>-r<round>`。
  2. 幂等去重键必须为 `${candidateSha}:${stage}:${round}`，而非简单的 `LOCAL != REMOTE` 比较；守护进程中途异常退出重启后，必须自动补跑未记录完成的任务。
  3. 本机 Codex 非交互调用不得使用新版已移除的 `--full-auto` 参数，按本机 `codex exec --help` 实际支持参数执行。
  4. `verdict` 严格三态：`PASS`（通过，进下一小阶段）、`FIX`（代码问题，附文件/行号/复现步，最多自动往返 2 轮）、`BLOCKED`（环境/网络/权限/超时阻塞，触发熔断交由作者处理）。
- **建议 Skill**：`context-checkpoint`、`github`、`web-acceptance`。
- **建议模型**：`flash`（流程协议与脚本落地，经济档足够）。
- **验收标准**：Antigravity 同一网页会话成功自动输出「已自动接回」及匹配 `candidateSha`；本机守护进程持续稳定运行且在空闲时零错误日志。

#### 完整执行提示词（0.1 · 发给 Antigravity 接回并转入 0.2）

> 请以「立体手记」总控兼前端负责人身份，读取项目根 `START_HERE.md`、`AGENTS.md`、`CONTINUE_HERE.json` 与 `交付/总控与双AI自动化协作总流程.md`，保持当前分支为 `antigravity/redesign`（绝不修改 `main`，不执行公网部署）。本轮请调用 `context-checkpoint`、`github`、`web-acceptance` 三个 Skill，执行「整站全面跃升总规划 · 小阶段 0.1：`1.0-baseline` 链路接回确认与双 AI 自动化切换」。
>
> 请按以下精确步骤执行：
> 1. 立即执行 `git ls-remote --heads origin handoff/codex-reviews` 检查 Codex 审查分支是否已存在。若尚未出现，请启动两段式后台轮询（每 20 秒检查一次，首段 7 分钟；若无网络/权限报错则自动静默续等第二段 7 分钟，共 14 分钟），等待 `origin/handoff/codex-reviews` 中与 `antigravity/redesign` 当前已推送提交匹配的 `reviews/1.0-baseline-r1-<short8>.json`（兼容最新 HEAD 及上一笔 `7daa9b0c` / `0afde2d6`）。
> 2. 读取到报告后，严格校验 JSON 中的 40 位完整 `candidateSha`、`stage === "1.0-baseline"`、`round === 1` 与 `verdict` 字段。确认完全匹配后，在当前会话首行明确输出 **「已自动接回」**、对应完整 `candidateSha`、以及 Codex 返回的 `verdict`、`summary`、`blockingIssues` 与 `untested`。
> 3. 分类处理结果：
>    - 若 `verdict === "PASS"`：更新 `CONTINUE_HERE.json` 记录链路验证通过、完整报告摘要与审查提交 SHA，将状态推进至待启动 `0.2`，并输出发给本机 Codex 的一次性「幂等守护进程搭建词」供作者启动免传话闭环。
>    - 若 `verdict === "FIX"`：逐条分析 `blockingIssues`，自主定位源码修复、在 `site/` 重新 `npm run build` 并本机 Chromium 复验通过后，保存快照、提交并推送 `round=2` 至 `antigravity/redesign`，同时写入 `交付/codex_tasks/1.0-baseline-r2.md` 并再次挂起自动轮询接回。
>    - 若 `verdict === "BLOCKED"` 或 14 分钟超时：严禁把环境问题当代码修改，完整记录错误日志、网络回执与等待状态至 `CONTINUE_HERE.json` 并停机向作者汇报具体阻塞原因。
>
> 整个过程仅在私有工作区与私有仓库流转，保留 `main` 原样，零额外付费，中文回复。

---

### 小阶段 0.2：全站自动化视觉回归、像素裁图与性能指标遥测引擎（Codex 工程派单）

- **阶段定位**：磨刀不误砍柴工。在动大手术改造 3D 与全站 UI 之前，由 Antigravity 发 `kind=engineering` 短任务单，交由 **Codex 在独立分支 `codex/0.2-harness`** 打造一套标准化、可复跑的自动化验收工具 `tools/site_audit.py`（存放在站点静态目录 `site/public/` 之外，不污染发布产物）。此后其余 32 个小阶段每一次改版都只需一条命令，自动输出像素级对照与全路线体检单。
- **涉及文件与分支**：
  - Codex 交付分支：`codex/0.2-harness` → 新增 `tools/site_audit.py`（只读测试工具，依赖本机/VM 已装 Python 3.12 + Playwright + Pillow）
  - Antigravity 审核合入：`antigravity/redesign`
- **双 AI 分工**：
  - **Antigravity**：撰写清晰接口规范任务单 `交付/codex_tasks/0.2-r1.md`，审阅 Codex 代码，合入并在本机 VM 试跑验证产出。
  - **Codex CLI**：实现模块化、抗超时、支持并发/分段执行与确定性光照种子的自动化巡检脚本。
- **工具必须覆盖的 6 大自动化能力**：
  1. **同机位多视口截屏矩阵**：支持对任意 `--url` 与 `--baseline-url` 自动采集 `1440×900 @2x`、`390×844 @3x`、`360×740 @3x` 下的 `15:30`（日光）与 `22:00`（夜灯）全页原帧，并自动输出 390 夜灯书沟＋纸卡 **560×380 原像素 1:1 裁图**及左右拼接对比图。
  2. **像素/视觉指标定量统计**：自动采集并对比 `poster` 原始像素、`plate` 解码像素、`canvasBuffer` 绘制像素、`shadowPixels`、`submitMs`、`calls`、`triangles`，以及静帧（`poster`）与实时 WebGL（`ready`）接替瞬间右页纸区的平均 RGB 亮度差（量化「接替是否跳色」）。
  3. **全站 10 条核心路线自动回归**：① 首页三入口（桌面/390）；② P110 → 滚动 126px → 人物052（2026-10-29/rank 1/活动计分网页与规则确认）→ 回正文（验证滚动 126±4 与焦点 `.story-map-link`）→ 收起回书桌 `story`；③ P105 390 模拟触控 → 人物005（2026-06-22/rank 18/整理高校排名表并聊到拼积木）→ 回正文即点收起回 `P105` 卡；④ 六空间 6 物件展开与闭合；⑤ 散页翻页/目录/贴纸 `P102`；⑥ 独立 3D 手记预览 `BookScenePreview`；⑦ 近况与作品列表/详情；⑧ 全局搜索 `⌘K / ↑↓ / Enter / Esc`；⑨ 问路 `?ask=1`；⑩ 旧深链（`#story=P110`、`#space=make`、`#/people/人物052`、`#/content`）。
  4. **响应式布局与触点红线巡检**：自动检测所有视口下 `document.documentElement.scrollWidth <= window.innerWidth`（零水平溢出）、所有可见交互按钮触点面积 ≥44×44px、文本是否与邻近容器重叠。
  5. **故障注入与回退巡检**：支持 `--faults` 模式自动测试 `prefers-reduced-motion: reduce`、禁用 WebGL 回退、图片 404 回退、首访零音频播放。
  6. **机读报告输出**：输出 `audit_report.json` 与人类可读 `audit_summary.md`，零控制台 error / warning 才判定 `PASS`。
- **建议 Skill**：`context-checkpoint`、`web-acceptance`、`public-release`。
- **建议模型**：`flash`（Antigravity 发单与合入验跑用 `flash` 即可；Codex 侧自主完成脚本工程）。

#### 完整执行提示词（0.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md` 的「小阶段 0.2」章节，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`web-acceptance`、`public-release` 三个 Skill，执行「小阶段 0.2：全站自动化视觉回归与性能遥测引擎建设」。
>
> 请按双 AI 工程派单流程自主推进：
> 1. 在 `交付/codex_tasks/0.2-r1.md` 中编写结构清晰的 `kind=engineering` 任务单，明确要求 Codex 从当前 HEAD 切出独立分支 `codex/0.2-harness`，在 `tools/site_audit.py`（严禁放入 `site/public/`）中实现完整的 Playwright + Pillow 自动化验收工具，涵盖：① 1440/390/360 日夜同机位截屏与 390 夜灯 560×380 1:1 裁图；② 静帧 vs WebGL 右页纸色 RGB 跳变检测与缓冲/阴影/绘制耗时采集；③ 10 条核心路线（含 P110 滚动恢复、P105 390 即点收起、六空间 6 物件、人物052/005、散页、3D 手记、近况、搜索、问路、旧深链）自动化验证；④ 零水平溢出与 ≥44px 触点巡检；⑤ 减动效、禁用 WebGL、图片拦截与首访静音故障验证；⑥ 输出 `audit_report.json` 与 `audit_summary.md`，并在 SwiftShader 环境下使用 `animations="disabled"` 与安全超时防止假死。
> 2. 更新 `CONTINUE_HERE.json` 的 `handoff` 为 `stage="0.2", round=1, kind="engineering", owner="codex", status="ready_for_review"`，提交并推送 `antigravity/redesign`，启动两段式轮询（7 分钟 × 2）等待 `handoff/codex-reviews` 中的 `reviews/0.2-r1-<short8>.json`。
> 3. 自动接回后，若 Codex 返回 `PASS` 并给出 `deliveryBranch` 与 `deliverySha`，请拉取该分支审查代码（核对不触碰 `site/public/`、无外部付费依赖、无危险命令），合入 `antigravity/redesign`，并在本机 VM 对 4285 预览服务实际运行一次 `python3 tools/site_audit.py --url http://127.0.0.1:4285/ --out 交付/基线体检_0_2/`，确认脚本 100% 跑通且生成完整基线指标报告。
> 4. 保存校验快照 `基线_0_2_验收引擎`，更新 `CONTINUE_HERE.json`，提交推送并直接进入小阶段 `0.3`（或按批次策略汇报）。中文回复。

---

### 小阶段 0.3：全站设计系统 Token 架构化与 CSS 层次清理

- **阶段定位**：目前站点的样式分散在 `style.css`、`desk-home.css`、`spaces.css`、`content.css`、`search.css`、`first-visit.css`、`slots.css`、`room-stage.css`、`relationship-map.css`、`a32-ties.css`、`a34-lookup.css`、`book-preview.css`、`lighting-control.css`、`sound-control.css` 以及后加的 `redesign-theme.css` 共 **15 个 CSS 文件**中，存在大量旧版绿灰（`#36452c`、`#626b51`、`#d7ddce`）与新版暖纸木（`#f1ede4`、`#faf7f0`、`#8b5a3c`、`#3d5a45`）混用、选择器优先级互相覆盖的问题。本阶段建立单一事实来源 `site/src/design-tokens.css`，把颜色、字体栈、字级阶梯、行高、留白、圆角、纸面多层阴影、边框与动效时长全部语义化沉淀，为后续 9 大阶段提供干净、可维护的美术地基。
- **涉及文件**：
  - 新增：`site/src/design-tokens.css`
  - 修改：`site/src/main.jsx`（最先引入 `design-tokens.css`）、`site/src/redesign-theme.css`、`site/src/desk/desk-home.css`、`site/src/lighting/lighting-control.css`、`site/src/audio/sound-control.css`
- **关键设计 Token 规范**：
  1. **纸木色阶系统**：
     - 底纸与纸页：`--paper-ground: #f1ede4`（桌面底纸）、`--paper-sheet: #faf7f0`（正文与卡片纸面）、`--paper-warm: #f3ede0`（背景注记与次级卡）、`--paper-elevated: #fffdf7`（悬浮高光纸面）
     - 墨色阶梯（全部满足 WCAG AA ≥4.5:1）：`--ink-primary: #202720`（主标题与高重正文）、`--ink-body: #2d352d`（长文主阅读墨色）、`--ink-secondary: #4e574d`（次级说明）、`--ink-muted: #697063`（时间/辅助标签，实测对比度 ≥4.6:1）
     - 纸木与苔藓强调：`--accent-moss: #3a5742`（交互主色）、`--accent-moss-hover: #28402f`、`--accent-wood: #8b5a3c`（木质暖强调与装订线）、`--accent-terracotta: #b86c4b`（局部点缀，仅用于极小指示点）
     - 细线与真实纸阴影：`--rule-subtle: rgba(112, 98, 78, 0.20)`、`--rule-strong: rgba(112, 98, 78, 0.36)`、`--shadow-paper-sm / md / lg`（三层暖棕环境阴影，拒绝冷黑纯灰 `rgba(0,0,0,...)`）
  2. **中文编辑排版阶梯**：
     - 衬线标题栈：`--font-serif: "Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", "SimSun", Georgia, serif`
     - 无衬线正文栈：`--font-sans: "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif`
     - 等宽数据/年份栈：`--font-mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace`（并启用 `font-variant-numeric: tabular-nums` 让日期 `2026-10-29`、序号 `01 / 03` 严格等宽对齐）
     - 字级与行高：`--text-xs (12.5px)`、`--text-sm (14px)`、`--text-body (16px / 390: 15.5px)`、`--text-lead (17px)`、`--text-h2 (clamp(22px, 2.2vw, 28px))`、`--leading-body: 1.96`
  3. **控件统一**：把分散在全站各处的 `LightingControl`、`SoundControl`、所有 `<select>` 与按钮焦点环统一收敛至 Token，保证从首页到六空间、散页、图板的每个控件都像出自同一本实体手记。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`（结构化 CSS Token 收敛与全站控件统合）。
- **验收标准**：`tools/site_audit.py` 全站巡检 100% 通过；0 控制台报错/警告；Codex 独立复验返回 `PASS`。

#### 完整执行提示词（0.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md` 的「小阶段 0.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 0.3：全站设计系统 Token 架构化与控件统一」。
>
> 请先检查 `site/src/main.jsx`、`site/src/redesign-theme.css`、`site/src/desk/desk-home.css`、`site/src/lighting/lighting-control.css` 与 `site/src/audio/sound-control.css`，建立全站唯一的设计语言基座：
> 1. 创建 `site/src/design-tokens.css` 并在 `site/src/main.jsx` 中作为首行样式引入，系统定义纸木色阶（保证全部文字对比度满足 WCAG AA ≥4.5:1）、三层暖棕纸面阴影、中文衬线/无衬线/等宽数字字体栈（年份与页码启用 `tabular-nums`）、字级阶梯、统一圆角与动效时长变量（并在 `@media (prefers-reduced-motion: reduce)` 下自动归零动效变量）。
> 2. 将 `redesign-theme.css` 与 `desk-home.css` 中的自定义变量全部重构为引用 `design-tokens.css`，消除重复声明；同时统一 `LightingControl`（光照下拉）和 `SoundControl`（声音开关）在首页、散页、阅读器、六空间四个位置的外观、高度（触点 ≥44px）与焦点环样式。
> 3. 严禁改动任何 DOM 结构、路由 Hash、组件 Props 与既有无障碍标签。
>
> 完成后在 `site/` 运行 `npm run build`，用 `python3 tools/site_audit.py` 跑全站基线对照检查并将结果归档至 `交付/基线_0_3_设计系统/`；写入短任务单 `交付/codex_tasks/0.3-r1.md`，更新 `CONTINUE_HERE.json` 推送 `antigravity/redesign`，通过两段式自动轮询等待本机 Codex 守护返回 `reviews/0.3-r1-<short8>.json`。收到 `PASS` 后保存校验快照 `基线_0_3_设计系统` 并更新断点；若 `FIX` 则自主修复并重推（最多 2 轮）。中文回复。

---

## Phase 1 · 首页三维书桌的电影级纸木重塑（5 个小阶段：`1.1 ~ 1.5`）

### 小阶段 1.1：书本左页叙事肌理、中缝书沟物理 AO 与切口纸叠厚感

- **现状深度诊断**：
  - 经过首轮与二版改版，首页已有基础棉纸 `bumpMap` 和 `2048` 阴影，但对照 `参考/图/01_已选午后纸木.png` 仍有三大明显视觉差距：
    1. **左页空洞**：当前摊开书本的左页除了一个小小的棕色书签折起外，是大片素白平面，左右页视觉重心严重失衡（右页有完整卡片+插图+标题，左页空无一物）。
    2. **书沟（中缝）缺少真实环境光遮蔽（AO）**：真实厚手记摊开时，书页靠近中缝书脊的位置因纸页向内弯曲且互相遮挡，会产生柔和的暖灰棕衰减阴影；目前直接靠定向光照过去，中缝显得像两条硬拼接的塑料板。
    3. **纸页切口（侧边厚叠）与高清印面潜力未挖掘**：我们在仓库里发现已获准的静态素材中藏着 `site/public/v13/edge-base.png`（纸边层叠贴图）、`site/public/v13/cloth-base.png`（布面书脊贴图）以及 `site/public/v15-a1/desk-print-1024.glb`（高分辨印面模型）！本阶段可先核验这些已授权资产的贴图尺寸与许可，优先在 `a24-hybrid-renderer.mjs` 中通过材质增强与局部着色器 AO 让书本拥有「拿得起来的实体厚感」。
- **修改位置**：`site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/a24-b2-quality.mjs`。
- **关键美术与技术规格**：
  1. **Mesh 资产精确盘点**：先通过临时节点探针打印 `Book_Pivot` 下全部子 Mesh 名、材质名与局部包围盒（BoundingBox），精准区分：左页顶面、右页顶面、书页切口侧边、深绿布面封面/书脊、P110 可动卡片。
  2. **物理感中缝书沟 AO**：对纸面材质注入轻量 `onBeforeCompile`（或基于局部 X 坐标靠近书脊中心轴的指数衰减 `gutterAO = 1.0 - 0.32 * exp(-abs(localX) * k)`），在 `outgoingLight` 或 `diffuseColor` 上叠加柔和的暖棕中缝衰减，午后光下柔润、夜灯下深沉，绝不出现生硬黑条。
  3. **左页克制手记脉络**：在不增加任何装饰文字或改变模型几何的前提下，用 512×512 程序化高精 Canvas 纹理给左页纸面绘制极低对比度（类似铅笔细线与极淡米灰纸签印痕，对比度控制在 6%–10% 以内）的微型线索图，呼应 `01_已选午后纸木.png` 左页的放射细线意象，既填补左页视觉空白又绝不抢夺右页「先把问题问清楚」的第一眼主焦点。
  4. **切口多层纸叠与布面书脊**：对纸页切口材质复用已授权 `v13/edge-base.png`（或程序化细密横向纸层纹）＋微粗糙度变化；对深绿硬壳书脊叠加极细亚麻布纹 `bumpMap`（可复用 `v13/cloth-base.png` 灰度），让书本边缘在 390 夜灯 1:1 原像素裁图下经得起放大端详。
  5. **硬约束**：严禁改动 `setup.views` 相机位置/FOV、`staticDepthNodes` 代理网格、`P110_Card_Hinge` 旋转轴与 `pick()` 射线命中区。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`frontend-design`、`web-acceptance`、`public-release`。
- **建议模型**：`pro`（涉及 GLTF 节点空间分析、局部坐标 GLSL AO 注入与多材质 PBR 精调）。

#### 完整执行提示词（1.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md` 的「小阶段 1.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`frontend-design`、`web-acceptance`、`public-release` 五个 Skill，执行「小阶段 1.1：书本左页叙事肌理、中缝书沟物理 AO 与切口纸叠厚感升级」。
>
> 请先打开参考图 `参考/图/01_已选午后纸木.png`、`参考/图/11_离线开卡接触影.png` 与当前最新 1440/390 原帧及 1:1 裁图做对照。同时检查 `site/public/v13/` 中已授权的 `edge-base.png`、`cloth-base.png` 贴图与 `site/public/v14/desk.glb` 内 `Book_Pivot` 的全部子 Mesh 命名与局部坐标范围（注意验证所有引用资源的原始授权均在已核清单内）。
>
> 请在 `site/src/desk/a24-hybrid-renderer.mjs` 与 `site/src/desk/a24-b2-quality.mjs` 中完成四项克制而显著的质感提升（严禁改变相机参数、静态深度代理、折轴方向与射线命中坐标）：
> 1. **中缝书沟物理 AO**：通过 `onBeforeCompile` 基于书本局部坐标到书脊中心轴的距离，为左右书页注入柔和的暖棕环境光遮蔽衰减曲线，让书页向书脊弯折处自然沉入真实暗部，消除塑料拼接感。
> 2. **左页极淡叙事脉络**：仅针对左页顶面材质（绝不污染右页与 P110 卡片），叠加一张 512×512 程序化高精 Canvas 微细线索与浅纸签印迹纹理（极低对比度，不加多余文字），建立左右页视觉平衡，呼应 `01_已选午后纸木.png` 的手工手记气质，同时确保第一眼主焦点仍在右页「先把问题问清楚」。
> 3. **切口多层纸叠与布面书脊**：为书页切口侧边增加清晰的横向纸层纹理（优先评估复用已授权 `v13/edge-base.png` 或高精度程序化层叠法线/粗糙度），为硬壳封面与书脊叠加细亚麻布纹 `bumpMap`，使 390 夜灯 1:1 裁图下的书脊与裁口具备真实实物细节。
> 4. **纸色接替校准**：微调 `paperLight` 与材质 `emissive`，使 `poster` 切入实时 WebGL 时右页纸白 RGB 差值最小化（用 `tools/site_audit.py` 定量测量接替跳色值）。
>
> 完成后运行 `npm run build` 与 `python3 tools/site_audit.py` 生成 1440/390 日夜原帧、390 夜灯 560×380 1:1 裁图及量化报表至 `交付/三版_1_1_书页质感/`；写入短任务单 `交付/codex_tasks/1.1-r1.md`，更新 `CONTINUE_HERE.json` 推送 `antigravity/redesign`，通过两段式轮询自动接回 Codex 的 `reviews/1.1-r1-<short8>.json`。若 `FIX` 则自主修复并重推（最多 2 轮），确认 `PASS` 后保存校验快照 `三版_1_1_书页质感` 并更新断点，随后推进 `1.2`。中文回复。

---

### 小阶段 1.2：全 5 时段时钟光影物理统一与接缝色温消除

- **现状深度诊断**：
  - 站点照明系统（`site/src/lighting/lighting-presets.js`、`light-at-time.js`）其实支持随设备真实时钟平滑插值（清晨、正午、午后 15:30、傍晚、夜灯 22:00），但目前首页底板（`plate-day` / `plate-night`）混合时仅用线性 `nightMix(minute)`，且底板着色器 `gradeDeskPlate` 的暖晕位置/色温与 Three.js 实时 `keyDay` / `keyNight` / `cool` / `hem` 光源是两套独立写死的数值。
  - 这会导致：① 在傍晚/黎明过渡时段（`nightMix ≈ 0.35 ~ 0.65`）画面略微发灰；② 夜灯下实时 3D 书页与下方木桌底板的受光色温存在细微断层；③ `receiver` 接触影在日夜切换边界偶有硬跳。
- **修改位置**：`site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/a24-hybrid-clock.mjs`、`site/src/lighting/light-at-time.js`（只读对照或必要微调，保留既有 API）。
- **关键光影规格**：
  1. **同源物理光表**：将底板着色器里的 `dayWarmth` 方向/色温、`nightWarmth` 光斑中心/半径/色温与 `setup.lamps`（`window` / `lamp` / `cool`）三维投影坐标及色温严格对齐。
  2. **黄昏（Golden Hour）柔和暖过渡**：在 `nightMix` 处于 `0.25 ~ 0.70` 区间时，给底板与 `hem` 环境光引入一条极克制的琥珀色黄昏偏振曲线（`goldenBell = sin(nightMix * PI)^2`），让傍晚 18:00–19:30 的书桌呈现温暖的暮色窗光，而不是「半黑不白的灰混合」。
  3. **接触影色温随光而变**：`receiver` 的 `ShadowMaterial` 颜色随 `nightMix` 在「午后暖棕木影 `#3a2b1f`」与「夜灯深褐木影 `#1e1610`」之间平滑插值，彻底消除生硬黑灰影。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`web-acceptance`。
- **建议模型**：`pro`（涉及多时段色彩空间、AgX 色调映射与投影坐标光斑对齐）。

#### 完整执行提示词（1.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md` 的「小阶段 1.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`web-acceptance` 三个 Skill，执行「小阶段 1.2：全时段时钟光影物理统一与接缝色温消除」。
>
> 请先阅读 `site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/a24-hybrid-clock.mjs` 与 `site/src/lighting/lighting-presets.js`。本轮目标是将首页三维书桌在午后 15:30、黄昏过渡（如 18:30）与夜灯 22:00 三个关键时段的光影做成「底板木桌—实体书本—接触影」严丝合缝的一体光照：
> 1. **光斑坐标与色温同源对齐**：利用 `setup.lamps` 中的 `lamp.aim` 与 `project()` 得出夜灯光斑在屏幕 UV 空间的精确落点（区分 `wide` 与 `narrow` 视口），传入底板与静态深度代理着色器 uniform，使桌面底板暖光池与实时 `keyNight`（SpotLight）落在书页上的高光区域完全吻合。
> 2. **黄昏暮色过渡优化**：在 `gradeDeskPlate` 与 `configure()` 的 `hem` 环境光中增加平滑的黄昏暖光钟形曲线（仅作用于中间混合段，不影响 15:30 纯日与 22:00 纯夜的精准色准），彻底消除过渡时段发灰发闷的问题。
> 3. **接触影色温插值**：让桌面 `receiver` 的 `ShadowMaterial` 颜色与不透明度随 `nightMix` 在午后暖棕与夜灯深褐间平滑过渡，并用 390 夜灯 1:1 裁图检查纸卡底边与书脊投影边缘颗粒。
>
> 完成后构建并运行 `python3 tools/site_audit.py`，除常规 15:30 / 22:00 外额外加拍 18:30 过渡时段 1440/390 帧至 `交付/三版_1_2_日夜光域/`，量化对比接替纸色差与 `submitMs`。写入短任务单 `交付/codex_tasks/1.2-r1.md` 推送 `antigravity/redesign`，自动轮询接回 Codex 报告，通过后保存快照 `三版_1_2_日夜光域` 并推进 `1.3`。中文回复。

---

### 小阶段 1.3：克制自然氛围生命力（窗影慢曳 & 台灯微呼吸，零阴影重建开销）

- **现状深度诊断**：
  - 书桌现在很稳，但像一张静止的渲染图；而在上一轮尝试把悬停动画挂到 3D 旋转上时，我们实测发现**任何触发 `renderer.shadowMap.needsUpdate = true` 的空闲重绘都会在软件渲染或低端移动 GPU 上造成明显卡顿**。
  - 因此，本阶段采用最聪明的「**零 WebGL 阴影重建开销方案**」：利用极轻量的纯 CSS 复合层（`will-change: opacity, transform`，GPU 合成器直跑，0ms JS 主线程消耗、0 次 WebGL 重绘）在 `.desk-frame` 上叠加一层极克制的氛围光膜：
    - 午后 15:30 模式：极微弱（`opacity: 0.04 ~ 0.08`）的暖阳树影轻斜掠过左上墙角与桌缘（周期 16 秒平滑呼吸），绝不遮挡书页文字清晰度。
    - 夜灯 22:00 模式：极微弱的台灯暖晕中心呼吸（`opacity: 0.03 ~ 0.07`，周期 12 秒），营造真实安静书房的临场呼吸感。
    - 严格遵守三大铁律：① `prefers-reduced-motion: reduce` 下彻底关闭；② `document.hidden` 或非激活状态停止；③ 绝不做廉价粒子、炫光、赛博边框或任何分散阅读注意力的特效。
- **修改位置**：`site/src/desk/DeskHome.jsx`、`site/src/desk/desk-home.css`。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`spatial-scene`、`web-acceptance`。
- **建议模型**：`flash`（纯合成层光膜设计与状态/减动效门控）。

#### 完整执行提示词（1.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md` 的「小阶段 1.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`spatial-scene`、`web-acceptance` 四个 Skill，执行「小阶段 1.3：克制自然氛围生命力（零 WebGL 开销窗影与台灯微呼吸）」。
>
> 请严格遵循「真实书房安静临场感、零廉价特效、零 WebGL 空闲重绘开销」原则，在 `site/src/desk/DeskHome.jsx` 与 `site/src/desk/desk-home.css` 中实现：
> 1. 在 `.desk-frame` 内 Canvas 之上、入口按钮之下增加一个 `aria-hidden="true"`、`pointer-events: none` 的纯 CSS 氛围光影层 `.desk-atmosphere`。
> 2. 午后模式（`data-light="afternoon"` / 日间）：呈现极柔和的左上角斜射窗光与隐约树叶光斑（用多层平滑径向/线性渐变配合 16 秒慢速微幅位移动画，`mix-blend-mode: soft-light`，极低不透明度），让书桌有真实的午后微风窗光感，且绝对不降低书页对比度。
> 3. 夜灯模式（`data-light="night"`）：呈现以右页书本阅读区为中心的极微弱暖钨丝光域呼吸（12 秒慢速缩放/透明度微变化，幅度 ≤4%），呼应台灯温度。
> 4. 严格门控：在 `prefers-reduced-motion: reduce`、站点内「静一点」开启（`reducedMotion === true`）、或低画质档（`quality === 'low'`）以及阅读器打开遮挡时，彻底静止或隐藏氛围动画；确保 3D Canvas 空闲时 `draws` 计数为 0、点击交互零延迟。
>
> 完成后构建并运行 `python3 tools/site_audit.py` 输出前后对比帧与动画门控验证报告至 `交付/三版_1_3_氛围呼吸/`，发短任务单 `交付/codex_tasks/1.3-r1.md` 推送 `antigravity/redesign`，自动接回 Codex `PASS` 后保存快照 `三版_1_3_氛围呼吸`，更新断点并进入 `1.4`。中文回复。

---

### 小阶段 1.4：390×844 与 360×740 窄屏首屏构图终极重平衡与三入口定版（直达 Gate 1）

- **现状深度诊断**：
  - 在 `12_new_390_night.png` 中可以看到两个待彻底收口的体验细节：
    1. 390×844 竖屏下，三维书桌舞台占上半屏，下面是一条单行「近况与作品」条，紧接着屏幕下方留出近 **38% 的纯空白底纸**，第一眼略显空旷未完。
    2. 在 `unified` / `physical` 模式下，「人物与事件」和「读这页」两枚浮动纸签在 390 窄屏上需要更精致的视觉比例与定位，既清晰可点（触点 ≥44×44px），又像真的夹在书页边缘与别在木图板角落的小纸签，丝毫不挡「先把问题问清楚」和手绘房子。
  - **高雅的补齐方案（绝不塞废话和装饰卡）**：
    - 当访客有过上次阅读记录（`App.jsx` 已有 `useLastVisit`！）时，在 390 窄屏首页下沿自然承接一条极轻的「继续上次翻到：《…》↗」纸条；
    - 即使首次访问，把 390 窄屏的书桌上下留白微调居中沉稳（让三维书桌成为黄金视觉中心），并把下沿的「近况与作品」资料签升级为带细微纸边索引感的双行/结构化桌沿手记条，同时补一个极克制的细线页脚收口（含「文字版」与「音频许可」两个既有合法入口，呼应实体书版权页脚），既消除下半屏空洞，又零新增口号或虚构文案！
- **修改位置**：`site/src/App.jsx`（透传 `lastVisit` / `lastVisitTitle` / `onContinueLastVisit` 给 `DeskHome`）、`site/src/desk/DeskHome.jsx`、`site/src/desk/desk-home.css`。
- **Gate 1 汇总交付**：本小阶段通过 Codex 复验后，自动生成 `交付/Gate1_审核简报.md`，汇总 `1.1 ~ 1.4` 全部实机前后原帧与 3 版式对比，正式停在 **Gate 1** 请作者一次性拍板！
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`（响应式排版精修与简报汇总）。

#### 完整执行提示词（1.4）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md` 的「小阶段 1.4」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 1.4：390/360 窄屏首屏构图终极重平衡与 Gate 1 审核简报产出」。
>
> 请完成以下精细改造（严禁引入任何口号、自我介绍文案或未授权素材，署名保持左上角小字 `立体手记 | 姚承瀚`）：
> 1. 在 `site/src/App.jsx` 中将既有的 `lastVisit`、`lastVisitTitle`、`onContinueLastVisit` 轻量透传至 `DeskHome.jsx`；当访客曾翻阅过故事时，在首页书桌下沿优雅呈现一条可一键续读的细纸签「上次翻到《…》· 继续 ↗」（与散页页已有行为一致，不覆盖首次访问体验）。
> 2. 重点打磨 390×844 与 360×740 下的视觉重心与垂直节奏：优化 `unified`、`physical`、`editorial` 三种版式在 390 屏上的纸签尺寸、定位（零遮挡纸卡标题与房屋插图、全部触点 ≥44×44px）及下沿桌栏结构；在页面最底部用极淡细线与小字收口既有合法链接（`文字版`、`声音来源`），彻底消除 390 下半屏空洞感。
> 3. 检查「场景设置」折叠面板在 390 与 360 宽度下展开后的内部对齐、控件高度与不溢出屏幕边界。
> 4. 构建并运行 `python3 tools/site_audit.py`，产出 1440×900、390×844（日/夜 + 三版式 + 有/无 `lastVisit`）、360×740 全套实机原图至 `交付/三版_1_4_窄屏定版/`；发短任务单 `交付/codex_tasks/1.4-r1.md` 推送 `antigravity/redesign` 并自动接回 Codex 复验报告。
> 5. 确认 Codex `PASS` 后，保存校验快照 `三版_1_4_窄屏定版`，并编写一页浓缩的 `交付/Gate1_审核简报.md`（附 1440/390 日夜前后帧索引、像素与跳色数据变化表、以及清晰的两个作者拍板选择题：① 最终采用融合候选/实物手记/编辑式手记哪一版；② 是否启用可选的 1.5 Blender 重烘底板）。更新 `CONTINUE_HERE.json` 并停机呈交 **Gate 1** 给作者过目。中文回复。

---

### 小阶段 1.5：（可选高阶）Blender 离线重烘环境底板、浅橡木木纹与真实窗外植物斜影

- **触发条件**：仅当作者在 **Gate 1** 明确拍板「启用 1.5」并提供本机留存的可编辑 `.blend` 源文件时执行；若作者选择跳过，则直接进入「卷二 · Phase 2」。
- **核心价值**：WebGL 着色器只能微调现有底板的光感，但无法在已烘焙的 `plate-day/night` 上无中生有地长出 `参考/图/01_已选午后纸木.png` 中那种**真实的浅橡木导管木纹、斜射窗框枝叶柔影和精致木屋远景**。一旦用 Blender Cycles + AgX 同机位重烘全倍率底板（`1x/2x/3x`）与对应静帧，首页美术质感将实现跨代跃升。
- **硬技术红线**：
  - 严格锁定 `site/public/v14/layers.json` 中 `wide` 与 `narrow` 的相机 `position`、`target`、`up`、`fov`、`aspect` 以及静态物体变换矩阵，确保重烘后的底板与 `desk.glb` 静态深度代理误差 **< 1 像素**（通过 `canvas.d2Inspect.anchors()` 量化校验）。
  - 仅替换 `site/public/v15-b1/` 与 `site/public/v14/` 对应 WebP，压缩后文件体积控制在原体积的 1.25× 以内，同时在 `交付/三版_1_5_重烘底板/` 登记完整 Blender 渲染参数、光源色温、文件大小与授权来源。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`public-release`、`web-acceptance`。
- **建议模型**：`pro`（涉及 Blender Python 脚本批渲染、AgX 色彩管理与 WebGL 实时接替像素对齐）。

#### 完整执行提示词（1.5 · 仅在 Gate 1 拍板启用并提供 `.blend` 后使用）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷一_Phase0-1_双AI基建与首页三维书桌重塑.md` 的「小阶段 1.5」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`public-release`、`web-acceptance` 四个 Skill，执行「小阶段 1.5：Blender 离线重烘环境底板与实体纸木升级」。
>
> 请先确认工作区中作者已提供的 `.blend` 源文件路径及环境内 Blender 版本（如未安装则先汇报环境情况，严禁未经授权付费调用外部云渲染服务）。确认就绪后严格按以下流程执行：
> 1. 核对 `.blend` 中的双机位相机（`wide` 1240×667 基线、`narrow` 362×320 基线）与 `site/public/v14/layers.json` 的相机参数、静物遮挡网格完全一致，绝不移动书本枢轴 `Book_Pivot`、折卡枢轴 `P110_Card_Hinge` 与桌面接收面高度。
> 2. 参照 `参考/图/01_已选午后纸木.png` 升级环境美术：细化浅橡木桌面木纹粗糙度变化、为午后 15:30 加入真实柔边窗外植物树影与温暖漫反射墙面（彻底消除左上死黑）、为夜灯 22:00 调校真实物理衰减的暖色台灯光域与深邃安静背景。
> 3. 使用 Cycles + AgX 色彩管理批量渲染输出 `day` 与 `night` 的 `plate`（不含实时书本）与 `poster`（含静态书本）全倍率 WebP（桌面 1x/2x，窄屏 1x/2x/3x），校验单张体积合理并替换至 `site/public/v15-b1/` 与 `site/public/v14/`（旧底板已完整留存于 `版本快照/远程起点.zip`）。
> 4. 同步微调 `site/src/desk/a24-hybrid-renderer.mjs` 中的底板校色系数与书本纸白，确保 `poster → WebGL` 接替跳色趋近于 0、`canvas.d2Inspect.anchors()` 锚点偏差 < 1px。
> 5. 构建并运行 `python3 tools/site_audit.py` 输出全套对照原帧、1:1 裁图与传输体积变化表至 `交付/三版_1_5_重烘底板/`，发短任务单 `交付/codex_tasks/1.5-r1.md` 推送并自动接回 Codex 复验 `PASS`，保存校验快照 `三版_1_5_重烘底板` 并更新断点。中文回复。
