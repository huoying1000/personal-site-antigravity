# 卷四 · Phase 7–8：近况作品、全局搜索与「问路」助手、自然声景、时钟光影及纯文字/打印兜底

> **本卷覆盖**：`Phase 7`（`7.1`、`7.2`、`7.3`）与 `Phase 8`（`8.1`、`8.2`、`8.3`），共 **6 个小阶段**。  
> **终审关口**：接续卷三自动跑完本卷 6 个小阶段后，生成 **`交付/Gate3_审核简报.md`**，呈交 **`Gate 3`（作者整站体验集中审核：六空间、人物图板、近况/搜索/问路、声景与纯文字页全覆盖过目）**。  
> **核心目标**：消灭整站所有「角落里的旧样式与体验断点」——把此前尚未深改的 `ContentLayer`、`GlobalSearch`、`a34-lookup`（问路）、`site-audio`、`LightingControl`、`stories.html` 纯文字无障碍页与打印样式全部纳入同一套纸木手记品质标准。

---

## Phase 7 · 近况作品、全局搜索与「问路」探索系统升级（3 个小阶段：`7.1 ~ 7.3`）

### 小阶段 7.1：近况与作品（`ContentLayer`）杂志专栏式重构与全站返回语境统一

- **现状深度诊断**：
  - 首页「近况与作品」直接通往 `ContentLayer.jsx`（`#/content` 与 `#/content/<id>`），数据来自 `content-pieces.json`、`content-site.json`、`public-content.json`，涵盖「经历、想法和计划」多板块条目与单篇长文详情。
  - 目前它虽已染上暖纸底色，但整体卡片网格、板块筛选标签、状态徽标（「内部运行」「尝试」「记录中」等）、顶部返回栏与单篇详情阅读页仍偏早期线框稿，与首页、正文阅读器的精致度还有落差。
- **修改位置**：`site/src/ContentLayer.jsx`、`site/src/content.css`、`site/src/redesign-theme.css`。
- **关键美术与结构规格**：
  1. **杂志目录式条目卡片**：重构 `#/content` 列表卡片——顶部等宽日期（`tabular-nums`）＋克制状态签（暖苔藓/浅木色细边胶囊，拒绝花哨高亮彩块）、宋体标题、舒展两行摘要、配图柔和融入暖纸底，明确主次层级。
  2. **单篇长文专栏阅读器**：优化 `#/content/<id>` 单篇详情页的版心行长（`36em`）、段落间距、插图留白、返回列表（「全部近况与作品」）与「回书桌」双返回层级，确保从任意深链进入都知道自己在哪一层、如何回退。
  3. **整站返回语境核对**：与 `SpacesLayer` 的顶栏高度、字体、返回箭头风格完全统一，实现「无论从首页点哪一个入口，进出节奏与顶栏秩序完全一致」。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-app-development`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（7.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷四_Phase7-8_近况搜索问路_声景光影与纯文字兜底.md` 的「小阶段 7.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-app-development`、`web-acceptance` 四个 Skill，执行「小阶段 7.1：近况与作品（`ContentLayer`）杂志专栏式重构与顶栏返回统一」。
>
> 请先精读 `site/src/ContentLayer.jsx`、`site/src/content.css` 并抽看 `site/src/content-pieces.json` 结构，在严格保留全部公开条目 ID、日期、状态文本、历史栈深度（`contentIndexDepth`）与深链 `#/content` / `#/content/<id>` 的前提下完成升级：
> 1. **顶栏与筛选条统一**：将 `.content-layer` 顶栏（「← 回书桌」「开启声音」「近况与作品」）与板块筛选控件对齐 `SpacesLayer` 与 `design-tokens.css` 的暖纸木标准，触点 ≥44px，390 窄屏不挤压换行。
> 2. **列表卡片编辑式重塑**：优化条目卡片的图文比例、等宽日期眉标、克制状态标签、宋体标题与摘要对比度，告别同质灰框堆砌。
> 3. **单篇详情长文排版**：精修单篇详情页的阅读版心（桌面 `36em`）、段距、插图展示、底部返回列表与「回书桌」操作区，并测试右下角悬浮搜索按钮 `.global-search-fab` 在 390 窄屏下不遮挡正文末行文字。
>
> 完成后构建并采集 1440 与 390 下 `#/content` 列表页、筛选态与单篇详情页实机截屏至 `交付/六版_7_1_近况作品/`，发短任务单 `交付/codex_tasks/7.1-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `六版_7_1_近况作品` 后推进 `7.2`。中文回复。

---

### 小阶段 7.2：全局搜索（`GlobalSearch`）交互体验跃升与智能高亮检索（Codex 可协同）

- **现状深度诊断**：
  - 全局搜索（`GlobalSearch.jsx` + `search.css`，支持顶部按钮与 `⌘K / Ctrl+K` 快捷键）可跨「内容 · 人物 · 空间」三大类即时检索。
  - 可提升点：① 弹窗视觉仍偏传统表单框，缺少实体书「检索抽屉」的纸木精致感；② 匹配关键词在结果标题与摘要中缺少柔和的暖黄/浅苔藓高亮标示；③ 输入前缺少清晰克制的分类引导或最近可搜线索提示，无匹配结果时缺少友好空状态；④ 在 390 窄屏软键盘弹出场景下需要更稳妥的弹窗视口高度（`dvh`）与内部滚动。
- **修改位置**：`site/src/GlobalSearch.jsx`、`site/src/search.css`、`site/src/redesign-theme.css`。
- **关键交互与无障碍规格**：
  1. **纸质检索卡片美学**：采用暖棉纸弹窗（`--paper-sheet`）、顶部搜索栏配等宽 `Esc` 提示键帽、结果按「故事 / 内容 / 人物 / 空间」清晰分组、选中态（键盘 `↑↓` 与鼠标悬停同步）用浅苔藓纸底＋左侧木棕细竖条标识。
  2. **安全关键词高亮**：在 React 渲染层安全切分高亮匹配子串（严禁使用 `dangerouslySetInnerHTML`，杜绝 XSS 风险），用 `<mark>` 暖杏色纸笔高亮渲染。
  3. **完整键盘与焦点闭环**：打开自动聚焦输入框、`↑↓` 循环选中且自动 `scrollIntoView`、`Enter` 打开目标并关闭搜索、`Esc` 或点遮罩关闭并 100% 恢复焦点到原触发按钮（`.cover-search` / `[data-search-toggle]` / `.global-search-fab`）。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-app-development`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（7.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷四_Phase7-8_近况搜索问路_声景光影与纯文字兜底.md` 的「小阶段 7.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-app-development`、`web-acceptance` 四个 Skill，执行「小阶段 7.2：全局搜索（`GlobalSearch`）视觉重塑、安全关键词高亮与键盘体验升级」。
>
> 请精读 `site/src/GlobalSearch.jsx` 与 `site/src/search.css`，在不破坏既有搜索数据源、回调接口（`onOpenContent`、`onOpenPerson`、`onOpenSpace`）与 `⌘K / Esc` 焦点恢复契约的前提下完成升级：
> 1. **检索抽屉视觉重塑**：统一至暖纸木设计 Token，打磨顶部搜索输入框、关闭按钮、底部快捷键提示条、分组标题及结果条目，支持 390 窄屏 `dvh` 自适应高度与平滑内部滚动。
> 2. **安全 `<mark>` 关键词高亮与空态**：采用纯 React 安全文本切分渲染匹配词的柔和暖色荧光笔高亮（禁用 `dangerouslySetInnerHTML`）；完善输入前引导态与无结果空状态（含一键清空查询按钮）。
> 3. **键盘与触控全验证**：实测 `⌘K` 打开、输入「计分」「积木」「人物052」「无匹配词」四种查询、`↑↓` 导航与 `scrollIntoView`、`Enter` 跳转对应页面、以及 `Esc` 关闭后焦点准确回到触发按钮。
>
> 完成后构建并采集 1440 与 390 下搜索初始态、有结果高亮态与无结果空态实机截屏至 `交付/六版_7_2_全局搜索/`，发短任务单 `交付/codex_tasks/7.2-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `六版_7_2_全局搜索` 后推进 `7.3`。中文回复。

---

### 小阶段 7.3：「问路」导航助手（`a34-lookup` / `?ask=1`）全面视觉与可达性翻新

- **现状深度诊断（此前完全被遗忘的隐藏模块！）**：
  - 源码中存在完整的「问路」功能：`site/src/scene/a34-lookup.jsx`、`a34-lookup.css`、`a34-search.mjs` 以及 `site/public/ask/index.json`（23KB 结构化索引），可通过首页 `?ask=1` 启用。
  - 它目前仍是独立于新设计体系之外的旧版弹窗样式，且未经过本轮 1440 / 390 视觉巡检与回归测试。作为「立体手记」总控，整站每一个可达模块都必须保持同一审美水准！
- **修改位置**：`site/src/scene/a34-lookup.css`、`site/src/scene/a34-lookup.jsx`（核查无障碍与焦点）、`site/src/redesign-theme.css`。
- **关键规格**：
  1. 将 `a34-lookup.css` 全面接入 `design-tokens.css`，使其与全局搜索、正文阅读器保持同一纸木卡片语言与中文排版。
  2. 核实 `?ask=1` 开启后，问路弹窗能正确跳转 `story`、`content`、`event`、`person`、`search` 与 `directory` 全部 6 种结果动作，关闭后焦点准确回归 `[data-ask-launch]`。
  3. 核查默认首页不带 `?ask=1` 时零额外首屏加载开销（动态 `import('./scene/a34-lookup.jsx')` 保持按需懒加载）。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（7.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷四_Phase7-8_近况搜索问路_声景光影与纯文字兜底.md` 的「小阶段 7.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 7.3：「问路」导航助手（`a34-lookup`）视觉与可达性翻新」。
>
> 请先完整阅读 `site/src/scene/a34-lookup.jsx`、`site/src/scene/a34-lookup.css`、`site/src/scene/a34-search.mjs` 与 `site/src/App.jsx` 中 `askEnabled / openAsk / AskPanel` 相关代码：
> 1. 核实 `?ask=1` 的入口触发与按需懒加载机制（默认不带 `?ask=1` 时绝不增加首屏体积）。
> 2. 将 `a34-lookup.css` 全面升级为整站暖纸木编辑式弹窗风格（统一字体、留白、结果条目悬浮高亮、390 窄屏安全适配与 ≥44px 触点），消除旧版遗留样式。
> 3. 在真实 Chromium 中打开 `http://127.0.0.1:4285/?ask=1`，实测打开问路弹窗、检索并点击跳转到故事/人物/事件/内容、以及按 `Esc` 关闭后焦点回归 `[data-ask-launch]`，采集 1440 与 390 截屏至 `交付/六版_7_3_问路翻新/`。
>
> 完成后构建，发短任务单 `交付/codex_tasks/7.3-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `六版_7_3_问路翻新` 后推进 Phase 8（`8.1`）。中文回复。

---

## Phase 8 · 自然声景、时间光照体验与无 JS 纯文字/打印兜底（3 个小阶段：`8.1 ~ 8.3`）

### 小阶段 8.1：自然木桌声景与 5 枚物件交互音效细腻化 + 静默容错

- **现状深度诊断**：
  - `site/src/audio/` 包含 1 首木桌氛围循环音 `wood-desk-loop.mp3` 和 5 枚真实物件音效（`sfx01_card_lift.wav`、`sfx02_page_turn.wav`、`sfx03_drawer_slide.wav`、`sfx04_cloth_drop.wav`、`sfx05_tag_land.wav`），由 `site-audio.js` 与 `SoundControl.jsx` 控制。
  - 需要系统审计并精修：① 首访严格静音（未收到访客显式点击「开启声音」前，绝不调用音频播放也不产生浏览器 Autoplay Policy 报错）；② 开启/关闭声音时增加 250ms–400ms 平滑增益淡入淡出（`GainNode` 或渐变音量），避免硬切爆音；③ 切到后台标签页自动柔和暂停、回到前台平稳恢复；④ 任何单个音频 404 或浏览器解码失败时完全静默降级，绝不中断阅读或弹窗操作；⑤ `SoundControl` 按钮在「静音」与「声音已开」两种状态下的视觉指示（极简细线条声波图标＋清晰 `aria-pressed`）更直观雅致。
- **修改位置**：`site/src/audio/site-audio.js`、`site/src/audio/SoundControl.jsx`、`site/src/audio/sound-control.css`。
- **建议 Skill**：`context-checkpoint`、`reference-motion`、`web-acceptance`、`public-release`。
- **建议模型**：`flash`。

#### 完整执行提示词（8.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷四_Phase7-8_近况搜索问路_声景光影与纯文字兜底.md` 的「小阶段 8.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`reference-motion`、`web-acceptance`、`public-release` 四个 Skill，执行「小阶段 8.1：自然木桌声景与交互音效细腻化及容错审计」。
>
> 请精读 `site/src/audio/site-audio.js`、`site/src/audio/SoundControl.jsx`、`site/src/audio/sound-control.css` 与 `site/public/audio-credits.html`（严禁替换未授权音频，继续使用现有 6 个已核声音文件）：
> 1. **首访静音与柔和淡入淡出**：审计确认首访零音频自动播放；在访客主动点击开启/关闭声音及页面前后台切换时，确保音频平滑淡入淡出无爆音杂响，且 `AudioContext` 状态切换不抛异常。
> 2. **音频故障静默容错**：审计并加固加载/解码失败分支，在 Playwright 中模拟拦截所有 `.mp3/.wav` 请求返回 404，验证点击「开启声音」与翻卡/开抽屉时阅读完全不受影响、控制台零未捕获异常。
> 3. **声音控件视觉精修**：优化 `SoundControl` 按钮在首页场景设置、正文顶栏、散页底栏、六空间、近况五个位置的开启/静音视觉辨识度（克制图标＋清晰文字与焦点环，触点 ≥44px）。
> 4. 如实注明「真实扬声器/耳机设备主观听感仍属未测项，待真机人工确认」。
>
> 完成后构建并输出音频容错实测报告与控件截屏至 `交付/六版_8_1_声景容错/`，发短任务单 `交付/codex_tasks/8.1-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `六版_8_1_声景容错` 后推进 `8.2`。中文回复。

---

### 小阶段 8.2：全站时钟光照控制体验升级与 `theme-color` 日夜联动

- **现状深度诊断**：
  - `LightingControl.jsx` 分布在首页「场景设置」、散页底栏、六空间顶栏，控制 `lightingStore`（`auto` 随设备时钟 / `day` 日光 15:30 / `night` 夜灯 22:00）。
  - 可提升点：① 浏览器地址栏/移动状态栏的 `<meta name="theme-color" content="#f2f2ed">` 目前是写死的静态值，可以让它与全站光照或新版底纸 `#f1ede4` 同步微调，在手机端浏览时与网页顶部无缝一体；② 确认跨页面切换（例如在首页切到「夜灯 22:00」→ 进入六空间 → 进入人物052 → 进入散页 → 返回首页）光照模式 100% 同步持久化，且 `localStorage` 被禁用/无痕模式下依然内存级平滑工作不报错。
- **修改位置**：`site/index.html`、`site/src/lighting/LightingControl.jsx`、`site/src/lighting/lighting-control.css`、`site/src/lighting/lighting-store.js`。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（8.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷四_Phase7-8_近况搜索问路_声景光影与纯文字兜底.md` 的「小阶段 8.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`frontend-design`、`web-acceptance` 四个 Skill，执行「小阶段 8.2：全站时钟光照控制体验升级与页面元色联动」。
>
> 请阅读 `site/index.html`、`site/src/lighting/LightingControl.jsx`、`site/src/lighting/lighting-control.css` 与 `site/src/lighting/lighting-store.js`：
> 1. 更新 `site/index.html` 的 `<meta name="theme-color">` 默认值为新底纸暖色 `#f1ede4`，并在光照切换时按需微调页面元色或确保与顶部底纸严丝合缝。
> 2. 精修 `LightingControl` 在首页设置面板、散页底栏与六空间顶栏的视觉统一性与触控面积（≥44px），在实时切换「随时间 / 日光 15:30 / 夜灯 22:00」时校验首页 3D 书桌、六空间 3D 房间与人物图板同步响应且无闪白。
> 3. 在 Playwright 中模拟禁用 `localStorage`（抛出 `SecurityError`）实测光照切换，确认内存级降级正常工作、零报错。
>
> 完成后构建并输出跨页光照同步与禁用存储实测记录至 `交付/六版_8_2_光照同步/`，发短任务单 `交付/codex_tasks/8.2-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `六版_8_2_光照同步` 后推进 `8.3`。中文回复。

---

### 小阶段 8.3：无 JS 纯文字兜底页（`stories.html`）、许可页（`audio-credits.html`）与打印样式统一（直达 Gate 3）

- **现状深度诊断（常被忽略的品质细节！）**：
  - 站点有两个独立静态 HTML 页面：`site/public/stories.html`（无 JS / 读屏 / 低端设备直达的纯文字版入口）和 `site/public/audio-credits.html`（声音素材归因许可页），它们目前仍是独立旧样式。
  - 同时，整站尚无专门的 `@media print` 打印样式——如果读者或评审老师想把某篇故事或整页手记打印/另存为 PDF，浮层、3D Canvas 和按钮会打乱版面。
- **修改位置**：`site/public/stories.html`、`site/public/audio-credits.html`、`site/src/redesign-theme.css`（新增 `@media print` 规则）。
- **Gate 3 汇总交付**：本小阶段通过 Codex 复验后，自动生成 **`交付/Gate3_审核简报.md`**（汇总 Phase 5–8：六空间纸木屋、人物图板 052/005、近况/搜索/问路、声景/光照与纯文字页全套实机对照），正式停在 **Gate 3** 呈交作者集中过目！
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`public-release`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（8.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷四_Phase7-8_近况搜索问路_声景光影与纯文字兜底.md` 的「小阶段 8.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`public-release`、`web-acceptance` 四个 Skill，执行「小阶段 8.3：无 JS 纯文字页、声音许可页、打印样式统一与 Gate 3 审核简报产出」。
>
> 请先阅读 `site/public/stories.html` 与 `site/public/audio-credits.html`（严禁删改任何故事文案、化名与第三方音频版权归因信息）：
> 1. 为 `stories.html` 与 `audio-credits.html` 注入与全站 `design-tokens.css` 一致的暖纸木内联排版样式（暖底纸 `#f1ede4`、暖白正文纸 `#faf7f0`、衬线标题、16px / 1.95 舒展中文行距、清晰返回主站链接与 390 窄屏友好留白），使纯文字兜底页和版权页同样具有实体手记质感。
> 2. 在 `site/src/redesign-theme.css` 末尾新增克制的 `@media print` 规则：隐藏顶部/底部操作按钮、搜索浮层与纯背景 3D 控件，保留清晰黑白/深墨正文、标题与背景注记，方便打印或另存 PDF 阅读。
> 3. 在真实 Chromium 中打开 `/stories.html`、`/audio-credits.html`（1440 与 390）以及模拟 `emulate_media(media="print")` 验证 P110 正文打印版面，保存截屏至 `交付/六版_8_3_兜底与打印/`；发短任务单 `交付/codex_tasks/8.3-r1.md` 推送并自动接回 Codex `PASS`。
> 4. 保存校验快照 `六版_8_3_全站功能完结`，编写浓缩的 `交付/Gate3_审核简报.md`（覆盖 Phase 5–8 全部核心变化、前后原帧索引与待确认项），更新 `CONTINUE_HERE.json` 并停机呈交 **Gate 3** 给作者过目。中文回复。
