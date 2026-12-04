# 卷五 · Phase 9–10：极限性能工程、内存与故障硬化、WCAG 无障碍总检与 V16 合规封包

> **本卷覆盖**：`Phase 9`（`9.1`、`9.2`、`9.3`）与 `Phase 10`（`10.1`、`10.2`），共 **5 个小阶段**。  
> **协作特征**：本卷是 **Codex 工程能力深度发力** 的收官阶段——由 Antigravity 统筹发 `kind=engineering` 与 `kind=review` 任务单，Codex 承担 Vite 生产分包重构、WebGL 内存审计、全故障注入自动化压测与最终独立合规复验，Antigravity 负责代码合入、视觉终验、快照封包与最终简报呈交。  
> **终审关口**：全部 5 个小阶段通过后，输出 **`终版候选_V16`** 快照与 **`交付/Gate4_终审与发布授权简报.md`**，呈交 **`Gate 4`（最终发布前总审）**。

---

## Phase 9 · 极限性能瘦身、加载体验与工程架构硬化（3 个小阶段：`9.1 ~ 9.3`）

### 小阶段 9.1：Vite 生产分包深度瘦身与首屏传输优化（Codex 工程派单 `kind=engineering`）

- **现状深度诊断**：
  - 当前 `npm run build` 每次都会触发 Vite/Rolldown 警告：`Some chunks are larger than 500 kB after minification`，其中 `dispose-model-*.js`（实际打包进了整个 Three.js 核心）高达 `601.71 kB`（gzip `150.25 kB`），主入口 `index-*.js` 高达 `462.63 kB`（gzip `152.03 kB`，捆绑了 `motion` + 业务组件 + 全量 JSON 数据）。
  - 合理拆分供应商分包与延迟加载边界后，能实现：① 彻底消除 >500kB chunk 告警；② 将长生命周期依赖（`react`、`three`、`motion`）独立为强缓存 chunk，改业务代码时浏览器缓存命中率大幅提升；③ 明确量化优化前后的首屏请求数、总字节数与 FCP/LCP。
- **涉及文件与分支**：
  - Codex 交付分支：`codex/9.1-chunking` → 修改 `site/vite.config.js`（`build.rolldownOptions.output.codeSplitting` / `manualChunks` 合理分组，绝不破坏动态 import 顺序与相对路径 `base: './'`）
  - Antigravity 审核合入：`antigravity/redesign`
- **关键工程规范**：
  1. 严格保持 `base: './'`（确保离线目录、子路径与 `tools/version.py restore` 独立端口预览 100% 可用）。
  2. 核验拆分后无循环依赖报错、无 `undefined` 模块初始化问题、所有懒加载页面（`SpacesLayer`、`ContentLayer`、`home-scene`、`room-scene`、`map-scene`、`book-scene`、`a34-lookup`）全部正常秒开。
  3. 输出构建产物大小对比表（优化前 vs 优化后：单 chunk 最大值、首屏总传输 KB、gzip 总 KB）。
- **建议 Skill**：`context-checkpoint`、`web-acceptance`、`public-release`。
- **建议模型**：`flash`（若遇复杂 Rollup/Rolldown 循环依赖再切 `pro`）。

#### 完整执行提示词（9.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷五_Phase9-10_极限性能工程_无障碍合规与V16封包.md` 的「小阶段 9.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`web-acceptance`、`public-release` 三个 Skill，执行「小阶段 9.1：Vite 生产分包深度瘦身与首屏传输优化（Codex 工程派单）」。
>
> 请按双 AI 工程派单流程自主推进：
> 1. 编写 `交付/codex_tasks/9.1-r1.md`（`kind=engineering`），要求 Codex 从当前 HEAD 切出独立分支 `codex/9.1-chunking`，优化 `site/vite.config.js`（及必要的懒加载边界，严禁改动公开数据与视觉呈现）：
>    - 通过 Vite 8 / Rolldown 原生分包策略合理拆分 `react`、`motion`、`three` 核心与 GLTF/场景模块，彻底消除 `Some chunks are larger than 500 kB` 告警；
>    - 严格保留 `base: './'` 与 `preview.allowedHosts: true`；
>    - 在隔离目录实测 `npm run build` 与 `npm run preview`，验证所有 10 条核心路线与懒加载页面 0 报错，并将前后 chunk 体积对比写入 `reviews/9.1-r1-<short8>.json`（附 `deliveryBranch` 与 `deliverySha`）。
> 2. 更新 `CONTINUE_HERE.json` 的 `handoff` 为 `stage="9.1", round=1, kind="engineering", owner="codex"`，推送 `antigravity/redesign` 并启动两段式轮询自动接回 Codex 交付。
> 3. 审阅并合入 `codex/9.1-chunking` 至 `antigravity/redesign`，在本机 VM 执行 `npm run build` 确认 0 >500kB 告警，运行 `python3 tools/site_audit.py` 复验全站路由与性能数据，归档对比表至 `交付/七版_9_1_分包瘦身/`，保存校验快照 `七版_9_1_分包瘦身` 后推进 `9.2`。中文回复。

---

### 小阶段 9.2：空闲温和预取、暖纸骨架等待态与 WebGL 显存零泄漏巡检

- **现状深度诊断**：
  - 访客在首页浏览 2–3 秒后再点击「人物与事件」或「近况与作品」时，若此时才开始拉取 `SpacesLayer` / `ContentLayer` 分包，在慢网下仍会出现短暂等待；
  - 站点共有 **4 个独立的 WebGLRenderer 实例**（首页书桌 `a24-hybrid-renderer.mjs`、六空间房间 `room-scene.js`、人物图板 `map-scene.js`、独立 3D 手记 `book-scene.js`）。此前多轮改版我们新增了程序化棉纸纹理和 `v13/` PBR 贴图，必须做一次系统性显存/上下文释放审计，确保反复进出各 3D 场景 10 次以上不会触发浏览器 `Too many active WebGL contexts` 警告或显存持续上涨！
- **修改位置**：`site/src/App.jsx`（空闲温和预取）、`site/src/redesign-theme.css`（`.route-pending` 细线呼吸态）、`site/src/scene/dispose-model.js` 及 4 个 3D 场景的 `dispose()` 函数。
- **关键工程规格**：
  1. **零抢占空闲预取**：在首页 `DeskHome` 就绪（或处于 `poster` 模式）后，延迟 `1500ms` 并通过 `requestIdleCallback`（带 `setTimeout` 降级）温和调用 `spacesPanel.load()` 与 `contentPanel.load()`（不预取大体积 `.glb` 模型，仅预取轻量 JS/CSS 分包，在 `navigator.connection?.saveData === true` 省流模式下自动跳过预取！）。
  2. **优雅暖纸等待态**：为 `.route-pending` 加入一条极细（`2px`）的暖木色横向呼吸进度条（减动效下静止），确保在 3G 慢网下也有温柔克制的等待体验，同时「返回」与「文字版」按钮立即可用。
  3. **WebGL 显存与上下文循环压测**：编写自动化压力循环脚本——在真实 Chromium 中连续往返「首页 3D 书桌 → 人物052 3D 图板 → 六空间 3D 房间 → 独立 3D 手记 → 返回首页」重复 5 轮，监控 `renderer.info.memory`（`geometries`、`textures`）与控制台，确认 **0 `WARNING: Too many active WebGL contexts`、0 泄漏、0 报错**。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`reference-motion`、`web-acceptance`。
- **建议模型**：`pro`（涉及多 WebGLRenderer 生命周期、显存释放审计与网络省流门控）。

#### 完整执行提示词（9.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷五_Phase9-10_极限性能工程_无障碍合规与V16封包.md` 的「小阶段 9.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`reference-motion`、`web-acceptance` 四个 Skill，执行「小阶段 9.2：空闲温和预取、暖纸等待态与 4 个 WebGL 场景显存零泄漏审计」。
>
> 请完成以下三项深度工程硬化：
> 1. **省流友好的空闲温和预取**：在 `site/src/App.jsx` 中，待首屏稳定后（避开首屏关键渲染，且当 `navigator.connection?.saveData` 为真时跳过），通过 `requestIdleCallback` 温和预取 `spacesPanel` 与 `contentPanel` 轻分包（严禁预取 `.glb` 大模型），并在 Chrome DevTools/Playwright 网络日志中实测确认首次点击「人物与事件」「近况与作品」显著提速。
> 2. **暖纸骨架等待态精修**：在 `site/src/redesign-theme.css` 中为 `.route-pending` 增添克制的 `2px` 暖木色呼吸细线（无全屏毛玻璃，减动效模式静止），验证慢网节流下画面柔和体面。
> 3. **4 场景 WebGL 显存与上下文循环压测**：逐一审计 `a24-hybrid-renderer.mjs`、`room-scene.js`、`map-scene.js`、`book-scene.js` 与 `dispose-model.js` 中所有纹理（含新增程序化 CanvasTexture 与 `v13/` PBR 贴图）、几何体、阴影贴图与 `forceContextLoss / loseContext` 调用；在真实 Chromium 中执行 5 轮连续「首页 ↔ 人物052 ↔ 六空间 3D 房间 ↔ 3D 手记」循环压测，确保零 `Too many active WebGL contexts` 告警、零异常崩溃。
>
> 完成后构建并输出压测与预取日志至 `交付/七版_9_2_预取与显存/`，发短任务单 `交付/codex_tasks/9.2-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `七版_9_2_预取与显存` 后推进 `9.3`。中文回复。

---

### 小阶段 9.3：全链路故障注入自动化验收（WebGL 禁用 / 断网 / 坏存储 / 非法深链）

- **阶段定位**：检验「立体手记」在最恶劣真实用户环境下的底线韧性——确保哪怕老旧设备不支持 WebGL、校园网图片/模型超时、隐私模式禁止 `localStorage`、或旧书签带着非法 Hash 进来，访客依然能体面地读到完整故事、人物和作品。
- **测试矩阵（全部在真实 Chromium 中自动化注入验证）**：
  1. **WebGL 完全禁用**（`--disable-webgl` / `getContext` 返回 `null`）：首页优雅退回高质量 `poster` 静帧＋「重试三维」按钮，三入口全部可点；六空间与人物图板无缝退回纯 HTML 文字列表；3D 手记退回文字阅读。
  2. **GLB 模型与底板请求超时/500**：验证 12 秒超时兜底或立即 `fail()` 触发，不阻塞「读这页」打开正文（`commit()` 照常生效）。
  3. **全部配图与音频 404 拦截**：正文配图展示美观的活版 `.photo-fallback`，音频静默降级不抛未捕获异常。
  4. **`localStorage` 完全禁用（读写抛 `SecurityError`）**：光照、画质、声音与上次阅读记录全部降级为内存态运行，零白屏、零报错。
  5. **非法与历史旧深链轰炸**：测试 `#story=NOT_EXIST`、`#space=unknown`、`#/people/不存在`、`#/content/bad-id`、`#cover`、`#story=P110`、`#story=P105`、`#fragments`、`#spaces`、`#space=make`，确保非法深链安全回落不崩溃、合法旧深链 100% 精准直达。
- **建议 Skill**：`context-checkpoint`、`web-acceptance`、`reference-motion`。
- **建议模型**：`flash`（系统性故障注入测试与发现边界问题即修）。

#### 完整执行提示词（9.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷五_Phase9-10_极限性能工程_无障碍合规与V16封包.md` 的「小阶段 9.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`web-acceptance`、`reference-motion` 三个 Skill，执行「小阶段 9.3：全链路故障注入自动化验收与脆弱点加固」。
>
> 请使用 `tools/site_audit.py --faults`（并视需要补充专项故障注入用例），在真实 Chromium（1440 与 390）对最新生产构建执行 5 类极限破坏性测试：
> 1. 禁用 WebGL（首页静帧回退、三入口、六空间纯文字、人物052/005 纯列表全通）；
> 2. 拦截 `.glb` 返回 500（验证失败回退与「读这页」仍能正常打开 P110 全文）；
> 3. 拦截全部配图与 `.mp3/.wav` 返回 404（验证 `.photo-fallback` 美观可读、音频零未捕获异常）；
> 4. 劫持 `Storage.prototype.getItem/setItem` 抛出 `SecurityError`（验证全站功能正常、零崩溃）；
> 5. 逐一访问 5 条非法深链与 6 条合法历史旧深链（验证无白屏、无死循环、合法深链 100% 直达）。
>
> 若发现任何一处未捕获异常或降级体验瑕疵，立即自主修复并重新构建复测，直至 5 类故障测试 100% 通过、0 未捕获异常；留存故障回退实机截屏与报告至 `交付/七版_9_3_故障容错/`，发短任务单 `交付/codex_tasks/9.3-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `七版_9_3_故障容错` 后推进终章 Phase 10（`10.1`）。中文回复。

---

## Phase 10 · 最终全站无障碍、安全合规与 V16 终版封包（2 个小阶段：`10.1 ~ 10.2`）

### 小阶段 10.1：WCAG AA 对比度全检、纯键盘无鼠标漫游与可访问性树审计

- **阶段定位**：在最终封包之前，对整站做一次严格的 **无障碍（Accessibility）总检**，确保键盘用户、视力弱势用户与辅助技术都能顺畅体验「立体手记」，并严格区分「浏览器可访问性树已测项」与「需真机 VoiceOver/NVDA 人工补测项」。
- **审计清单**：
  1. **自动化对比度计算**：遍历首页（含日/夜纸签）、正文阅读器、散页/目录、六空间、人物图板、近况作品、全局搜索与纯文字页的所有前景色/背景色组合，确保正文与主要交互文字对比度 ≥ 4.5:1（大标题 ≥ 3:1）。
  2. **全程脱离鼠标的纯键盘漫游**：只用 `Tab` / `Shift+Tab` / `Enter` / `Space` / `Esc` / `ArrowLeft` / `ArrowRight` / `⌘K` 走完：① 首页三入口 → ② P110 弹窗焦点陷阱（Tab 不漏到背景 `inert` 层）→ ③ 跳人物052 → ④ 回到故事 → ⑤ `Esc` 收起回书桌 → ⑥ 全局搜索 `⌘K` 选结果 → ⑦ 散页键盘翻页。
  3. **可访问性树与语义地标审计**：核查每个页面均只有一个合理的 `<h1>`、所有图标按钮均有准确中文 `aria-label`、弹窗均带 `role="dialog"` 与 `aria-labelledby`、`inert` 遮罩正确隔离背景。
  4. **真机人工验证检查表**：为作者生成一份精简的《真机/Safari/读屏 5 分钟手测清单》，明确标出自动化替代不了的真机项。
- **建议 Skill**：`context-checkpoint`、`web-acceptance`、`frontend-design`。
- **建议模型**：`flash`。

#### 完整执行提示词（10.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷五_Phase9-10_极限性能工程_无障碍合规与V16封包.md` 的「小阶段 10.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`web-acceptance`、`frontend-design` 三个 Skill，执行「小阶段 10.1：WCAG AA 对比度全检、纯键盘漫游与可访问性树审计」。
>
> 请对最新构建执行完整的无障碍审计与定点修复：
> 1. **WCAG AA 对比度全检**：通过脚本读取首页、正文、散页、六空间、人物图板、近况、搜索各主要文本节点的真实计算色（`getComputedStyle`），检查对比度；凡低于 4.5:1（大字 3:1）处一律微调 `design-tokens.css` 或局部颜色并复测通过。
> 2. **零鼠标纯键盘漫游回归**：在 Playwright 中完全不调用鼠标点击，仅用 `keyboard.press`（`Tab`、`Shift+Tab`、`Enter`、`Escape`、`ArrowLeft/Right`、`Control+k`）完整走通首页 → P110 → 人物052 → 回原段 → 收起回书桌、搜索跳转、散页翻页与场景设置 `Esc` 归位，验证焦点环在每个停驻点清晰可见且弹窗焦点陷阱严密。
> 3. **可访问性树快照核查**：导出核心页面的 Chromium Accessibility Tree 核对 `heading`、`navigation`、`dialog`、`button` 名称完整无重复、无空标签。
> 4. 将审计报表与《真机/Safari/读屏 5 分钟手测清单》写入 `交付/七版_10_1_无障碍总检/`，发短任务单 `交付/codex_tasks/10.1-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `七版_10_1_无障碍总检` 后推进最终收官小阶段 `10.2`。中文回复。

---

### 小阶段 10.2：公开边界合规总检、清理调试开关、最终对照图集与 `终版候选_V16` 封包（直达 Gate 4 终审）

- **阶段定位**：全项目最终总装与封包。对照 `AGENTS.md` 与 `public-release` Skill 的每一条合规红线，逐项核查公开数据、155 份化名档案、资产许可、目录洁净度，按作者在 Gate 1~3 的最终拍板收口临时对照开关，生成与 `远程起点`（V15）同机位同条件的终极前后对照图集，打包校验 **`终版候选_V16`** 并停机等待作者终审与公网发布单独授权！
- **总装与合规红线核查**：
  1. **公开数据与化名零越界**：校验 `site/src/content.json`、`content-pieces.json`、`a31-public-ties.json` 与 `site/public/people/` 155 份档案与 `main`（`432aeebc`）字节级一致（哈希比对确认零意外改动！）。
  2. **静态目录洁净度**：校验 `site/public/` 与 `site/dist/` 中**绝对不包含**参考图、录屏、临时测试脚本、审核报告或旧版本快照。
  3. **第三方许可完整**：校验 `site/public/audio-credits.html`、`site/public/third-party-notices.txt` 与全部引用的 `v13/` / `v14/` / `v15-b1/` 资产均在已核来源清单内，登记所有新增程序化纹理说明。
  4. **按作者决定收口临时预览开关**：根据作者在 Gate 1 选定的最终首页版式设为默认，按需移除或保留「场景设置」内的临时「版式对照」测试下拉（保留 `?layout=A/B` 历史参数兼容）。
  5. **双人双检终审封包**：
     - Antigravity 运行完整 `tools/site_audit.py` 对比 `4288`（`远程起点`）vs `4285`（`终版候选_V16`），归档全套 1440 / 390 终版对比图集至 `交付/终版_V16_总检/`；
     - 发最终复验任务单 `交付/codex_tasks/10.2-r1.md` 给 Codex，拿到 Codex 独立 `PASS` 终审 JSON 报告；
     - 运行 `python3 -X utf8 tools/version.py save 终版候选_V16` 与 `verify 终版候选_V16`，将完整 SHA256、文件清单、已测/未测总表写入 `交付/README.md`、`交付/Gate4_终审与发布授权简报.md` 与 `CONTINUE_HERE.json`。
     - **严禁自动合并 `main`，严禁公网部署**！必须由作者审阅 `Gate 4` 简报并针对 `终版候选_V16` 完整散列另行下达明确授权。
- **建议 Skill**：`context-checkpoint`、`web-acceptance`、`public-release`、`github`。
- **建议模型**：`flash`（如遇遗留回归疑难切 `pro`）。

#### 完整执行提示词（10.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md`、`任务/03_实测与回退.md` 与 `交付/整站全面跃升总规划/卷五_Phase9-10_极限性能工程_无障碍合规与V16封包.md` 的「小阶段 10.2」，留在 `antigravity/redesign` 分支（严禁合并至 `main`，严禁公网部署）。本轮请调用 `context-checkpoint`、`web-acceptance`、`public-release`、`github` 四个 Skill，执行「小阶段 10.2：公开边界合规总检、最终对照图集与 `终版候选_V16` 封包」。
>
> 请严格完成以下终装与合规闭环：
> 1. **公开数据字节级防篡改校验**：对比 `antigravity/redesign` 与 `main`（`432aeebc`）的 `site/src/content.json`、`content-pieces.json`、`public-content.json`、`a31-public-ties.json` 与 `site/public/people/` 全部 155 份档案，确认已核公开内容与化名边界 100% 未被破坏；核查 `site/public/` 与 `site/dist/` 零参考图、零录屏、零测试脚本残留；核验 `audio-credits.html` 与 `third-party-notices.txt` 完整有效。
> 2. **首页版式定版与生产最终构建**：按作者在 Gate 1 确认的首页版式定版（保留 `?layout=A/B` 兼容），清理不再需要的临时调试项；在 `site/` 运行 `npm ci --no-audit --no-fund && npm run build`，确认 0 构建错误、0 >500kB chunk 告警。
> 3. **远程起点（4288）vs 终版候选 V16（4285）全站终极同机位对比**：运行 `python3 tools/site_audit.py --url http://127.0.0.1:4285/ --baseline-url http://127.0.0.1:4288/ --faults --out 交付/终版_V16_总检/`，产出桌面 1440、窄屏 390（日夜＋1:1 裁图）、正文、3D 手记、散页、六空间、人物图板、近况、搜索、问路、纯文字页全套终极对比证据，确认 10 条核心路线与 5 类故障回退 100% 通过、0 控制台错误与警告。
> 4. **Codex 最终独立终审**：写入 `交付/codex_tasks/10.2-r1.md` 并推送 `antigravity/redesign`，自动轮询接回 `handoff/codex-reviews` 的终审 `PASS` JSON 报告。
> 5. **最终封包与 Gate 4 呈交**：执行 `python3 -X utf8 tools/version.py save 终版候选_V16 --note "立体手记整站全面美术与工程跃升终版候选（待作者终审与发布授权）"` 及 `verify 终版候选_V16`，汇总完整 SHA256、性能对比表、回滚点清单与明确未测项（真机、移动 GPU、Safari、读屏、真实设备听感）至 `交付/README.md`、`交付/Gate4_终审与发布授权简报.md` 与 `CONTINUE_HERE.json`，提交推送并停在 **Gate 4** 呈交作者做最终审定。中文回复。
