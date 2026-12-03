# 卷二 · Phase 2–4：动效物理学、3D 独立手记、出版级中文阅读与散页星图全景重构

> **本卷覆盖**：`Phase 2`（`2.1`、`2.2`、`2.3`）、`Phase 3`（`3.1`、`3.2`、`3.3`）与 `Phase 4`（`4.1`、`4.2`、`4.3`），共 **9 个小阶段**。  
> **终审关口**：在 `Gate 1` 作者定版首页后，本卷 9 个小阶段全部由 **Antigravity ↔ 本机 Codex 守护自动连续闭环推进**，完成后统一呈交 **`Gate 2`（作者中期集中审核：体验阅读、开卡、3D 独立手记与散页/星图全套质感）**。  
> **核心目标**：打磨整站被阅读时间最长、交互最密集的核心内容层——包括此前完全未改版的 `BookScenePreview` 独立 3D 手记、全部 12 篇故事正文与无图「文字卡」、首次访问引导卡、以及散页工作台与星图（并彻底根治实机发现的重叠缺陷）。

---

## Phase 2 · 实体翻卡、3D 独立手记与全站动效物理学（3 个小阶段：`2.1 ~ 2.3`）

### 小阶段 2.1：首页开卡与正文无缝接棒节拍重塑（`home-scene.js` / `a23-intent.mjs`）

- **现状深度诊断**：
  - 当前点击首页「读这页」后，必须等 `home-scene.js` 把 `P110_Card_Hinge` 从 `0°` 完整转满到 `43°`（`openMs`）才触发 `onFoldReady → commit() → openStory()` 弹出正文。在硬件 GPU 上尚可，但在核显或手机低帧率下，用户会感到「点下去先看卡片抬完、停一拍、弹窗才突然蹦出来」的割裂感。
  - 同时，关闭阅读器时（`syncReading(false) → cancelFold('reading-closed')`），正文弹窗退场动画与底层 3D 卡片落回桌面需要更自然的重叠节拍，才能达到参考视频 `R18 展开还原` 的「一张纸打开又合上」物理连贯感。
- **修改位置**：`site/src/desk/home-scene.js`、`site/src/desk/a23-intent.mjs`、`site/src/App.jsx`（`Reader` 出入场过渡）。
- **关键动效与状态机规格**：
  1. **黄金接棒点**：在不破坏 `poseSchedule` 物理折轴曲线和 `angle >= 3.44` 音效触发点的前提下，评估在翻卡进度达到约 `72%`（卡片已明显立起、视觉意图已充分交代）时提前触发 `onFoldReady`，同时卡片继续平滑完成余下 `28%` 角度并与 `Reader` 纸页淡入叠加，消除停顿感。
  2. **合卡归位同步**：点击「收起」或按 `Esc` 时，先同步释放 `Reader` 退出动画，卡片在退出至约 30% 时平稳回落至 `0°`，保证焦点准确回到 `[data-desk-entry="story"]` 且不闪烁。
  3. **严苛中断边界回归**：必须自动化验证 5 种极限打断：① 连续快速双击「读这页」；② 翻卡中途（100ms 后）按 `Esc` 取消并恢复焦点；③ 翻卡中途点击「人物与事件」或「搜索」干净取消原意图；④ 翻卡中途切换标签页（`visibilitychange`）立即归位；⑤ `prefers-reduced-motion: reduce` 零等待直达正文。
- **建议 Skill**：`context-checkpoint`、`reference-motion`、`spatial-scene`、`web-acceptance`。
- **建议模型**：`pro`（涉及异步动画状态机、浏览器 `history.pushState/back` 同步与竞态防抖）。

#### 完整执行提示词（2.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`任务/02_页面与代码索引.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 2.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`reference-motion`、`spatial-scene`、`web-acceptance` 四个 Skill，执行「小阶段 2.1：首页开卡与正文无缝接棒节拍重塑」。
>
> 请精读 `site/src/desk/home-scene.js`、`site/src/desk/a23-intent.mjs` 与 `site/src/App.jsx` 的 `Reader` 挂载与退出逻辑（`finishClose`、`restoreStoryFocus`）。本轮目标是将首页点击「读这页」展开正文、以及「收起」归位书桌的动作衔接打磨出参考 `R18 展开还原` 般的连续纸张物理手感：
> 1. 优化 `openFold` 与 `onFoldReady` 的交棒时机（如在翻卡进度约 70%–75% 且仍继续完成剩余抬角时触发正文平滑淡入展开），确保 `angle >= 3.44` 音效触发时机依然准确，且总感知打开时间明显更利落。
> 2. 调校 `Reader` 弹窗（桌面居中纸页、390 窄屏底部上滑纸页）的入场/退场弹簧与透明度曲线，让正文退场与 3D 卡片落回桌面无硬切闪屏。
> 3. 编写并实跑 5 项极限边界用例：快速连点「读这页」、翻卡中途按 `Esc` 取消、翻卡中途改点「人物与事件」或「搜索」、后台隐藏重置、以及 `prefers-reduced-motion: reduce` 零动画直达；同时跑通完整 `tools/site_audit.py`（重点确认 P110 滚动恢复 126→126 与焦点回位无任何回归）。
>
> 完成后将时序实测数据归档至 `交付/四版_2_1_开卡节拍/`，发短任务单 `交付/codex_tasks/2.1-r1.md` 推送并自动接回 Codex 复验 `PASS`，保存校验快照 `四版_2_1_开卡节拍`，更新断点后推进 `2.2`。中文回复。

---

### 小阶段 2.2：独立 3D 手记预览器（`BookScenePreview` / `book-p110.glb`）全面美术与清晰度翻新

- **现状深度诊断（此前被遗漏的重要模块！）**：
  - 在散页页顶栏有一个明确按钮 `3D 手记`（`openPreview` → `BookScenePreview.jsx` + `book-scene.js` + `book-preview.css` + `book-p110.glb`），它是一个独立的 3D 实体手记总览与嵌入式翻页阅读器。
  - 目前它仍停留在旧版 V15 样式：冷绿灰外壳、未接入新版 `design-tokens.css` 暖纸木配色、3D 渲染器 DPR 和阴影清晰度未升级、嵌入式 `Reader`（`embedded={true}`）与外层 3D 视口之间的分割线和返回按钮显得生硬。
- **修改位置**：`site/src/scene/BookScenePreview.jsx`、`site/src/scene/book-scene.js`、`site/src/scene/book-preview.css`、`site/src/redesign-theme.css`。
- **关键升级规格**：
  1. **3D 手记画质与光影升级**：在 `book-scene.js` 中核查渲染器 DPR（随 `scene-lighting.js` 升级至 2× 原尺寸，低画质 1×）、使用 `PCFShadowMap` 并提升阴影清晰度；为 `book-p110.glb` 书页挂上与首页一致的程序化棉纸微纹理，使两处 3D 书本材质完全同源统一。
  2. **外壳与嵌入式阅读重塑**：将 `book-preview.css` 全面接入 `design-tokens.css` 暖纸木体系（桌面双栏「左 3D 实体书 / 右编辑式嵌入式正文」，390 窄屏上下流式布局），精修顶部工具栏、展开/回到总览按钮、以及文字版直达回退按钮。
  3. **交互与焦点契约**：确保打开 `3D 手记` → 点选展开阅读 → 跳转相邻片段 → 返回总览 → 退出回到原散页位置（`restoreBookOrigin` 恢复原 `page`、`mode`、滚动与焦点）100% 无误。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`frontend-design`、`reference-motion`、`web-acceptance`。
- **建议模型**：`pro`（涉及独立 Three.js 场景、GLB 材质与嵌入式阅读器双向状态）。

#### 完整执行提示词（2.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 2.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`frontend-design`、`reference-motion`、`web-acceptance` 五个 Skill，执行「小阶段 2.2：独立 3D 手记预览器（`BookScenePreview`）全面美术与清晰度翻新」。
>
> 请完整阅读 `site/src/scene/BookScenePreview.jsx`、`site/src/scene/book-scene.js`、`site/src/scene/book-preview.css` 与 `site/src/scene/useBookStory.js`。此前改版尚未触及该独立 3D 手记模块，请将其整体视觉、3D 质感与交互体验对齐整站暖纸木编辑式标准：
> 1. **3D 材质与清晰度对齐**：在 `book-scene.js` 中将渲染器升级至原生 2× DPR（低画质 1×）、使用 Three.js 0.187 兼容 `PCFShadowMap` 与更细腻阴影贴图；为 `book-p110.glb` 纸面挂上程序化棉纸肌理与暖光反射，使其与首页三维书桌的纸木气质一脉相承。
> 2. **预览器与嵌入式阅读 UI 重塑**：改造 `book-preview.css`（引用 `design-tokens.css`），让 3D 书本舞台、总览控制栏、嵌入式 `Reader`（`.book-story`）以及 WebGL 失败回退视图具备出版物级的暖纸层次、清晰返回按钮与 390 窄屏友好排版。
> 3. **完整交互实测**：在真实 Chromium（1440 与 390）实测「散页顶栏点击 `3D 手记` → 3D 渲染就绪 → 展开正文 → 点击相邻片段与回到上一片 → 返回退出 → 验证原散页页码、滚动与焦点准确还原」，同时测 `prefers-reduced-motion` 与 WebGL 不可用回退。
>
> 完成后构建并保存 1440/390 实机截屏与验证数据至 `交付/四版_2_2_独立3D手记/`，发短任务单 `交付/codex_tasks/2.2-r1.md` 推送并自动接回 Codex `PASS`，保存校验快照 `四版_2_2_独立3D手记`，更新断点后推进 `2.3`。中文回复。

---

### 小阶段 2.3：全站微动效物理曲线、页角卷曲与贴纸撕角手感统一

- **现状深度诊断**：
  - 站内动效目前分散在 4 处：`App.jsx` 的 `SPRING` 与 `pageCurl`（翻页角卷曲）、`Sticker`（`P102` 黄色便签撕角 `peel` 弹簧）、`route-transition.js`（浏览器 `document.startViewTransition` 封装）、以及各 CSS 文件零散的 `transition`。部分时长与阻尼不统一（有的生硬直切，有的偏飘）。
- **修改位置**：`site/src/route-transition.js`、`site/src/App.jsx`（仅微调弹簧/翻页参数）、`site/src/redesign-theme.css`。
- **关键升级规格**：
  1. **纸张物理阻尼统一**：整理并收敛卡片悬浮、贴纸揭角、翻页卷曲（`.page-curl`）的阴影渐变与折角高光，使其更像真实的厚纸角微微翘起（呼应参考 `R02 小面积纸角反馈`），而非扁平三角形色块。
  2. **路由切换柔和过渡**：优化 `route-transition.js` 与 `::view-transition-old/new(root)` 的淡入淡出节拍（180ms 暖纸交叉淡化，减动效模式严格禁用），让首页 ↔ 散页 ↔ 六空间 ↔ 近况之间的切换如翻阅同一本册子般顺滑。
  3. **触屏拖拽防误触**：核查 `useTactile` 在 390 窄屏下的 `touch-action: pan-y` 与 `mayOpen()` 阈值，确保垂直滑动浏览散页时不误触发拖拽或卡死点击。
- **建议 Skill**：`context-checkpoint`、`reference-motion`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`（动效曲线微调与回归验证）。

#### 完整执行提示词（2.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 2.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`reference-motion`、`frontend-design`、`web-acceptance` 四个 Skill，执行「小阶段 2.3：全站微动效物理曲线、页角卷曲与贴纸撕角手感统一」。
>
> 请阅读 `site/src/route-transition.js`、`site/src/App.jsx`（`SPRING`、`Fragment`、`Sticker`、`turnPage`）及 `site/src/style.css` 中 `.page-curl`、`.sticker-curl` 相关样式，完成全站动效的克制化与物理质感统一：
> 1. 升级 `.sticker` 与 `.sticker-curl`（`P102`「有思路，然后呢？」）的折角投影与纸背渐变，使其揭开时呈现出真实的双面折纸厚度感（呼应 `R02 小面积纸角反馈`）。
> 2. 精修散页翻页时的 `.page-curl` 卷角高光与纸面投影，使其与暖纸背景自然融合、不显廉价生硬。
> 3. 在 `design-tokens.css` / `redesign-theme.css` 中统一 `::view-transition-old/new(root)` 的温和纸页淡化节拍，确保在 `prefers-reduced-motion: reduce` 与点击「静一点」后全站所有动效、翻页卷曲、贴纸撕角与视图过渡 100% 干净归零。
>
> 完成后构建并运行 `python3 tools/site_audit.py`（重点覆盖散页翻页、贴纸 `P102` 悬浮/打开/返回、减动效与 P105 390 模拟触控即点收起），归档证据至 `交付/四版_2_3_动效统一/`，发短任务单 `交付/codex_tasks/2.3-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `四版_2_3_动效统一` 后推进 Phase 3（`3.1`）。中文回复。

---

## Phase 3 · 正文编辑式阅读与 200+ 矢量插图视觉统合（3 个小阶段：`3.1 ~ 3.3`）

### 小阶段 3.1：出版级中文阅读引擎（全 12 篇长短文排版精修与纸纤维肌理）

- **现状深度诊断**：
  - 首轮与二版已修复 `.reader-progress` 横穿标题的问题并提升了字号，但还可以更像一本真正值得细读的实体中文文集：
    - 缺少细腻的纸纤维底纹；
    - 中文标点（全角引号、破折号、句号）与英文字词（如 `Film Soc（电影社）`）之间的微间距与断行节奏还可以更舒展；
    - 长短不同的 12 篇故事在桌面与 390 窄屏下的底部留白、阅读进度条响应和「回到上一片」多级面包屑还可以更考究。
- **修改位置**：`site/src/redesign-theme.css`。
- **关键出版级排版规格**：
  1. **道林纸微纤维叠层**：在 `.reader-copy` 上通过极轻的内联 SVG `feTurbulence` 数据 URI 叠层（`opacity: 0.024`，零网络请求，不影响字体亚像素渲染）模拟高级微涂布棉纸质感。
  2. **中文排印细节**：启用 `text-wrap: pretty`（标题启用 `text-wrap: balance`）、`hanging-punctuation: allow-end`、`line-break: strict`、`font-kerning: normal`，优化中英文混排清晰度。
  3. **阅读节奏层级**：明确拉开「线索眉标（`.story-thread`）→ 衬线主标题（`h2`）→ 首篇引语问句（`.first-story-question`）→ 正文段落（`.story-body`）→ 背景纸签（`.story-context`）→ 人物时间线入口卡（`.story-map-link`）→ 相邻片段索引（`.related-stories`）→ 底部收口（`.reader-bottom`）」的 8 级留白节律。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（3.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 3.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 3.1：出版级中文阅读引擎与全 12 篇长短文精修」。
>
> 请先检查 `site/src/content.json` 中全部 12 篇故事的标题长度、正文长度、是否含背景注记与关联人物，并在 `site/src/redesign-theme.css` 中将正文阅读层打磨到实体中文出版物水准（严禁改动任何故事文案、ID、焦点逻辑与滚动恢复逻辑）：
> 1. 为 `.reader-copy` 增加极克制的内联 SVG 纸纤维微肌理背景层（零外部请求、`opacity ≈ 0.024`），配合桌面端左侧书脊内阴影，呈现摊开的厚纸页手感。
> 2. 强化中文排印规范：标题采用 `text-wrap: balance` 与恰当字距，正文采用 `line-break: strict`、`text-wrap: pretty`、桌面 `16px / 1.98`、390 窄屏 `15.5px / 1.95`、`max-width: 34em`，使中英文混排（如 `Film Soc（电影社）`）与标点断行舒展优雅。
> 3. 核查全部 12 篇故事在 1440×900 与 390×844 下（含顶部未滚、滚动 126px、滚到底部、以及连续点开 2 篇相邻故事出现「回到上一片」按钮时）的排版与可点击性，确认吸顶 `.reader-top` 与 `.reader-progress` 始终严丝合缝、绝不遮挡标题或正文首行。
>
> 完成后构建并抽取 P110、P105 与最长/最短故事在 1440/390 下的实机截屏归档至 `交付/四版_3_1_正文引擎/`，发短任务单 `交付/codex_tasks/3.1-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `四版_3_1_正文引擎` 后推进 `3.2`。中文回复。

---

### 小阶段 3.2：配图系统（`SlotImage`）、无图「文字卡」与矢量插画色调统合

- **现状深度诊断**：
  - 站内有 `site/src/SlotImage.jsx`、`slots.css`、200+ 张 `site/public/images/illustrations/*.svg` 意象插画，以及无授权照片时的 `.photo-text-card` 与图片故障时的 `.photo-fallback`。
  - 当前 `.reader-photo` 左侧图区背景色与矢量插画的米色底略有色差，`.photo-text-card` 偏素，`.image-caption`（「意象配图 · 非本人经历照片」）在部分窄屏图上略压主体画面。
- **修改位置**：`site/src/slots.css`、`site/src/redesign-theme.css`、`site/src/SlotImage.jsx`（只读核查或极轻样式类）。
- **关键美术规格**：
  1. **意象插画无框融入纸面**：精准对齐 `.reader-photo`、`.fragment-photo` 与 `.slot-image` 底色为插画原生暖纸底（`#f2ede2`），微调 `saturate(.88) contrast(.98)`，使插画仿佛直接印在暖米棉纸上，消除贴图感。
  2. **手工活版「文字卡」与回退卡**：为 `.photo-text-card` 与 `.photo-fallback` 设计带双细线边框、衬线大字标题、左上小眉标与暖木色角标的手工书签卡样式，让「暂无授权照片」也成为一道克制耐看的编辑设计，而非缺图残缺感。
  3. **意象配图说明签**：优化 `.image-caption` 在桌面左下与 390 窄屏下的尺寸、半透明暖纸底与边距，保证既清晰交代「意象配图 · 非本人经历照片」又不遮挡插画核心图形。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（3.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 3.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 3.2：配图系统、无图文字卡与矢量插画色调统合」。
>
> 请先阅读 `site/src/SlotImage.jsx`、`site/src/slots.css`、`site/src/image-slots.json` 并抽查 `site/public/images/illustrations/` 中数张代表 SVG 插画的原生底色与配色，再完成以下统一打磨（严禁修改图片路径、授权声明与 `alt` 文本）：
> 1. 校准 `.reader-photo`、`.fragment-photo` 及 `.slot-image` 容器底色与细微纸边内框，让全部矢量意象插画仿佛直接印制在暖棉纸上，消除画面接缝与冷灰底色。
> 2. 重塑 `.photo-text-card`（暂无授权照片的文字卡）与 `.photo-fallback`（图片加载失败回退卡），采用活版印刷书签卡片构图（双细线内框、暖纸底、衬线标题、苔藓/木色眉标），确保在缺图或断网状态下依然美观体面。
> 3. 优化 `.image-caption` 在 1440 与 390 下的排布与留白，保证文字清晰且不压住核心插画。
>
> 完成后构建并用 `python3 tools/site_audit.py --faults` 实测正常配图与拦截图片后的 `.photo-fallback` 画面，保存截屏至 `交付/四版_3_2_配图统合/`，发短任务单 `交付/codex_tasks/3.2-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `四版_3_2_配图统合` 后推进 `3.3`。中文回复。

---

### 小阶段 3.3：首次访问引导卡（`FirstVisitCard`）与阅读关联路径精修

- **现状深度诊断（此前未改版模块！）**：
  - 代码中存在 `site/src/FirstVisitCard.jsx`、`first-visit.css`、`first-visit.js`，用于辅助引导首次访客理解站点结构与进入故事，目前仍沿用旧版样式。
  - 同时，阅读器内的「往旁边，再走一小步」（`.related-stories`）与「回到上一片」在连续漫游多篇故事时，可以呈现更清晰的阅读步数与温和反馈。
- **修改位置**：`site/src/first-visit.css`、`site/src/redesign-theme.css`、`site/src/FirstVisitCard.jsx`（核查引用位置与样式，保留文案边界）。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（3.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 3.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 3.3：首次访问引导卡与阅读关联路径精修」。
>
> 请先阅读 `site/src/FirstVisitCard.jsx`、`site/src/first-visit.css`、`site/src/first-visit.js` 并查找其在 `SpacesLayer.jsx` 与 `ContentLayer.jsx` 中的全部引用位置，完成以下美学与可用性统一：
> 1. 将 `FirstVisitCard` 全面迁移至 `design-tokens.css` 暖纸木语言（细线纸卡、左侧木色装订竖线、清晰的高对比行动链接、柔和关闭/折叠态），彻底消除旧版绿灰卡片的割裂感。
> 2. 精修阅读器中 `.story-map-link`（关联人物与事件入口）与 `.related-stories`（相邻片段）的悬浮态、聚焦环、触屏间距与「回到上一片」返回条，保证连续点击 3 篇关联故事再逐级返回时滚动与焦点稳定。
>
> 完成后构建并采集含 `FirstVisitCard` 的页面（首次进入六空间/近况）与多篇故事跳转的 1440/390 截屏至 `交付/四版_3_3_引导与关联/`，发短任务单 `交付/codex_tasks/3.3-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `四版_3_3_引导与关联` 后推进 Phase 4（`4.1`）。中文回复。

---

## Phase 4 · 散页工作台（`#fragments`）与星图（`Atlas`）全景重构（3 个小阶段：`4.1 ~ 4.3`）

### 小阶段 4.1：星图（`Atlas`）手工纸线美学重构与 390 窄屏紧凑排布

- **现状深度诊断**：
  - `22_new_fragments_1440.png` 显示左侧 `Atlas` 星图已经换上暖纸底，但 SVG 曲线颜色仍偏旧冷灰（`#cfd2c7` / `#647e59`），中心圆点与 12 个节点大小层次平淡，四个线索标签（「两条路」「手边」「声音」「一起」）在未悬停时略显零散；在 390 窄屏下，`atlas-panel` 高度固定 `305px` 且星图绝对定位在右侧，与左下文案距离较紧。
- **修改位置**：`site/src/App.jsx`（`Atlas` 组件 SVG 配色常量）、`site/src/redesign-theme.css`。
- **关键美术规格**：
  1. **呼应参考图 `01` 左页**：将 12 条贝塞尔曲线改为极细的暖麻线灰棕（常态 `rgba(130, 118, 100, 0.42)`，点亮/关联态转为深苔藓绿 `#3a5742` 线宽 `1.6`），中心圆点采用双层压印钉扣质感（外浅环＋内木棕/苔藓芯），悬停节点时关联故事的细线与圆点同步优雅点亮。
  2. **顶部小署名与底部翻页**：统一 `.signature` 与首页小署名风格，优化「替我翻一页 ↗」按钮与「上次翻到」纸签的留白呼吸感。
  3. **390 窄屏不拥挤**：核查 390×844 下 `.atlas-panel` 左侧文字、右下「替我翻一页」与右侧星图的相对间距，确保 0 重叠、0 截断、节点点击热区合理。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（4.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 4.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 4.1：星图（`Atlas`）手工纸线美学重构与 390 窄屏精修」。
>
> 请先打开 `参考/图/01_已选午后纸木.png`（观察左页细线辐射与小纸签气质）与 `交付/首轮视觉验收/22_new_fragments_1440.png`，阅读 `site/src/App.jsx` 中的 `Atlas` 组件与 `site/src/style.css` 中 `.atlas*` 样式：
> 1. 升级 `Atlas` SVG 连线与节点视觉：将冷灰连线替换为暖麻线棕灰，悬停/聚焦某节点时，自身与 `related` 关联路径清晰点亮为深苔藓绿；为 4 个主线索标签（「两条路」「手边」「声音」「一起」）增加极轻的暖纸微底衬，保证线条穿过标签时文字依然清晰可读。
> 2. 精修 1440 与 390 窄屏下的 `.atlas-panel` 布局：重点检查 390×844 下星图、中心当前故事名、底部「替我翻一页 ↗」与「上次翻到」条之间绝不重叠、不裁切。
> 3. 严禁更改 12 个节点的 `aria-label`、打开故事回调与随机翻页功能。
>
> 完成后构建并采集 1440（常态＋悬停节点点亮态）与 390 窄屏截屏至 `交付/四版_4_1_星图重构/`，发短任务单 `交付/codex_tasks/4.1-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `四版_4_1_星图重构` 后推进 `4.2`。中文回复。

---

### 小阶段 4.2：散页桌面（`.scatter-stage`）防重叠根治、厚纸卡与贴纸 `P102` 精修

- **现状深度诊断（必须根治的实机缺陷！）**：
  - 在第二轮实机截屏 `交付/首轮视觉验收/22_new_fragments_1440.png` 中明确暴露了两个排版碰撞 Bug：
    1. 右下角说明语 `.stage-aside`（「随手翻翻。碰到哪一页，就从哪一页开始。」）与右下角第 4 张纸卡的副标题 `协作方法` 直接重叠在一起！
    2. 中间的黄色贴纸 `.sticker`（`P102`「有思路，然后呢？」）左上角压住了右上角第 2 张纸卡的标题 `拼积木时，手也在想事情` 与标签 `生活片段`！
- **修改位置**：`site/src/redesign-theme.css`（精准覆盖 `.fragment-slot--0/1/2/3`、`.sticker`、`.stage-aside` 在 1440 / 1120 / 760 / 390 全部断点下的几何坐标）。
- **关键几何与视觉规格**：
  1. **四卡＋一贴纸＋一句旁白的黄金非碰撞坐标网格**：在桌面（1440 / 1280 / 1024）与窄屏（390）下分别通过 Playwright 读取 4 张卡片、1 张贴纸与 `.stage-aside` 的 `getBoundingClientRect()`，用代码断言 **标题文字区与 `.stage-aside` 零重叠、贴纸不遮挡任何卡片标题文字**！
  2. **实体拍立得/厚明信片质感**：为 `.fragment-frame` 增加细腻的双层纸边厚度、轻微纸面暖高光与柔和落桌接触影，悬停微抬时投影自然加深扩散。
  3. **3 组共 12 张卡全遍历检查**：分别切到 `01/03`、`02/03`、`03/03` 三页逐页截屏核对。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`reference-motion`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（4.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 4.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`reference-motion`、`web-acceptance` 四个 Skill，执行「小阶段 4.2：散页桌面防重叠根治与厚纸卡精修」。
>
> 请先查看 `交付/首轮视觉验收/22_new_fragments_1440.png` 中发现的两处文字遮挡问题（`.stage-aside` 与右下卡片文字重叠、贴纸 `P102` 压住右上卡片标题），在 `site/src/redesign-theme.css` 中彻底根治并升级散页桌面质感：
> 1. 重新校准 `.fragment-slot--0/1/2/3`、`.sticker` 与 `.stage-aside` 在宽屏（1440）、中屏（1120）与窄屏（390）下的百分比坐标与宽高比例，确保 **4 张卡片标题区域与贴纸、`stage-aside` 绝对零重叠**（将 `.stage-aside` 移至干净无卡的留白区或底栏上方安全区）。
> 2. 升级 `.fragment-frame` 的厚明信片质感（微圆角、暖白纸面、细腻纸边线、悬浮抬起阴影扩散）与卡片底部 `.fragment-caption` 的衬线标题／淡灰分类对齐。
> 3. 编写自动化碰撞检测断言，在真实 Chromium 中对 1440 与 390 的 `01/03`、`02/03`、`03/03` 全部 3 组页面校验零文字重叠、零水平溢出，并重点复验 P105 390 模拟触控打开 → 人物005 → 返回即点收起回原卡。
>
> 完成后构建并归档 3 组页面实机截屏与碰撞断言结果至 `交付/四版_4_2_散页防重叠/`，发短任务单 `交付/codex_tasks/4.2-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `四版_4_2_散页防重叠` 后推进 `4.3`。中文回复。

---

### 小阶段 4.3：目录模式（`.story-index`）编辑式书目、顶底栏统一与 Gate 2 简报产出

- **现状深度诊断**：
  - 散页页切换到「目录」模式（`mode === 'index'`）时，展示全部 12 篇故事的索引列表；顶栏（`.fragments-header`）放了「搜索」「封面/散页/目录」「内容试写」「六空间」「3D 手记」「一点经历，一点还没想完的事」共 6 组元素，在中等宽度下略显拥挤；底栏（`.fragments-footer`）的分页箭头与功能按钮也需要统一纸木精细感。
- **修改位置**：`site/src/redesign-theme.css`（及 `site/src/App.jsx` 仅当需补轻量样式类）。
- **Gate 2 汇总交付**：本小阶段通过 Codex 复验后，自动生成 **`交付/Gate2_审核简报.md`**（汇总 Phase 2 + 3 + 4 的开卡、独立 3D 手记、12 篇正文、配图文字卡、星图与散页/目录全套前后帧与零重叠验证），呈交 **Gate 2** 请作者中期审阅！
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（4.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷二_Phase2-4_动效物理_编辑阅读与散页重构.md` 的「小阶段 4.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 4.3：目录模式编辑式书目、散页顶底栏精修与 Gate 2 简报产出」。
>
> 请完成以下收口工作（保留全部按钮功能、无障碍名称与旧深链）：
> 1. 将目录模式 `.story-index` 精修为出版物目录页质感：等宽双位序号（`01`~`12`）、宋体/衬线故事题名、右对齐温和分类签、细线底分隔、悬浮暖纸底高亮与箭头微移反馈；确保 390 窄屏下单行或多行舒适不挤压。
> 2. 梳理 `.fragments-header` 与 `.fragments-footer` 在 1440、1024 与 390 三个宽度下的间距、分组呼吸与按钮高度（触点 ≥44px），让「封面 / 散页 / 目录」切换态清晰雅致，不拥挤换行。
> 3. 构建并运行完整 `python3 tools/site_audit.py`，采集 1440 与 390 目录模式截屏至 `交付/四版_4_3_目录与收口/`，发短任务单 `交付/codex_tasks/4.3-r1.md` 推送并自动接回 Codex `PASS`。
> 4. 保存校验快照 `四版_4_3_阶段二三封口`，编写一页浓缩的 `交付/Gate2_审核简报.md`（汇总 Phase 2–4 的关键前后对比帧、零重叠/零告警实测数据与作者过目清单），更新 `CONTINUE_HERE.json` 并停机呈交 **Gate 2** 给作者审核。中文回复。
