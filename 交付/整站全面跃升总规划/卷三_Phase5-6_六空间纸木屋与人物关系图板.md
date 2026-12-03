# 卷三 · Phase 5–6：六空间纸木微缩屋与人物关系图板材质、联动与可读性跃升

> **本卷覆盖**：`Phase 5`（`5.1`、`5.2`、`5.3`）与 `Phase 6`（`6.1`、`6.2`、`6.3`），共 **6 个小阶段**。  
> **所属批次**：与卷四（`Phase 7–8`）共同构成「自动批次 3」，在 `Gate 2` 之后由 **Antigravity ↔ 本机 Codex 守护自动连续推进**，直达 **`Gate 3`（整站深度功能与三维场景集中审核）**。  
> **核心目标**：充分利用仓库内**已获准但尚未在房间/图板全面发挥的 PBR 纹理资产**（`site/public/v13/oak-face-base/normal/orm.png`、`oak-end-base.png`、`edge-base.png`、`cloth-base.png`）与 2× 原尺寸清晰度，把「六空间 3D 房间」与「人物关系图板（155 份化名档案＋实体纽带）」打造成整站最具记忆点的立体探索空间。

---

## Phase 5 · 六空间纸木微缩屋（`SpacesLayer` & `RoomStage`）材质与交互跃升（3 个小阶段：`5.1 ~ 5.3`）

### 小阶段 5.1：复用已核 `v13/` 橡木/纸边/织物 PBR 贴图升级 `room-c2.glb` 质感与 5 时段桌灯层次

- **现状深度诊断**：
  - 我们在首轮已把六空间 3D 房间（`room-scene.js` + `room-c2.glb`）的渲染缓冲提升到桌面 `2196×846`（阴影 `2048`）与 390 `692×616`（阴影 `1024`），画质锐度大增；但对照 `参考/图/01_已选午后纸木.png` 与 `参考/图/12_E2纸叠待过目.png`，房间里的木桌、木墙板、地板、小抽屉与抽屉里的纸叠仍偏**哑光纯色块**，缺少真实的木质导管反光、木端面纹理和纸边层叠厚感。
  - **重大资产发掘**：仓库 `site/public/v13/` 中**已经存有并获准使用**全套高质 PBR 贴图：`oak-face-base.png`、`oak-face-normal.png`、`oak-face-orm.png`、`oak-end-base.png`、`edge-base.png`、`cloth-base.png`！无需寻找任何第三方外部素材、零版权风险、零额外付费，即可直接按材质分类赋能给 `room-c2.glb` 的桌面、抽屉侧板、木地板、幕布与纸叠！
- **修改位置**：`site/src/scene/room-scene.js`、`site/src/lighting/desk-lamp.js`、`site/src/lighting/scene-lighting.js`。
- **关键美术与技术规格**：
  1. **精准材质映射（单变量对照）**：遍历 `room-c2.glb` 全部 Mesh，识别木质大面（工作台顶/侧板、底座地板、木柜、墙框）、木端面、抽屉内纸叠（`Paper` / `Sheet`）、幕布织物（`Screen_Cloth`）与金属拉手：
     - 木质面叠加轻度 `oak-face-normal.png` 法线贴图（`normalScale` 控制在 `0.22–0.35` 温和自然，避免油腻塑料感）与 `oak-face-orm.png` 粗糙度微变化；
     - 纸叠与笔记本叠加程序化棉纸 `bumpMap` 与 `edge-base.png` 侧边纸层感；
     - 幕布 `Screen_Cloth` 叠加极淡 `cloth-base.png` 织物纹理。
  2. **台灯（`desk-lamp.js`）与窗光立体层次**：在夜灯 22:00 模式下，微调工作台小台灯（`SpotLight`）的灯罩内壁自发光暖晕与投射在抽屉纸叠上的暖色光斑，使打开「动手（工作台抽屉）」时的纸边高光与抽屉内壁阴影具有微缩摄影棚般的纵深感。
  3. **资源释放与开销控制**：确保所有加载的 PBR 贴图在 `dispose()` 时 100% 释放，不发生 WebGL 显存泄漏；低画质档（`quality === 'low'`）跳过法线/ORM 贴图以保流畅。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`public-release`、`web-acceptance`。
- **建议模型**：`pro`（涉及 GLB 节点材质分类、Three.js PBR 法线/ORM 色彩空间 `NoColorSpace` 配置与内存释放）。

#### 完整执行提示词（5.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷三_Phase5-6_六空间纸木屋与人物关系图板.md` 的「小阶段 5.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`public-release`、`web-acceptance` 四个 Skill，执行「小阶段 5.1：复用已核 `v13/` PBR 贴图升级六空间纸木房间质感与光影层次」。
>
> 请先打开参考图 `参考/图/07_六空间午后.png`、`08_抽屉夜灯.png`、`12_E2纸叠待过目.png`，并检查 `site/public/v13/` 中已获准的 `oak-face-normal.png`、`oak-face-orm.png`、`edge-base.png`、`cloth-base.png` 贴图尺寸与许可归属，再阅读 `site/src/scene/room-scene.js`、`site/src/lighting/desk-lamp.js` 与 `site/src/lighting/scene-lighting.js`：
> 1. 先探明 `room-c2.glb` 内木桌、地板、抽屉侧板、幕布、笔记本与纸叠的准确 Mesh/材质名称（严禁改变任何动画节点名如 `Calendar_Pivot`、`Screen_Cloth`、`Notebook_Spine`、`Drawer_Travel`、`Board_Left_Hinge`、`Small_Drawer_Travel` 与其起止变换值）。
> 2. 在默认画质档下，为木面挂载温和比例的 `oak-face-normal.png`（设为线性 `NoColorSpace`）与轻度粗糙度纹理，为幕布挂载织物微纹，为抽屉纸叠与笔记本挂上棉纸/纸边微纹理；低画质档保持轻量化，并在 `dispose()` 中严格释放全部新增 `Texture`。
> 3. 精调 15:30 午后窗光与 22:00 暖台灯（含 `desk-lamp.js` 灯罩暖晕）对抽屉内壁、纸叠边缘和木底座的受光对比，保证 0 报错/0 警告、不拖垮帧耗。
>
> 完成后构建并用 `python3 tools/site_audit.py` 采集 1440 午后全景、1440 夜灯工作台抽屉、390 夜灯抽屉（含 1:1 局部纸边裁图）及前后渲染耗时对比至 `交付/五版_5_1_房间材质/`，发短任务单 `交付/codex_tasks/5.1-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `五版_5_1_房间材质` 后推进 `5.2`。中文回复。

---

### 小阶段 5.2：六物件镜头构图、展开闭合顺滑度与桌面端默认展开 3D 房间策略

- **现状深度诊断**：
  - 六空间有 6 个可探索实体物件：`now`（此刻 · 桌历）、`interest`（兴趣 · 幕布）、`thought`（思想 · 笔记本）、`make`（动手 · 工作台抽屉）、`together`（一起走过 · 图板）、`unfinished`（未完待续 · 小抽屉）。
  - 目前从 `#spaces` 进入时，3D 房间默认是**收起状态**（只显示一个小按钮「打开 3D 房间 ↗」），削弱了「立体手记」的空间探索惊喜；同时需要逐个实测 6 个物件的镜头推近构图（`room-hotspots.js`）在 1440 与 390 下是否居中舒服、返回全景时是否干净闭合回位、以及音效触发点 `cueMarks` 是否自然。
- **修改位置**：`site/src/SpacesLayer.jsx`、`site/src/scene/RoomStage.jsx`、`site/src/scene/room-hotspots.js`、`site/src/scene/room-stage.css`。
- **关键交互规格**：
  1. **桌面默认展开 3D 房间策略**：在桌面宽屏（`window.innerWidth >= 960`）、非减动效（`!quiet`）、非低画质且用户未手动关闭 3D 的情况下，进入 `#spaces` 默认直接展开纸木房间（390 窄屏仍默认折叠按需打开以保护手机首屏速度与显存）；同时保留显眼的「关闭 3D」按钮、用户偏好记忆及 WebGL 失败无缝回退文字列表。
  2. **6 物件镜头与按钮精修**：逐一核对 6 个物件展开后的相机构图（避免在 390 窄屏下被画布边缘裁掉抽屉前板或桌历顶部），优化画布下方 6 枚实体物件切换卡（`.room-hotspots`）的激活态、木色底边指示线与悬停微动。
  3. **抽屉闭合与路由同步**：严测从 `#space=make` 返回 `#spaces`（全景）以及从 `#space=make` 直接切到 `#space=thought` 时，前一个抽屉必须顺滑闭合回位，浏览器前进/后退栈完全同步。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`reference-motion`、`web-acceptance`。
- **建议模型**：`pro`（涉及 6 物件状态机、相机插值构图与路由历史同步）。

#### 完整执行提示词（5.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`任务/02_页面与代码索引.md` 与 `交付/整站全面跃升总规划/卷三_Phase5-6_六空间纸木屋与人物关系图板.md` 的「小阶段 5.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`reference-motion`、`web-acceptance` 四个 Skill，执行「小阶段 5.2：六物件镜头构图、闭合回位与桌面端默认展开 3D 房间策略」。
>
> 请精读 `site/src/SpacesLayer.jsx`、`site/src/scene/RoomStage.jsx`、`site/src/scene/room-hotspots.js` 与 `site/src/scene/room-stage.css`，完成以下交互与体验升级：
> 1. **桌面宽屏默认展开 3D 房间**：当视口宽 ≥960px、未开启减少动态、画质非低档且访客未主动点击「关闭 3D」时，进入 `#spaces` 自动展开 3D 纸木房间（390 窄屏继续按需点开以保障移动端轻快）；点击「关闭 3D」后即时释放 WebGL 上下文并记住当前会话偏好；WebGL 不可用时零报错安静落回纯文字目录。
> 2. **6 物件全遍历镜头核对**：在真实 Chromium（1440 与 390）依次点击并截屏检查 `now`（桌历）、`interest`（幕布）、`thought`（笔记本）、`make`（工作台抽屉）、`together`（图板）、`unfinished`（小抽屉）共 6 个展开态及「回到全景」闭合态，微调任何裁边过紧的相机视点或切换按钮排布。
> 3. **物件按钮与状态反馈精修**：将 `.room-stage` 顶部标题条、「回到全景 / 关闭 3D」按钮与底部 6 枚物件切换按钮完全融入暖纸木设计 Token，明确区分当前选中物件与悬停态。
>
> 完成后构建并归档 6 物件全遍历测试证据与代表截屏至 `交付/五版_5_2_六物件互动/`，发短任务单 `交付/codex_tasks/5.2-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `五版_5_2_六物件互动` 后推进 `5.3`。中文回复。

---

### 小阶段 5.3：六空间文字侧（`SpacesLayer`）出版级编排与移动端顶部切换条零截断重构

- **现状深度诊断**：
  - 回看早期参考图 `参考/图/08_抽屉夜灯.png` 可以看到 390 窄屏滚动时，六空间顶栏文字曾出现顶部贴边裁切，且移动端 6 枚空间按钮（`01 此刻`~`06 未完待续`）与下方 3D 房间内的 6 枚物件按钮在视觉上略显重复堆叠；桌面端右侧 6 个空间的公开卡片列表与正文详情页也可以更有出版物专栏层次。
- **修改位置**：`site/src/spaces.css`、`site/src/redesign-theme.css`、`site/src/SpacesLayer.jsx`（极轻布局结构核查，不动路由与数据）。
- **关键排版规格**：
  1. **桌面双栏杂志感**：左侧固定目录（`01`~`06` 等宽序号＋衬线名＋极简当前指示竖条）与右侧宽裕阅读流明确区隔；空间总览页 6 条入口行采用清晰的编号、标题、导语、卡片计数与右移箭头反馈。
  2. **移动端零裁切、零重复拥挤**：修复 390 窄屏顶栏（「← 返回 / 回书桌」「六个空间」「搜索」「光照」「开启声音」）吸顶布局与内边距，保证滚动时绝不发生顶部文字被切半；优化 6 个空间快捷格的紧凑间距与激活高亮（苔藓绿底＋清晰深边框，去掉笨重厚棕外框）。
  3. **空间详情卡片精修**：优化单空间内（如 `04 · 动手`、`01 · 此刻`）的公开卡片图文排布、状态标签（「过去的尝试」「学习片段」等）色彩节制与点击直达详情的流畅感。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（5.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷三_Phase5-6_六空间纸木屋与人物关系图板.md` 的「小阶段 5.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 5.3：六空间文字侧出版级编排与移动端零裁切重构」。
>
> 请先阅读 `site/src/SpacesLayer.jsx` 与 `site/src/spaces.css`，并对比 `交付/首轮视觉验收/19_new_spaces_1440_day.png` 与 `20_new_space_make_390_night.png`，完成以下全端排版升级（严禁更改 6 个空间 ID、中文标签、公开卡片内容与旧深链 `#spaces` / `#space=<id>`）：
> 1. **根治 390 窄屏顶栏与空间格拥挤**：重构移动端 `.spaces-topbar` 与空间索引格，确保返回按钮、标题、搜索、光照与声音控件整齐分行、触点 ≥44px、页面上下滚动时绝不裁切文字；将激活空间按钮改为雅致的浅苔藓纸底＋细绿边框（去除突兀的粗棕描边）。
> 2. **桌面端左侧目录与右侧专栏编排**：统一使用 `design-tokens.css` 的等宽序号 `tabular-nums`、衬线标题与细线分隔，精修空间总览行与单空间内部公开卡片（插图框＋序号＋状态签＋标题＋摘要）的视觉呼吸与悬浮反馈。
> 3. **全 6 条空间路线验证**：在真实 Chromium（1440 与 390）逐一进入 6 个空间验证排版、零水平溢出、从首页「人物与事件」进入 `05 · 一起走过` 并点击「回书桌」准确恢复焦点与滚动。
>
> 完成后构建并保存 1440/390 实机截屏至 `交付/五版_5_3_六空间排版/`，发短任务单 `交付/codex_tasks/5.3-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `五版_5_3_六空间排版` 后推进 Phase 6（`6.1`）。中文回复。

---

## Phase 6 · 人物关系图板（`RelationshipMap` / 155 份档案）与实体纽带升华（3 个小阶段：`6.1 ~ 6.3`）

### 小阶段 6.1：3D 图板软木/绒布底板、织物纽带与金属扣 PBR 质感升级

- **现状深度诊断**：
  - 人物关系图板（`map-scene.js`、`map-model.js`、`a32-tie-board.mjs`）目前在 390 下画布已升至 2×（`692×522`，阴影 `1024`），但对照 `参考/图/13_E3纽带待过目.png` 与 `18_new_person052_390_night.png`：
    - 图板外木框、墨绿底板、四张纸牌与拱形纽带仍偏程序化纯色塑料感；
    - 纽带与纸牌扣点（档案扣/书签扣）的接触阴影在高光角度下还可以更扎实立体。
- **修改位置**：`site/src/scene/map-scene.js`、`site/src/scene/map-model.js`、`site/src/scene/a32-tie-board.mjs`。
- **关键材质与光影规格**：
  1. **复用已核 `v13/` PBR 贴图**：
     - 给图板深绿桌面底板与木框分别挂上极轻的 `v13/cloth-base.png`（细密绒布/桌面垫感）与 `v13/oak-face-normal.png`（木框微木纹）；
     - 给拱形关系纽带叠加 `v13/cloth-base.png` 织物纹理与更真实的漫反射粗糙度（`roughness: 0.85`），让蓝灰/暖米/棕褐纽带真正像「织布带」而非塑料弧片；
     - 给金属/木质扣钉（pins/fasteners）调校更克制的微光泽金属度与高光反射，增强扣点锚定感。
  2. **纸牌字面清晰度**：检查 `map-model.js` / `a32-tie-board.mjs` 动态 Canvas 绘制纸牌贴图（`我`、`人物052`、`P110`、`事件 2026-10-29`）的分辨率与 `anisotropy`（设为 `renderer.capabilities.getMaxAnisotropy()` 的合理值如 `4` 或 `8`），大幅提升斜视角下纸牌文字的锐利度！
  3. **资源释放**：确保全部新增 `Texture` 与 `CanvasTexture` 在切换人物或退出图板时完整 `dispose()`。
- **建议 Skill**：`context-checkpoint`、`spatial-scene`、`public-release`、`web-acceptance`。
- **建议模型**：`pro`（涉及 3D 纽带几何/材质、各向异性过滤与显存生命周期管理）。

#### 完整执行提示词（6.1）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷三_Phase5-6_六空间纸木屋与人物关系图板.md` 的「小阶段 6.1」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`spatial-scene`、`public-release`、`web-acceptance` 四个 Skill，执行「小阶段 6.1：人物关系图板 3D 材质、织物纽带与纸牌各向异性清晰度升级」。
>
> 请先打开参考图 `参考/图/09_人物052图板.png`、`13_E3纽带待过目.png` 及当前 `交付/首轮视觉验收/18_new_person052_390_night.png`，阅读 `site/src/scene/map-scene.js`、`site/src/scene/map-model.js` 与 `site/src/scene/a32-tie-board.mjs`：
> 1. **复用已核 `v13/` 资产提升实物感**：在默认画质档下，为图板木框挂上轻度 `v13/oak-face-normal.png`，为底板与拱形纽带挂上 `v13/cloth-base.png` 织物肌理与高粗糙度漫反射，为四张纸牌挂上细棉纸微纹，为扣钉调整自然暖铜/深木质感（低画质档跳过额外贴图，并在 `dispose()` 中彻底释放）。
> 2. **纸牌文字斜视角锐度**：为纸牌动态 Canvas 贴图开启合适的 `anisotropy`（如 `Math.min(8, renderer.capabilities.getMaxAnisotropy())`）并检查贴图分辨率，显著减少斜看 `人物052`、`P110`、`事件` 纸牌时的模糊发虚。
> 3. **严守射线命中与动画契约**：不得破坏 `closestTie` 拾取、事件牌铰链 `eventHinge` 抬起角度与 `tieCamera` 镜头位置。
>
> 完成后构建并采集 1440 与 390（15:30 日光与 22:00 夜灯）下人物052 与人物005 图板实机截屏（含 390 1:1 扣点纽带局部裁图）至 `交付/五版_6_1_图板材质/`，发短任务单 `交付/codex_tasks/6.1-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `五版_6_1_图板材质` 后推进 `6.2`。中文回复。

---

### 小阶段 6.2：实体纽带与 HTML 事件列表双向高亮联动 + 155 份化名档案浏览性能优化

- **现状深度诊断**：
  - 仓库 `site/public/people/` 共有 **155 份化名人物档案**（`人物001.json` ~ `人物155.json` + `index.json`），其中像 `人物005` 有 39 条事件。
  - 目前图板 3D 场景与下方 HTML 列表的交互仍偏单向：悬停或键盘聚焦下方事件列表项时，3D 图板上的对应纽带与事件牌反馈不够直观；同时需要检查在 155 份人物目录列表（`directory` 视图）中快速切换、按主题/年份/等级/关键词筛选时的响应速度与空状态提示。
- **修改位置**：`site/src/scene/RelationshipMap.jsx`、`site/src/scene/a32-tie-controls.jsx`、`site/src/scene/map-scene.js`、`site/src/scene/a31-map-from-ties.mjs`。
- **关键交互与工程规格**：
  1. **实体带与文字列表深度互应**：点击/聚焦实体带对应的完整事件名按钮、图例卡或列表高亮项时，3D 图板与 HTML 选中态保持严格同步，并确保通过实体带与通过下方文字列表点击进入的**绝对是同一条已核事件**（人物052 → `2026-10-29 / rank 1 / 活动计分网页与规则确认`；人物005 → `2026-06-22 / rank 18 / 整理高校排名表并聊到拼积木`）。
  2. **155 份档案目录检索与筛选流畅度**：优化人物目录筛选与事件列表渲染（如使用 `useMemo` / 轻防抖避免输入关键词时重复重建列表），补充清晰的筛选无结果空状态（「当前筛选条件下暂无公开事件 · 重置筛选」）。
  3. **只看列表模式与深链**：核查点击「只看列表」切回纯 HTML 列表模式及再次切回 3D 图板时的状态保持、焦点管理与显存清理；复验 `#/people/人物052`、`#/people/人物005` 旧深链直达。
- **建议 Skill**：`context-checkpoint`、`reference-motion`、`spatial-scene`、`web-acceptance`。
- **建议模型**：`pro`（涉及双端状态同步、155 档案异步拉取与核心往返路线契约）。

#### 完整执行提示词（6.2）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`任务/02_页面与代码索引.md` 与 `交付/整站全面跃升总规划/卷三_Phase5-6_六空间纸木屋与人物关系图板.md` 的「小阶段 6.2」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`reference-motion`、`spatial-scene`、`web-acceptance` 四个 Skill，执行「小阶段 6.2：实体纽带与文字列表双向联动及 155 份档案筛选体验优化」。
>
> 请先阅读 `site/src/scene/RelationshipMap.jsx`、`site/src/scene/a32-tie-controls.jsx`、`site/src/scene/map-data.js` 与 `site/src/scene/a31-map-from-ties.mjs`（严禁改动 `a31-public-ties.json` 与 `public/people/*.json` 中任何化名、关系含义、日期粒度与授权内容）：
> 1. 强化 3D 实体纽带与下方 HTML 文字列表的视觉同步呼应：当前高亮事件或关联故事在 HTML 列表与顶部完整事件按钮上拥有明确、克制的暖纸高亮与左竖标，键盘 Tab 聚焦与鼠标点击均可稳定定位同一已核事件。
> 2. 检查并优化 155 份人物目录浏览及单人多事件（如人物005 的 39 条事件）下的搜索/主题/年份/等级联合筛选体验，补充清晰的筛选空状态与一键重置按钮。
> 3. 完整复测「只看列表 ↔ 显示 3D 图板」切换、WebGL 不可用自动落回纯文字列表、旧深链 `#/people/人物052` 与 `#/people/人物005`，以及 P110（滚动 126→126）和 P105（390 模拟触控回正文即点收起）全链路无回归。
>
> 完成后构建并输出验证证据至 `交付/五版_6_2_图板联动/`，发短任务单 `交付/codex_tasks/6.2-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `五版_6_2_图板联动` 后推进 `6.3`。中文回复。

---

### 小阶段 6.3：图板 390 窄屏头部防孤字换行根治、图例/筛选器与事件详情卡精修

- **现状深度诊断（必须根治的实机排版问题！）**：
  - 在 `交付/首轮视觉验收/18_new_person052_390_night.png` 中可以看到：
    1. 390 窄屏下人物052 卡片左上角的副标题 `学习与协作 · 4 条事` / `件` 仍然发生难看的单字换行（「件」掉到第二行），右侧三枚按钮（「只看列表」「回到故事」「回书桌」）挤成不整齐的两行。
    2. 筛选区的 4 个表单控件（搜索事件、主题、年份、等级）与下方事件详情卡（`参考/图/10_人物005事件.png`）的「经过」「公开关联」「关联故事引文块」在字号层级和间距上还可以更有出版级档案卡的精致感。
- **修改位置**：`site/src/scene/relationship-map.css`、`site/src/scene/a32-ties.css`、`site/src/redesign-theme.css`。
- **关键排版规格**：
  1. **根治 390 头部孤字换行**：在 `max-width: 760px` 下将 `.relationship-map` 头部改为干净的上下两行布局——第一行左为衬线人物名（`人物052`）＋单行不折断副标（`学习与协作 · 4 条事件`），第二行为等高整齐的操作按钮条（「只看列表」「回到故事」「回书桌」），彻底告别孤字换行与参差挤压！
  2. **完整事件名按钮与三枚图例卡**：让「活动计分网页与规则确认 ↗」成为画布下方的核心纸质行动条，三枚图例卡（「学习与协作」「档案扣」「书签扣」）对齐等高、字重清晰。
  3. **事件详情档案卡精修**：精修日期等宽眉标（`2026-06-22`）、衬线事件大题名、「经过」正文行距 `1.9`、公开关联说明与底部的关联故事引文卡（左木棕竖线＋暖纸底），确保在 1440 与 390 下阅读极度舒适。
- **建议 Skill**：`context-checkpoint`、`frontend-design`、`web-acceptance`。
- **建议模型**：`flash`。

#### 完整执行提示词（6.3）

> 请以总控兼前端负责人身份，读取 `CONTINUE_HERE.json`、`AGENTS.md` 与 `交付/整站全面跃升总规划/卷三_Phase5-6_六空间纸木屋与人物关系图板.md` 的「小阶段 6.3」，留在 `antigravity/redesign` 分支。本轮请调用 `context-checkpoint`、`frontend-design`、`web-acceptance` 三个 Skill，执行「小阶段 6.3：人物图板 390 头部孤字换行根治与事件详情档案卡精修」。
>
> 请先对照 `交付/首轮视觉验收/18_new_person052_390_night.png`、`21_new_person005_390_night.png` 与 `参考/图/10_人物005事件.png`，阅读 `site/src/scene/relationship-map.css`、`site/src/scene/a32-ties.css` 与 `site/src/redesign-theme.css`：
> 1. **彻底根治 390 窄屏头部孤字换行**：重新排布 `.relationship-map` 头部（人物标题＋副标信息独立成行，操作按钮「只看列表 / 回到故事 / 回书桌」整齐成排且触点 ≥44px），在 390×844 与 360×740 下用 DOM 边界检测确认 `学习与协作 · 4 条事件`、`学习与协作 · 39 条事件` 绝不折成孤字。
> 2. **筛选表单与图例卡精修**：统一搜索输入框、三个下拉选择器（主题/年份/等级）与三枚图例卡的高度、暖纸底、细边框、高对比焦点环与 390 两列对齐网格。
> 3. **事件详情档案卡出版级排版**：精修打开事件后的卡片（如人物052「活动计分网页与规则确认」与人物005「整理高校排名表并聊到拼积木」），优化日期眉标、衬线题名、「经过」正文行距、公开关联注记、关联故事引文块与「回到时间线」按钮。
>
> 完成后构建并采集 1440 与 390 下人物052 图板、人物005 时间线与人物005 事件详情卡实机截屏至 `交付/五版_6_3_图板排版/`，发短任务单 `交付/codex_tasks/6.3-r1.md` 推送并自动接回 Codex `PASS`，保存快照 `五版_6_3_图板排版` 后进入卷四 Phase 7（`7.1`）。中文回复。
