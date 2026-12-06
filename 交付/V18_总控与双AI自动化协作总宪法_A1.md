# 《立体手记》V18 总控与双 AI 自动化协作总宪法（修订 A1）

> **修订 A1（2026-12-06）**：本文件为首版 + 修订 A1 的合并全文；首版原文件保持不动。改动清单见文末「修订记录」与第 8 章。

> **效力**：V18 全部 10 卷（Phase 18–27，40 个小阶段，10 道 Gate）的唯一上位文件。各卷正文、Codex 每小阶段实现、Claude 与 Antigravity 的审查，凡与本宪法冲突，以本宪法为准；本宪法与 `AGENTS.md` 冲突，以 `AGENTS.md` 为准。
> **撰写基线**：`origin/antigravity/redesign` `8e775f9`（首版宪法提交；A1 起以本文件为准）；`origin/codex/v17-immersion` `a11b026`；`origin/main` `b8e52a9`（V16 合并，PR #1）；标签 `v15-baseline` → `432aeebc`、`v16.0.0`。
> **输入**：`交付/V18_新反重力账号零成本无缝接手总纲.md`；`origin/codex/v17-immersion` 上的《V18 前期调研 · 顶级创意网站构图与交互灵感库》《V18 前期调研 · 多场景与人际展厅深度补充》《V18 前期准备 · 磁盘空间盘点与安全清理建议》、三张七时段参考卡；`site/src/` 实际目录（第 0.4 节逐条列出）。
> **标记约定**：路径后标「现有」= 在 `origin/codex/v17-immersion` `a11b026` 中已存在；标「新建」= V18 指定的新文件位置，Codex 不得改名。

---

## 第 0 章 · 总则

### 0.1 冲突裁决顺序

1. `AGENTS.md`（作者规则）
2. 本宪法（数值红线、契约、路由、矩阵）
3. 各卷正文（`交付/V18_规划书/卷X_*.md`）
4. 阶段内实现判断（只可在前三者未规定处做，且须在阶段回执中登记）

### 0.2 修宪程序

- 修宪由作者指定的主笔（当前：Claude）起草，Codex 用 `tools/v18_doc_lint.py` 核对路径与数值，作者在会话中明确同意后生效，由 Codex 原样推送（S-1.6、§6.9）；每次修订在文末「修订记录」追加一行：日期、提交 SHA、改动条款号、理由。
- Codex 发现红线不可达时，不得自行放宽数值；在阶段回执写 `CONSTITUTION-CONFLICT: <条款号> <实测值> <建议值>` 并停机。

### 0.3 不变量（任一违反 = 该阶段直接判 FAIL，不进入视觉评审）

| 编号 | 不变量 | 检验方式 |
|---|---|---|
| INV-01 | 160 份受保护文件与 `v15-baseline`（`432aeebc`）逐字节一致：`site/src/content.json`、`site/src/content-pieces.json`、`site/src/public-content.json`、`site/src/scene/a31-public-ties.json`、`site/public/people/`（155 份 `人物NNN.json` + `index.json`）| `site/scripts/protected-guard.mjs`（新建，Node `crypto`）对工作区文件计算 git blob 哈希，比对 `tools/protected-160.blobs`（新建，由 `git ls-tree -r v15-baseline` 生成，一次生成后只读）；另存 `tools/protected-160.sha256` 供 Gate 简报引用；`tools/v18_protected_guard.py` 只作 Gate 复核（S-1.1）|
| INV-02 | 旧深链全部可达且语义不变（第 1.4 节表） | `tools/v18_route_audit.py`（新建，扩展现有 `tools/site_audit_routes.py`）|
| INV-03 | P110 阅读返回滚动 `126→126`（±0 px）、P105 返回焦点落回原入口 | 同上，沿用 V17 Gate E 断言 |
| INV-04 | 首访静音；任何音频仅在访客点击「开启声音」后播放（现有 `site/src/audio/SoundControl.jsx`、`site/src/audio/site-audio.js`） | 首访 10 s 内 `AudioContext.state !== 'running'` 且无 `<audio>` 播放事件 |
| INV-05 | 图谱保留文字列表；WebGL 不可用、媒体失败、`webglcontextlost` 时有完整 DOM 路径；`<noscript>` 指向 `./stories.html`（现有 `site/public/stories.html`） | 故障注入 5 类（第 2.7 节）|
| INV-06 | 额外费用 ¥0；不向第三方服务上传；不做公网发布，除非作者在会话中逐次明确授权。「外发」指网站运行时与访客数据流向第三方、以及把仓库内容发布到公网；作者指定的开发协作 AI（Codex、Claude、Antigravity 及其内置模型）读取仓库与验收素材不算外发，但不得上传 `site/public/people/` 原始 JSON（S-1.6） | 阶段回执「费用 / 外发」两栏必填 |
| INV-07 | 新增资源登记来源与许可（第 3.2 节 `license` 结构） | `pack:sync` 退出码 4；`site/public/third-party-notices.txt`（现有）同步追加 |
| INV-08 | `vite.config.js` 保持 `base: './'`；`npm run build` 0 错误、0 条 `>500 kB` chunk 告警 | 构建日志正则 |

### 0.4 `site/src/` 现有结构（V18 复用基准，`a11b026` 实测）

```text
site/src/
  App.jsx  main.jsx  Atlas.jsx  ContentLayer.jsx  FirstVisitCard.jsx  GlobalSearch.jsx
  SlotImage.jsx  SpacesLayer.jsx  route-transition.js  space-routes.js  scene-quality.js
  useLastVisit.js  first-visit.js
  *.css（atlas / content / design-tokens / first-visit / gallery-secondary / redesign-theme /
         scatter / search / slots / spaces / style）
  content.json  content-pieces.json  public-content.json        ← 受保护
  content-site.json  image-slots.json  relationship.json
  audio/      SoundControl.jsx  site-audio.js  sound-control.css  assets/（5 个 sfx wav + wood-desk-loop.mp3）
  desk/       DeskHome.jsx  GalleryPoster.jsx  home-scene.js  a22-poster.mjs  a23-intent.mjs
              a24-b2-quality.mjs  a24-hybrid-clock.mjs  a24-hybrid-renderer.mjs  a24-media-b1.mjs
              v17-ambient-life.mjs  v17-atmosphere.mjs  v17-clock.mjs  v17-desk-motion.mjs
              v17-page-turn.mjs  desk-home.css  gallery-home.css
  lighting/   LightingControl.jsx  desk-lamp.js  gallery-periods.js  light-at-time.js
              lighting-presets.js  lighting-store.js  scene-lighting.js  lighting-control.css
  reader/     ReaderDesk.jsx  reader-desk.css
  scene/      BookScenePreview.jsx  RelationshipMap.jsx  RoomStage.jsx  a31-map-from-ties.mjs
              a31-public-ties.json（受保护）  a32-tie-board.mjs  a32-tie-controls.jsx  a34-lookup.jsx
              a34-search.mjs  book-display.mjs  book-scene.js  demand-frames.js  dispose-model.js
              gallery-still-life.mjs  gallery-surfaces.mjs  map-craft.mjs  map-data.js  map-model.js
              map-scene.js  room-camera.js  room-cyclorama.js  room-hotspots.js  room-scene.js
              scene-model.js  useBookStory.js  kraft-fibres.png  assets/book-p110.glb  assets/room-c2.glb
```

依赖锁定（现有 `site/package.json`）：`three 0.187.0`、`react / react-dom 19.3.1`、`motion 14.9.1`、`vite 8.3.5`、`meshoptimizer 0.22.0`。V18 新增依赖仅允许：`ajv`（schema 校验）、`sharp`（`pack:sync` 图像管线）、`subset-font`（`pack:sync` 字体子集，§4.7），均为 devDependencies；其余新增须修宪。

七时段锚点（现有 `site/src/lighting/gallery-periods.js`，V18 三境共用，不得另起时钟）：

| 时段键 | 起始分钟 | 起始时刻 | 首帧底色 |
|---|---:|---|---|
| `late_night` | 90 | 01:30 | `#181313` |
| `predawn` | 315 | 05:15 | `#282f38` |
| `morning` | 450 | 07:30 | `#e8e2d7` |
| `noon` | 720 | 12:00 | `#e8e2d7` |
| `afternoon` | 930 | 15:30 | `#e4dacf` |
| `dusk` | 1095 | 18:15 | `#382b24` |
| `night` | 1290 | 21:30 | `#201711` |

时段交界 20 分钟 smoothstep 混合（现有 `galleryTime()`），三境的灯光预设、Poster 与烘焙底图均按此 7 键各出一份。

---

## 第 1 章 · 三境流转与 11 个界面

### 1.1 三境定义

| 境 | ID | 空间 | 入口方式 | 承载界面 | 参考卡 |
|---|---|---|---|---|---|
| 境一 | `study` | 采光书房（新首页主场景） | 首页默认；任意境点「回书房」 | I-01 I-02 I-03 | `交付/V18_前期调研/01_采光书房_七时段与构图.png` |
| 境二 | `conservatory` | 玻璃花房与廊庭 | 境一左窗推镜 | I-08 I-09a I-10 | `交付/V18_前期调研/02_玻璃花房_七时段与构图.png` |
| 境三 | `archive` | 暗木人际档案馆与器物长廊 | 境一侧门滑入 | I-04 I-05 I-06 I-07 I-09b | `交付/V18_前期调研/03_暗木人际档案馆_七时段与构图.png` |
| 全局层 | `global` | 无 3D 场景（DOM） | 任意境顶栏 / 快捷栏 | I-11 | — |

### 1.2 11 个界面总表（路由 · DOM 入口 · 3D 模块 · 回退）

| 界面 | 名称 | 境 | 规范路由（新） | 主 DOM 入口（`data-focus-key`） | 3D 模块 | 复用现有源码 | 2D 回退 |
|---|---|---|---|---|---|---|---|
| I-01 | 采光书房主舞台（含 `/now` 活字日历） | study | `#/study`、`#/study/now` | `study-objects`（物件按钮列表） | `site/src/realms/study/study-realm.mjs`（新建） | `desk/DeskHome.jsx`、`desk/home-scene.js`、`desk/GalleryPoster.jsx`、`desk/v17-*.mjs`、`lighting/*` | 时段 Poster + 物件按钮列表 |
| I-02 | 俯拍案台 3D 翻页阅读器 | study | `#story=<Pnnn>`（沿用） | `reader-article` | 现有 `desk/v17-page-turn.mjs` + `scene/book-scene.js` | `reader/ReaderDesk.jsx`、`scene/useBookStory.js`、`scene/assets/book-p110.glb` | 纯 DOM 正文（现有 ReaderDesk 文本层） |
| I-03 | 活态成长书架 & 卷册索引（含六空间书格） | study | `#/shelf`、`#/shelf/<vol-id>`、`#/shelf/bay/<space-id>` | `shelf-list` | `site/src/realms/study/shelf.mjs`（新建） | `SpacesLayer.jsx`、`space-routes.js`（六空间 DOM 内容） | 卷册 + 六空间文字目录 |
| I-04 | 宏观关系星群墙 | archive | `#/archive`、`#/archive/wall` | `wall-list`（155 条文字名单） | `site/src/realms/archive/star-wall.mjs`（新建） | `public/people/index.json`（只读） | 155 人文字名单（默认按分类名分组、组内按 FNV-1a 哈希序；不按别名数字排序，见 §4.1 编码禁令补充） |
| I-05 | 图书馆实木卡片目录柜 | archive | `#/archive/catalog/year/<yyyy>`、`#/archive/catalog/label/<label>` | `catalog-drawers` | `site/src/realms/archive/catalog.mjs`（新建） | 同上 | 抽屉 = `<details>` 分组列表 |
| I-06 | 单人亚麻悬链解剖台 & 档案夹 | archive | `#/people/<alias>`（沿用） | `dossier` | 现有 `scene/map-scene.js`、`scene/a32-tie-board.mjs` | `scene/RelationshipMap.jsx`、`scene/a31-map-from-ties.mjs`、`scene/a32-tie-controls.jsx` | 现有档案夹 DOM |
| I-07 | 胡桃木玻璃器物展柜 | archive | `#/vitrine`、`#/vitrine/<art-id>` | `vitrine-list` | `site/src/realms/archive/vitrine.mjs`（新建） | — | 作品目录双栏 |
| I-08 | 发光看片台图集 | conservatory | `#/lighttable`、`#/lighttable/<lt-id>` | `lighttable-program`（节目单） | `site/src/realms/conservatory/lighttable.mjs`（新建） | `SlotImage.jsx` | 节目单 + 原图 |
| I-09a | 灵感剪报票根墙 | conservatory | `#/ephemera` | `ephemera-list` | `site/src/realms/conservatory/ephemera-wall.mjs`（新建） | — | 按月分组列表 |
| I-09b | 横向建筑比例尺成长时间河 + 跨展区线索网 | archive | `#/timeline`、`#/timeline/<yyyy-mm>` | `timeline-months` | `site/src/realms/archive/timeline.mjs`（新建） | — | 按月折叠列表（跨年处以年份作分隔） |
| I-10 | 免登录明信片留笺箱 | conservatory | `#/postbox` | `postbox-form` | `site/src/realms/conservatory/postbox-object.mjs`（新建） | — | 纯表单 + 已审明信片列表 |
| I-11 | 瑞士平面杂志双视图 + 散页 / 星象盘 / 目录 / 搜索 + 打印 | global | `#fragments`（沿用）、`#/content`、`#/content/<id>`（沿用）、`#/magazine`（新） | `magazine-index` | 无（`Atlas.jsx` 为 2D/轻 3D 视差，沿用） | `Atlas.jsx`、`ContentLayer.jsx`、`GlobalSearch.jsx`、`scatter.css`、`atlas.css` | 本身即回退 |

> I-09 拆为 a/b 两段：剪报墙在境二，时间河与线索网在境三长廊；两段之间的跳转走正常切境流程（第 1.6 节）。

### 1.3 六空间在 V18 中的归属（锁定）

- 六空间（`now / interest / thought / make / together / unfinished`，定义见现有 `site/src/space-routes.js` `SPACES`）在 V18 改为**境一书架的 6 个书格（bay）**，每格摆放 `SPACES[i].stories` 对应故事的书脊与 `volumes/` 中 `shelf.bay` 相同的卷册。
- 现有 `scene/RoomStage.jsx` + `room-c2.glb` 微缩艺廊屋保留为回退模块，直至 Gate 21 通过；Gate 21 通过后由 I-03 书格取代，`RoomStage` 代码保留不删，仅不再作为默认入口。
- `SpacesLayer.jsx` 的六空间文字内容（`note`、`missing`、故事列表）作为 I-03 书格的 2D 读层原样复用。

### 1.4 路由总表与旧深链映射（INV-02 判定依据）

路由解析集中在 `site/src/routes/v18-routes.mjs`（新建），内部调用现有 `readSpaceHash()` / `spaceHash()`，不得复制其逻辑。

| 旧深链（永久保留） | V18 落点 | 行为 |
|---|---|---|
| 空 hash、`#cover` | I-01 `#/study` | 不改写地址栏（保留原 hash），境一 Poster |
| `#/?ask=1`、`?ask=1` | I-01 + 打开问路（现有 `site/src/scene/a34-lookup.jsx`）；V18 中由 AI 向导接管（第 4.3 节） | 向导面板获得焦点 |
| `#fragments` | I-11 散页视图（`mode='scattered'`） | 不进入任何 3D 境 |
| `#story=<Pnnn>` | I-02 | 当前境为 study 或无当前境：I-02 3D 案台（直开时以境一 Poster 为底）；当前境为 conservatory / archive：同境 `READ_2D` 纯 DOM 正文，不切境（§1.6 意图分派表） |
| `#spaces` | I-03 `#/shelf` | 书架总览 |
| `#space=<中文名或 id>` | I-03 `#/shelf/bay/<id>` | 对应书格抽出 |
| `#space=together`、`#space=一起走过` | I-03 书格 `together` | 书格内提供「去档案馆」按钮 → I-04 |
| `#people`（V18 新增别名，V17 无此路由） | I-04 `#/archive/wall` | 境三星群墙 + 文字名单 |
| `#/people/<alias>` | I-06 | 直开时先装境三，再开档案夹；返回落 I-04 并高亮该星 |
| `#/content`、`#/content/<id>`，以及 V17 同样接受的无斜杠写法 `#content`、`#content/<id>` | I-11 目录 / 单篇 | 沿用 `ContentLayer.jsx` |
| `#people/<alias>`（V17 同样接受的无斜杠写法） | I-06 | 同 `#/people/<alias>` |

`history.state` 现有键全部保留并继续写入：`v12DeskOrigin`、`v15DeskPanel`、`v12ReaderScroll`、`fragment`、`content`、`contentIndexDepth`、`people`、`spaces`、`cover`。V18 只新增一个键 `v18Origin`（结构见 1.7）。

### 1.5 三境与界面拓扑

```mermaid
flowchart LR
  subgraph G["全局层 global"]
    I11["I-11 杂志双视图 / 散页 / 星象盘 / 目录 / 搜索 / 打印"]
  end
  subgraph S["境一 study 采光书房"]
    I01["I-01 主舞台 + now 活字日历"]
    I02["I-02 案台 3D 翻页阅读器"]
    I03["I-03 成长书架 + 六空间书格"]
    BIRD["发条折纸小鸟 = AI 向导入口"]
  end
  subgraph C["境二 conservatory 玻璃花房与廊庭"]
    I08["I-08 发光看片台"]
    I09a["I-09a 剪报票根墙"]
    I10["I-10 明信片留笺箱"]
    CAT["工作室小猫 = AI 向导入口"]
  end
  subgraph A["境三 archive 暗木档案馆与器物长廊"]
    I04["I-04 155 人星群墙"]
    I05["I-05 实木卡片目录柜"]
    I06["I-06 亚麻悬链解剖台 + 档案夹"]
    I07["I-07 玻璃器物展柜"]
    I09b["I-09b 成长时间河 + 线索网"]
    ASK["问询卡 = AI 向导入口"]
  end
  I01 --> I02
  I01 --> I03
  I03 --> I02
  I01 -- "左窗推镜 切境" --> I08
  I01 -- "侧门滑入 切境" --> I04
  I08 --> I09a
  I09a --> I10
  I04 <--> I05
  I05 --> I06
  I04 --> I06
  I04 --> I07
  I07 --> I09b
  I09b -- "原故事" --> I02
  I06 -- "事件原文" --> I02
  I03 -- "together 书格" --> I04
  I09a -. "线索网 跨境" .-> I09b
  S -. "顶栏 / 快捷栏" .-> I11
  C -. "顶栏 / 快捷栏" .-> I11
  A -. "顶栏 / 快捷栏" .-> I11
  BIRD --> I01
  CAT --> I08
  ASK --> I05
```

### 1.6 渲染宿主状态机（RealmHost，全站唯一）

宿主位于 `site/src/realms/host/realm-host.mjs`（新建），持有唯一 `<canvas>`、唯一 `WebGLRenderer`、调度器、时段、当前配色（§4.8）与导航状态；React 层只通过 `host.request(intent)` 发意图。

```mermaid
stateDiagram-v2
  [*] --> BOOT
  BOOT --> POSTER: 内联时段底色 + 静态 DOM 入口
  POSTER --> SHELL: React 挂载 DOM 入口可操作
  SHELL --> PROBE: 200ms 硬件自检
  PROBE --> READ_ONLY: 判定纯读档
  PROBE --> LOADING: 判定电影档或轻盈档
  LOADING --> LIVE_IDLE: 首帧绘制完成 淡走 Poster
  LIVE_IDLE --> LIVE_ACTIVE: 输入 动画 镜头补间
  LIVE_ACTIVE --> LIVE_IDLE: 活动原因集合清空
  LIVE_IDLE --> HIDDEN: 切后台 离视口
  LIVE_ACTIVE --> HIDDEN: 切后台 离视口
  HIDDEN --> LIVE_IDLE: 恢复可见
  LIVE_IDLE --> APPROACH: 切境意图
  LIVE_ACTIVE --> APPROACH: 切境意图
  APPROACH --> FREEZE: 旧境推镜结束
  FREEZE --> RELEASE: 定格覆盖层已解码可见
  RELEASE --> FETCH: 旧境账本归零
  FETCH --> MOUNT: 新境字节就绪
  MOUNT --> REVEAL: 新境首帧绘制
  REVEAL --> LIVE_IDLE: 覆盖层淡出完成
  FETCH --> FAILED: 超时或错误
  MOUNT --> FAILED: 超时或错误
  LOADING --> FAILED: 超时或错误
  FAILED --> READ_ONLY: 清理已分配资源 打开 DOM 路径
  LIVE_IDLE --> CONTEXT_LOST: webglcontextlost
  LIVE_ACTIVE --> CONTEXT_LOST: webglcontextlost
  CONTEXT_LOST --> READ_ONLY: 停渲染 切静帧
  READ_ONLY --> LOADING: 访客点击 重试 3D
```

切境时序硬参数：

| 段 | 桌面 | 移动 | `prefers-reduced-motion` |
|---|---|---|---|
| APPROACH（旧境推镜：左窗推入 / 侧门滑入） | 600–700 ms，ease `cubic-bezier(0.32,0,0.18,1)` | 500–600 ms | 0 ms（跳过） |
| FREEZE（捕获定格：同一任务内重绘 1 帧并 `drawImage` 拷贝到 2D canvas，长边 ≤ 1024 px，无编解码） | ≤ 16 ms | ≤ 32 ms | 同左 |
| RELEASE + FETCH + MOUNT 总耗时（参考机，缓存未命中） | ≤ 1800 ms | ≤ 2500 ms | 同左 |
| 等待指示（>400 ms 才显示：覆盖层底边 1 px 亚麻线从左至右生长，无百分比数字） | 400 ms 后出现 | 同左 | 静态文字「正在走过去…」 |
| REVEAL（覆盖层淡出） | 160 ms（允许 120–200） | 160 ms | 0 ms |
| 超时判 FAILED | 8000 ms | 10000 ms | 同左 |

串行化：同一时刻只允许 1 个 GPU 交接；新意图到达时以 `generation` 计数作废旧意图的下载与挂载，只交付最后一次意图；覆盖层保持到接替画面就绪。

意图分派表（A1 新增；`request()` 先经 `dispatch()` 分派，只有最后一行才走切境全流程）：

| 宿主状态 | 意图目标 | 处理 |
|---|---|---|
| `READ_ONLY` 或档位 `read` | 任意 | 不碰 GPU；`openDomRoute(intent)` 打开该界面的 2D 回退 |
| `LIVE_*` | `realm === active.id` | 境内：`active.goto(pose, signal)` 镜头补间 + 界面 `open()`；不走 FREEZE / RELEASE |
| `LIVE_*` | `realm === 'global'`（I-11） | 当前境保持常驻，宿主进入 `HIDDEN`（0 fps）；I-11 DOM 全屏层打开；关闭后回到 `LIVE_IDLE` |
| `LIVE_*` | I-02 且当前境 ≠ `study` | 不切境；以 `READ_2D` 打开 ReaderDesk 纯 DOM 正文；3D 翻页只在 study 内提供 |
| `LIVE_*` | 其他境 | `handoff()` 全流程 |
| `APPROACH` … `REVEAL` | 任意 | 进入 `request()` 的 generation 作废流程 |

### 1.7 3D ↔ 2D 交接契约

每个界面导出以下对象（TypeScript 记法，实现为 `.mjs` + JSDoc）：

```ts
type RealmId = 'study' | 'conservatory' | 'archive';
type IfaceId = 'I-01'|'I-02'|'I-03'|'I-04'|'I-05'|'I-06'|'I-07'|'I-08'|'I-09a'|'I-09b'|'I-10'|'I-11';
type PoseKey = string;            // 例 'study.overview' 'archive.wall.focus:人物052'，坐标表在各卷正文

interface InterfaceContract {
  id: IfaceId;
  realm: RealmId | 'global';
  routes: RegExp[];               // 规范路由 + 旧深链
  domEntry: string;               // data-focus-key，0–300 ms 内存在于静态 HTML 或 SSR 片段中
  poses: { desktop: PoseKey; portrait: PoseKey };   // 双机位，第 4.6 节
  open(intent: Intent): Promise<void>;              // 幂等
  close(reason: 'back'|'esc'|'route'|'realm-switch'): Promise<void>;  // 幂等
  readLayer?: { selector: string; takesFocus: true };                 // 明确打开的读层才夺焦
}

interface V18Origin {             // 写入 history.state.v18Origin
  v: 18;
  from: { route: string; realm: RealmId | 'global'; iface: IfaceId; focusKey: string;
          scrollY: number; pose: PoseKey; window?: { first: number; size: 8 | 12 } };
  to:   { route: string; iface: IfaceId; focusKey: string };
  at: number;                     // performance.now()
}
```

界面级状态机（11 个界面统一）：

| 状态 | 进入条件 | 退出 | 焦点 |
|---|---|---|---|
| `CLOSED` | 初始 / 关闭完成 | `open()` → `OPENING` | 原入口 |
| `OPENING` | `open()` | 镜头到位且读层就绪 → `OPEN_3D`；新意图 → 作废并 `CLOSED` | 不移动 |
| `OPEN_3D` | 镜头停在 inspect 位 | 访客点「细看 / 读」→ `READ_2D`；Esc / 返回 → `CLOSING` | 3D 对象对应的 DOM 按钮 |
| `READ_2D` | DOM 读层打开 | Esc / 返回 → `OPEN_3D`（第一次）；路由离开 → `CLOSING` | 读层标题（`tabindex=-1`） |
| `CLOSING` | Esc / 返回 / 切境 | 完成 → `CLOSED` | 回到 `V18Origin.from.focusKey` |

回焦与回滚动硬规则：

1. `history.scrollRestoration = 'manual'`（`main.jsx` 最早执行）。浏览器后退恢复 `hash`、`scrollY`（±0 px）、`focusKey`：REVEAL 结束后的下一帧（`requestAnimationFrame` 1 次）先 `window.scrollTo(0, from.scrollY)`，再 `el.focus({ preventScroll: true })`，然后断言 `scrollY` 与目标差值为 0，否则再 `scrollTo` 1 次（S-1.5）。
2. 镜头回到 `from.pose`；`reduced-motion` 下直接置位，不补间。
3. 抽屉窗口（I-05）恢复 `window.first` 与 `size`。
4. P110：从 I-02 返回，`scrollY` 126→126；P105：返回后 `document.activeElement` 为 P105 原入口。

### 1.8 界面内容下限与空态（A1 新增）

内容不足时不展示空荡荡的 3D 场景：低于下限的界面在 3D 中只保留「待续」的实体暗示（如空书格、合上的展柜门、未点亮的看片台），入口直接打开 2D 列表；达到下限后自动恢复完整 3D 交互，无需改代码（下限由 `pack:sync` 写入 manifest 的 `floors` 段，前端只读判断）。

| 界面 | 下限 | 低于下限时 |
|---|---|---|
| I-03 书架 | 每个书格 ≥ 1 卷或 ≥ 2 篇故事；全架 ≥ 4 卷 | 空格显示一张手写卡「这一格还在慢慢长」，不摆假书脊 |
| I-07 展柜 | ≥ 4 件 `artifact` | 展柜门合上，展签写「整理中」，入口打开作品目录列表 |
| I-08 看片台 | 每组 ≥ 6 件；≥ 2 组 | 不足的组不进节目单 |
| I-09a 剪报墙 | ≥ 8 条 `ephemera` | 墙面只钉已有条目，留白处不补假剪报 |
| I-09b 时间河 | ≥ 6 个有日期的节点、跨 ≥ 3 个月 | 退为按月列表 |
| I-10 留笺箱 | 已审明信片 ≥ 3 张才显示「已收到的明信片」区 | 显示「第一张明信片，等你来写」 |
| I-01 `/now` | `now.json` 未过期 | 按 §3.3 显示「上次更新」 |

空态文案统一由内容包 `site/content-packs/empty-states.json`（作者可改）提供，不得写成「暂无数据」之类的系统用语。

---

## 第 2 章 · 防卡死 5 道性能硬闸门（否决线）

### 2.1 闸门 G1 · 首屏 0.5 s 秒显

测量环境（`tools/v18_perf_gate.py`，新建，Playwright Chromium + CDP 节流）：

| 档案 | 网络 | CPU | 视口 |
|---|---|---|---|
| `NET-A` | 20 Mbps 下行 / 20 ms RTT | 1× | 1440×900 DPR 1 |
| `NET-M` | 10 Mbps / 40 ms | 4× 降速 | 390×844 DPR 3 |
| `NET-S` | 1.6 Mbps / 150 ms（Slow 4G） | 4× | 390×844 DPR 3 |

| 指标 | NET-A | NET-M | NET-S |
|---|---|---|---|
| 时段底色首绘（FCP） | ≤ 200 ms | ≤ 400 ms | ≤ 900 ms |
| Poster 可见（`img.decode()` 完成并绘制） | **≤ 500 ms** | ≤ 900 ms | ≤ 1500 ms |
| DOM 入口可点击（`data-focus-key="study-objects"` 内按钮可聚焦） | ≤ 600 ms | ≤ 1100 ms | ≤ 2000 ms |
| 3D 首帧替换 Poster | ≤ 1200 ms | ≤ 2500 ms | 不要求（可停留 Poster） |
| CLS | ≤ 0.02 | ≤ 0.02 | ≤ 0.02 |
| 首屏长任务（>50 ms）数量 | ≤ 2 | ≤ 4 | ≤ 4 |

首屏传输预算（压缩后线上字节，境一入口）：

| 资源 | 上限 |
|---|---|
| `index.html`（含内联时段脚本、关键 CSS、静态 DOM 入口） | 30 kB |
| 应用外壳 JS（React + 路由 + DOM 入口，**不含 three、不含 motion**；V17 实测入口 163 kB，其中 `vendor-motion` 53 kB 须改为按需加载） | 120 kB |
| 关键 CSS 外链（V17 实测 42.6 kB） | 45 kB |
| Poster WebP（当前时段 × 当前视口档：`1440w` / `780w`） | **140 kB** |
| `vendor-three-core` + `vendor-three-webgl` + meshopt 解码器 | 200 kB |
| 境一**首屏子包**：GLB + 当前时段与混合目标时段 2 张 lightmap + 首屏可见色图 | 桌面 1.15 MB / 移动 0.85 MB |
| 境一**补充包**：其余 5 时段 lightmap、可把玩静物、高清色图；`LIVE_IDLE` 后按需加载 | 不计首屏，计入 §2.5「境全量包」 |
| 字体（§4.7 首屏标题子集） | ≤ 60 kB，从境一首屏子包中扣减（即 GLB + 贴图：桌面 ≤ 1.09 MB / 移动 ≤ 0.79 MB） |
| **合计** | **桌面 1,685 kB / 移动 1,385 kB（≤ 1.8 MB）** |

规则：

- 0–300 ms：`index.html` 内联 `gallery-clock` 脚本（现有 Vite 插件 `gallery-first-paint`）写入时段底色；静态 `<nav data-focus-key="study-objects">` 写在 `index.html` 里，React 挂载后接管同一节点（不重建、不闪烁）。
- 300–1200 ms：`import()` vendor 与境一首屏子包（补充包在 `LIVE_IDLE` 后加载）；境二、境三、看片台、天气 Shader、后处理、音频、AI 向导检索索引全部独立 chunk，按意图加载。
- 预取：仅在 `LIVE_IDLE` 持续 ≥ 3 s、`navigator.connection.saveData !== true`、`effectiveType` 为 `4g` 时，`<link rel="prefetch">` 预取访客当前视线方向的相邻一境的**压缩字节**（不解码、不上传 GPU）。
- 构建检查：入口 chunk 的静态 import 图中不得出现 `vendor-three-*`（读 Vite manifest 判定）。

### 2.2 闸门 G2 · 单 `WebGLRenderer` + 切境定格 + 旧境 100% 释放

所有权：

- 宿主持有唯一 canvas、Renderer、调度器；切境复用 Renderer；只有整站卸载（不会发生于正常浏览）才 `renderer.dispose()`。
- 每个境实现 `RealmModule { mount(bytes, pose, signal) → Realm }`，`Realm { root, draw(dt), stop(), dispose(), focusKey }`。
- 每个境独占一个 `ResourceLedger`；共享资源（三境共用的纸纹 / 布纹法线、噪声贴图）由宿主的 `SharedLedger` 引用计数，最后一个使用者离开时释放。
- `preserveDrawingBuffer` 保持 `false`；定格由 `captureStill()` 在同一任务内重绘 1 帧后 `drawImage` 拷贝到 2D canvas（2D 上下文不属于第二个 WebGL 上下文），不调用 `toBlob`（Safari 不支持 WebP 编码）。
- `Realm.dispose()` 必须幂等，且自行完成 `root.removeFromParent()`。
- 禁止：双场景同时驻留 GPU；`RenderTransitionPass` 双场景实时混合（移动档）；切境调用 `forceContextLoss()`；第二个 `WebGLRenderer` 或第二个 canvas（含离屏 canvas 的 WebGL 上下文）。

资源账本与切境伪代码（`site/src/realms/host/resource-ledger.mjs`、`realm-host.mjs`，新建）：

```js
// resource-ledger.mjs —— 所有 dispose 幂等；工厂半途失败时先 drain 自身账本再抛出
export class ResourceLedger {
  #items = new Set();          // { kind, ref }
  track(kind, ref) { this.#items.add({ kind, ref }); return ref; }
  counts() {                   // 供压测读取；kind 计数在 drain 后必须全部为 0
    const c = {}; for (const { kind } of this.#items) c[kind] = (c[kind] ?? 0) + 1; return c;
  }
  drain() {
    for (const { kind, ref } of [...this.#items].reverse()) {
      switch (kind) {
        case 'listener':      ref.target.removeEventListener(ref.type, ref.fn, ref.opts); break;
        case 'raf-reason':    ref.scheduler.release(ref.reason); break;
        case 'abort':         ref.abort(); break;
        case 'mixer':         ref.stopAllAction(); ref.uncacheRoot(ref.getRoot()); break;
        case 'geometry':      ref.dispose(); break;
        case 'material':      ref.dispose(); break;
        case 'texture':       ref.dispose(); if (typeof ref.image?.close === 'function') ref.image.close(); break;
        case 'render-target': ref.dispose(); break;
        case 'instanced':     ref.dispose(); break;            // InstancedMesh.dispose()
        case 'pass':          ref.dispose?.(); break;          // 后处理 pass
        case 'bitmap':        ref.close(); break;              // ImageBitmap
        case 'object-url':    URL.revokeObjectURL(ref); break;
        case 'audio-node':    ref.disconnect(); break;
        case 'dom':           ref.remove(); break;             // HTML 浮层 / 纸签
        case 'shared':        ref.ledger.release(ref.key); break;  // SharedLedger 引用计数 -1
      }
    }
    this.#items.clear();
  }
}

// realm-host.mjs —— 串行切境（A1 重写：P0-07 / P0-08 / P0-09）
let active = null;             // 当前 Realm
let generation = 0;
const queue = createSerialQueue();   // 同一时刻 1 个 GPU 交接；run() 在 finally 中释放锁
const HANDOFF_TIMEOUT = matchMedia('(pointer: coarse)').matches ? 10000 : 8000;

export function request(intent) {
  const job = { gen: ++generation, signal: abortPrevious() };
  job.stale = () => job.gen !== generation;
  job.check = () => { if (job.stale()) throw new Superseded(); };
  // withTimeout：超时先 abort(job.signal) 再抛 TimeoutError；document.hidden 期间计时暂停
  return queue.run(() => withTimeout(dispatch(intent, job), HANDOFF_TIMEOUT, job.signal, { pauseWhileHidden: true }));
}

async function dispatch(intent, job) {           // §1.6 意图分派表
  if (hostState === 'READ_ONLY' || tier === 'read') return openDomRoute(intent);
  if (intent.realm === 'global') return openGlobalLayer(intent);          // 宿主 → HIDDEN，境保持常驻
  if (intent.iface === 'I-02' && active && active.id !== 'study') return openRead2D(intent);
  if (active && intent.realm === active.id) return active.goto(intent, job.signal);
  return handoff(intent, job);
}

async function handoff(intent, job) {
  let candidate = null;
  try {
    if (active) await active.approach?.(intent.via, job.signal);          // 左窗推镜 / 侧门滑入
    const still = captureStill(active, { maxEdge: 1024 });               // 同一任务内重绘 + 2D 拷贝
    await cover.show(still, job.signal);                                // 可见后才继续
    job.check();
    releaseActive();                                                    // stop → removeFromParent → ledger.drain → active = null
    renderer.renderLists.dispose();
    const bytes = await assetBytes.read(intent.realm, job.signal);      // 只读字节，可并行有上限
    job.check();
    candidate = await realmModules[intent.realm].mount(bytes, intent.pose, job.signal);
    job.check();
    await host.compileAndDrawFirstFrame(candidate, job.signal);         // renderer.compileAsync + 1 帧
    active = candidate; candidate = null;
    await cover.fadeOut(prefersReducedMotion() ? 0 : 160, job.signal);
    sharedLedger.flushDeferred();                                       // 共享资源延迟释放点
    job.check();
    restoreFocus(intent.focusKey);                                      // §1.7 回焦规则
  } catch (err) {
    if (candidate) { candidate.root.removeFromParent(); candidate.dispose(); candidate = null; }
    if (err instanceof Superseded || err?.name === 'AbortError' || job.stale()) return; // 交给最新意图，覆盖层保持
    releaseActive(); cover.clear(); openDomRoute(intent); setHostState('READ_ONLY');  // TimeoutError 及其他错误
  }
}

function captureStill(active, { maxEdge }) {
  if (!active) return posterNode(currentPeriod(), viewportClass());     // 无旧境：用 Poster
  renderer.render(scene, camera);                                       // 同一任务内重绘 1 帧，保证缓冲有效
  const s = Math.min(1, maxEdge / Math.max(canvas.width, canvas.height));
  const still = document.createElement('canvas');                       // 2D，不算第二个 WebGL 上下文
  still.width = Math.round(canvas.width * s); still.height = Math.round(canvas.height * s);
  still.getContext('2d', { alpha: false }).drawImage(canvas, 0, 0, still.width, still.height);
  return still;                                                          // REVEAL 后 width = height = 0 并移除
}

function releaseActive() {
  if (!active) return;
  active.stop();
  active.dispose();            // 幂等；内部 root.removeFromParent() + ledger.drain()
  active = null;
}
```

释放验收（每次切境后 2 帧内读取，`?debug=1` 时通过 `window.__v18Debug` 暴露）：

| 计数 | 要求 |
|---|---|
| 旧境 `ledger.counts()` 所有 kind | = 0 |
| `renderer.info.memory.geometries` / `.textures` | 回到「同境同档首次进入后」基线，差值 = 0 |
| `renderer.info.programs.length` | ≤ 基线 + 该境着色器变体数（缓存允许，不得逐轮增长） |
| 存活 `ImageBitmap` / ObjectURL / 定格 canvas（宿主计数器） | 仅当前境 + 1 张定格 canvas；定格在 REVEAL 后置 `width = height = 0` 并移除，归 0 |
| 文档级监听器（宿主包装 `addEventListener` 计数） | 回到基线 |

### 2.3 闸门 G3 · 静止 0 fps

调度器 `site/src/realms/host/scheduler.mjs`（新建）包装现有 `site/src/scene/demand-frames.js` 的 `createDemandFrames`，以「活动原因集合」驱动：

| 原因 | 来源 | 结束条件 |
|---|---|---|
| `input` | pointer / wheel / key / touch | 最后一次输入后 300 ms |
| `tween` | 镜头补间、抽屉、翻页 | 补间完成 |
| `ambient` | 植物、浮尘、小鸟、小猫、天气粒子 | 无输入 20 s 后冻结在当前姿态；`reduced-motion` / 轻盈档保守子档不启动 |
| `clock` | 挂钟秒针 | 1 fps 心跳（`setInterval` 1000 ms 触发单帧 `invalidate`）；纯读档不启动 |
| `media` | 看片台视频纹理 | 暂停即结束 |

判定：

- 集合为空 → 0 个 `requestAnimationFrame` 回调。
- 无输入 20 s 后：10 s 窗口内 rAF 回调数 ≤ 10（仅 `clock`）。
- `document.hidden`、canvas 离开视口（`IntersectionObserver`，阈值 0）、读层全屏覆盖 canvas：0 回调；时钟重置（现有 `resetClock` 语义）。
- `ambient` 运行帧率上限 30 fps（帧间隔 < 33 ms 的回调直接跳过绘制）。
- 测量：Playwright 注入包装 `window.requestAnimationFrame` 计数。

### 2.4 闸门 G4 · 200 ms 硬件自检 + 三档画质

自检 `site/src/realms/host/tier-probe.mjs`（新建），在 `PROBE` 状态执行，总耗时上限 200 ms（超时按已得数据判定）：

```js
export async function probeTier() {
  const q = new URLSearchParams(location.search).get('grade');        // 调试强制：cinema | light | lite | read
  if (['cinema','light','lite','read'].includes(q)) return q;
  if (sessionStorage.getItem('v18:gpu-init-pending') === '1') return 'lite'; // 上次 GPU 初始化未完成 → 保守子档
  const stored = localStorage.getItem('v18:tier:1');                  // 访客手动选择优先
  if (stored) return stored;
  const gl = tryCreateWebGL2();                                       // 宿主唯一 canvas 上创建，非临时 canvas
  if (!gl) return 'read';
  if (navigator.connection?.saveData) return 'lite';
  if (localStorage.getItem('v12:desk-quality:1') === 'low') return 'light';   // 兼容现有 scene-quality.js 键
  const coarse = matchMedia('(pointer: coarse)').matches;
  const mem = navigator.deviceMemory ?? (coarse ? 4 : 8);
  const maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE);
  const p50 = await warmup(gl, { frames: 12, instances: 256, fullscreenPass: true, budgetMs: 160 });
  if (!coarse && mem >= 8 && maxTex >= 8192 && p50 <= 6) return 'cinema';
  if (p50 <= 14 && maxTex >= 4096) return (coarse && (mem <= 4 || isIOS())) ? 'lite' : 'light';
  if (p50 <= 22) return 'lite';
  return 'read';                                                       // 纯读档页内提供「仍要看 3D」→ lite
}
```

运行时降档：「帧时间」指**单帧工作时间**——`performance.now()` 包住 `draw(dt) + renderer.render()` 的 CPU 耗时，有 `EXT_disjoint_timer_query_webgl2` 时取 GPU 耗时，两者取大；rAF 间隔不参与判定。滚动窗口 120 个**实际绘制帧**，P95 > 22 ms 连续 2 个窗口 → 降一级（`cinema → light → lite → read`），`document.hidden` 前后 1 s 内的帧丢弃；同一会话不自动升档；访客可在现有 `site/src/lighting/LightingControl.jsx` 内新增的「画质」三选一中手动设定，写入 `v18:tier:1`。

三档定义（`lite` 为轻盈档的移动保守子档，不算第四档）：

| 项 | 电影档 `cinema` | 轻盈档 `light` | 轻盈保守子档 `lite` | 瑞士杂志纯读档 `read` |
|---|---|---|---|---|
| WebGL | 是 | 是 | 是 | **否（0 上下文）** |
| DPR 上限 | 2.0 | 1.5 | 1.0 | — |
| 绘制缓冲上限 | 3.7 MP | 2.9 MP | 0.5 MP | — |
| 实时阴影 | 2048² PCFSoft，1 盏 | 1024² PCF，1 盏 | 无（烘焙阴影） | — |
| 雨滴折射 / 水波焦散 | GLSL 实时 | 2D 遮罩序列 | 静态雨痕贴图 | 静态图 |
| Selective Bloom / 胶片颗粒 | 是 / Shader | 否 / CSS 叠层 | 否 / 否 | 否 |
| 植物风场 | 全叶丛 | 叶丛分组低频 | 静态叶影 | 静态图 |
| 小鸟 / 小猫动作 | 全部 | 全部 | 只保留点按触发动作 | DOM 插图 |
| 后处理抗锯齿 | SMAA 1 pass（不用 MSAA 渲染目标） | FXAA 1 pass | 关 | — |
| 画面 | 实时三境 | 实时三境 | 实时三境 | 烘焙高清静图 + 瑞士网格排版（I-11 `#/magazine`） |

### 2.5 单境显存 / 几何 / 提交预算表（硬上限）

纹理显存估算公式：RGBA8 `w × h × 4 × 1.333`（含 mip 链）；压缩格式按设备实际 GPU 格式字节计，回退 RGBA8 时按 RGBA8 重算。例：2048² ≈ 21.3 MiB；1024² ≈ 5.33 MiB；512² ≈ 1.33 MiB；1024×576 定格 2D canvas ≈ 2.25 MiB。

GPU 常驻估算公式（A1 新增）：`纹理 + 顶点/索引 + 默认帧缓冲(像素 × 8 B) + 后处理链(像素 × 每像素字节 × 目标数) + 阴影深度(边长² × 4 B)`。

| 项（单境，峰值） | 桌面 `cinema` | 桌面 `light` | 移动 `light` | 移动 `lite` |
|---|---:|---:|---:|---:|
| 三角面 | **≤ 80k** | ≤ 60k | **≤ 35k** | ≤ 25k |
| Draw Call（主色彩 pass + 阴影 pass 合计） | **≤ 45** | ≤ 35 | **≤ 25** | ≤ 20 |
| 纹理显存（含共享贴图） | **≤ 64 MiB** | ≤ 48 MiB | **≤ 24 MiB** | ≤ 16 MiB |
| 贴图配额（按 RGBA8 含 mip 计） | 2048² ≤ 2 张；lightmap 1024² × 2；其余 1024² ≤ 2 张 | 2048² ≤ 1 张；lightmap 1024² × 2；其余 1024² ≤ 3 张 | lightmap 1024² × 2；其余 1024² ≤ 2 张；512² ≤ 2 张 | lightmap 512² × 2；其余 1024² ≤ 2 张；512² ≤ 2 张 |
| GPU 常驻估算 | ≤ 224 MiB | ≤ 96 MiB | ≤ 48 MiB | ≤ 24 MiB |
| 切境交接峰值（旧境释放后新境 + 1 张定格 + 共享资源） | ≤ 240 MiB | ≤ 112 MiB | ≤ 56 MiB | ≤ 36 MiB |
| 着色器程序数 | ≤ 24 | ≤ 18 | ≤ 14 | ≤ 12 |
| 境全量包线上字节（不含共享 vendor；首屏子包 + 补充包） | ≤ 2.4 MB | 同左 | ≤ 1.4 MB（移动专用贴图集） | 同左 |
| 境首屏子包（仅境一计入 G1） | ≤ 1.15 MB | 同左 | ≤ 0.85 MB | 同左 |

说明：共享贴图（纸纹 / 布纹法线、噪声）计入每一个引用它的境的纹理显存；同时驻留的 2 张 lightmap 为「当前时段 + 混合目标时段」，其余时段 lightmap 不得驻留 GPU。SharedLedger 引用计数归零后延迟到下一次 REVEAL 完成才真正释放（期间被新境重新引用则不释放）。

卷八预留（A1 新增，每境）：各境 Gate 按「上限 − 预留」验收；卷八（Phase 25）的天气、季节、Bloom、胶片颗粒只能使用预留额度。

| 预留 | 桌面 `cinema` | 桌面 `light` | 移动 `light` | 移动 `lite` |
|---|---:|---:|---:|---:|
| Draw Call | 6 | 4 | 3 | 2 |
| 三角面 | 6k | 4k | 2k | 1k |
| 纹理显存 | 8 MiB | 6 MiB | 3 MiB | 2 MiB |
| 着色器程序 | 4 | 3 | 2 | 1 |

155 人与卡片专门约束（境三）：星点 1 个 `InstancedMesh`（capacity 155）= 主色彩 pass 1 次提交；卡片池 1 个 `InstancedMesh`（capacity 12，移动 `count ≤ 8`）= 1 次提交；抽屉面板与拉手各 1 个 `InstancedMesh`。

贴图格式决策：默认 WebP + 运行时 mipmap；KTX2（Basis）仅作为 19.2 阶段评估项——须证明「transcoder wasm 字节 + 转码耗时」小于其节省的显存与传输，且 transcoder 不进入首屏包，否则不采用。

### 2.6 闸门 G5 · 离线 Cycles AO 烘焙，实时只驱动动态件

- 静态件（墙、地、柜体、书架框、窗框、固定静物）的 AO、间接光、接触阴影全部在 Blender Cycles 离线烘焙到 lightmap（第二 UV），七时段各一套 `lightmap_<period>.webp`；运行时按时段 20 分钟混合两套（单 uniform）。
- 实时灯仅：1 盏主方向光（窗光，投影）+ 1 盏台灯聚光（夜间，`penumbra ≥ 0.6`）+ 环境 hemisphere；其余灯光不得实时。
- 实时投影的对象仅限动态件：翻开的书页、抽出的抽屉、拾起的胶片、小鸟、小猫、明信片。
- 烘焙脚本放 `tools/blender/v18_*.py`（新建），沿用现有 `tools/blender/v17_pbr_materials.py` 的材质库，输出 `site/public/v18/<realm>/`（新建目录）。
- 烘焙按「境 × 时段」分片，每片独立输出并可断点续跑（目标文件已存在且 SHA-256 匹配则跳过）；单片 Cycles 采样 ≤ 20 分钟；`.blend` 源文件存 `D:/CodexSiteHandoff/v18-sources/<realm>/`，不入 git，每 Gate 记录 SHA-256 清单；中间 EXR 放 `website-cache/tmp/`（S-1.7）。

### 2.7 iOS Safari 30 轮压测红线与故障注入

| 项 | 要求 |
|---|---|
| 设备 | ① Windows 上 Playwright WebKit（Codex 自动，只算回归信号，不作 iOS 通过证据）；② 作者实机 iPhone（至少一部最旧受支持机型）由作者按清单手动执行，开 `?debug=hud` 屏显计数。实机时间表（A1）：Gate 19 冒烟测试（两个临时境 10 轮 + 5 分钟停留，≤ 30 分钟）；Gate 23 三境 10 轮；Gate 27 完整 30 轮 + 15 分钟停留。手机经 `npm run preview -- --host` 在局域网访问 |
| 路线 | 书房 → 花房 → 档案馆 → 书房 = 1 轮，共 30 轮；交替 15:30 / 21:30、横竖屏、前后台各 5 次、快速连点打断 10 次；之后 15 分钟停留 |
| 上下文 | 1 个 WebGL 上下文、1 个活跃场景、1 张定格；`lite` DPR 1.0、绘制缓冲 ≤ 0.5 MP；首版禁用双场景 FBO、全屏景深、MSAA 后处理 |
| 尺寸变化 | `resize` 等待布局稳定 150 ms 后才重分配缓冲；地址栏收放期间不逐帧重分配 |
| 结果 | 0 次 `webglcontextlost`、0 次页面重载；每轮结束旧境账本 0、位图 0、定格 canvas 0；同境同档回到首次进入基线；移动单帧工作时间 P95 ≤ 22 ms（rAF 间隔只记录，不判定） |
| 失败保护 | `webglcontextlost` → 停渲染、切当前时段静帧 + DOM（`CONTEXT_LOST → READ_ONLY`）；系统恢复后只在访客点「重试 3D」时重建；GPU 初始化开始写 `sessionStorage['v18:gpu-init-pending']='1'`，首帧成功后删除 |
| 证据边界 | 浏览器不暴露驱动显存字节；报告只声明「应用侧零遗留 + 观测趋势」，不得写「显存已测」 |

故障注入 5 类（每 Gate 必跑）：WebGL 不可用（`?nowebgl=1` 拦截 `getContext`）；`WEBGL_lose_context.loseContext()`；GLB / 贴图 404；音频 404；`pack:sync` 产物缺失（`manifest.v1.json` 404）。每类都必须落到可读、可操作、可返回的 DOM 路径。

### 2.8 真实网络与分享（A1 新增）

- **国内真实网络实测**：Gate 19 起每个 Gate，作者用国内手机 4G / 5G 与家庭宽带各打开一次线上候选地址（`?debug=hud` 记录首字节时间、Poster 可见时间、DOM 入口可点击时间），Codex 汇总进 Gate 简报。G1 的 NET-A / NET-M / NET-S 是实验室条件，真实网络结果单列为「实网」栏，不替代 G1。
- **镜像评估**：若 Gate 19 实网 Poster 可见时间 > 3 s 或打开失败率 > 10%，由 Claude 出《¥0 访问镜像评估》（候选、实测、限制与风险）交作者决定；任何新托管属于公网发布，须作者逐次授权（INV-06）。不得为提速引入需要付费或实名备案的服务，除非作者另行同意。
- **分享预览**：`index.html` 写入 `<title>`、`<meta name="description">`（≤ 70 字）与 Open Graph（`og:title`、`og:description`、`og:image`、`og:type`），分享图为 `site/public/share/og-1200x630.webp`（≤ 150 kB，七时段中取 `afternoon` 书房 Poster 裁切，不含人名）；计入 `index.html` 30 kB 预算之外的静态资源，不计首屏。

### 2.9 支持的设备与浏览器（A1 新增）

| 环境 | 最低版本 | 档位上限 | 测试方式 |
|---|---|---|---|
| iOS / iPadOS Safari | 16.4 | `light`（iPhone）/ `light`（iPad） | Gate 19 / 23 / 27 作者实机 |
| 微信内置浏览器（iOS，WKWebView） | 微信 8.0 + iOS 16.4 | `lite` | 同上，作者用微信打开局域网地址 |
| 微信内置浏览器（Android，XWeb） | 微信 8.0 | `lite` | Gate 23 / 27 作者实机（如有安卓设备）；无设备时在简报中注明「未测」 |
| Android Chrome / Edge | 110 | `light` | Playwright 模拟 + 有条件时实机 |
| 桌面 Chrome / Edge | 110 | `cinema` | Playwright（Codex 自动） |
| 桌面 Safari | 16.4 | `light` | 作者如有 Mac 则抽测，否则注明「未测」 |
| 桌面 Firefox | 115 ESR | `light` | Playwright（Codex 自动） |

低于最低版本、无 WebGL2、或处于微信等内置浏览器且自检不过 `lite` 门槛时，直接进入纯读档 `read`；页面顶部给一行轻提示「在浏览器中打开可看到完整的立体空间」，不弹窗、不阻挡阅读。内置浏览器识别只用于调整档位上限，不得据此屏蔽内容。

---

## 第 3 章 · 零代码内容包 `site/content-packs/` 与 `pack:sync`

### 3.1 目录与职责

```text
site/content-packs/                 ← 作者唯一需要编辑的位置（零代码）
  volumes/<vol-id>/volume.json      + 图片（同目录）
  artifacts/<art-id>/artifact.json  + 图片 / 视频
  lighttable/<lt-id>/set.json       + 图片 / 视频 / 字幕 .vtt
  ephemera/<eph-id>.json            + 同名图片（可选）
  postcards/approved.json           ← 已审明信片（静态模式数据源）
  now.json
  captions.en.json                  ← 英文题注（§4.6；键 → 英文，pack:sync 校验为「字符串 → 字符串」且每条 ≤ 6 词）
  empty-states.json                 ← 空态文案（§1.8；键 → 中文，pack:sync 校验为「字符串 → 字符串」）
  answers.json                      ← 作者审定答案库（方案乙；AI 只在作者电脑上起草，作者逐条批准后才进入此文件）
  postbox.config.json               ← 留笺箱模式（默认 static）
  _drafts/                          ← 草稿与 AI 辅助稿，pack:sync 一律跳过
site/public/packs/                  ← 生成物（只由 pack:sync 写入，可整目录删除重建）
  manifest.v1.json
  search-index.v1.json
  data/<id>.v1.json                 ← 每个包的详情数据（源 JSON 全部字段 + 图片派生信息 src / w / h / dominant / lqip），界面打开详情时才加载（A1 勘误）
  img/<id>/<name>-480.webp | -960.webp | -1600.webp
  media/<id>/<name>.(mp4|webm|vtt)
site/scripts/pack-sync.mjs          ← 新建；npm 脚本 "pack:sync": "node scripts/pack-sync.mjs"（依赖从 site/node_modules 解析，S-1.2）
site/scripts/protected-guard.mjs    ← 新建；INV-01 守卫（Node crypto，S-1.1）
tools/pack-schemas/*.schema.json    ← 新建；下列 10 份 Schema 原文：common、volume、artifact、lighttable、ephemera、postcards、now、answers、postbox-config、pack-manifest
```

与受保护数据的解耦：

- `pack:sync` 只读 `site/content-packs/**` 与受保护文件（用于引用校验），只写 `site/public/packs/**` 与 `site/public/third-party-notices.txt` 的 V18 段；`site/public/packs/` 提交进 git（S-1.2）。
- 内容包 ID 一律带前缀 `vol- / art- / lt- / eph- / pc-`，不可能与故事 ID `Pnnn`、人物别名 `人物NNN` 冲突。
- 内容包只能通过 `refs` **引用**已有故事与人物；引用目标必须存在于受保护文件，否则退出码 6。内容包不得改写、覆盖或补充受保护文件的任何字段。

### 3.2 公共 Schema（`tools/pack-schemas/common.schema.json`）

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:common",
  "$defs": {
    "isoDate": { "type": "string", "pattern": "^\\d{4}(-\\d{2}(-\\d{2})?)?$" },
    "fullDate": { "type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$" },
    "packId": { "type": "string", "pattern": "^(vol|art|lt|eph|pc)-[a-z0-9]+(-[a-z0-9]+)*$", "maxLength": 48 },
    "storyRef": { "type": "string", "pattern": "^P\\d{3}$" },
    "personRef": { "type": "string", "pattern": "^人物\\d{3}$" },
    "spaceId": { "enum": ["now", "interest", "thought", "make", "together", "unfinished"] },
    "hex": { "type": "string", "pattern": "^#[0-9a-f]{6}$" },
    "shortText": { "type": "string", "minLength": 1, "maxLength": 80 },
    "bodyText": { "type": "string", "minLength": 1, "maxLength": 4000 },
    "license": {
      "type": "object",
      "required": ["kind", "source"],
      "additionalProperties": false,
      "properties": {
        "kind": { "enum": ["author-original", "procedural-original", "CC0-1.0", "CC-BY-4.0", "licensed-with-permission"] },
        "source": { "type": "string", "minLength": 1, "maxLength": 300 },
        "attribution": { "type": "string", "maxLength": 300 },
        "url": { "type": "string", "pattern": "^https://" }
      },
      "allOf": [
        { "if": { "properties": { "kind": { "const": "CC-BY-4.0" } } }, "then": { "required": ["attribution", "url"] } },
        { "if": { "properties": { "kind": { "const": "licensed-with-permission" } } }, "then": { "required": ["attribution"] } }
      ]
    },
    "image": {
      "type": "object",
      "required": ["file", "alt", "license"],
      "additionalProperties": false,
      "properties": {
        "file": { "type": "string", "pattern": "^[a-z0-9][a-z0-9._-]*\\.(jpg|jpeg|png|webp|tif|tiff)$" },
        "alt": { "type": "string", "minLength": 4, "maxLength": 200 },
        "caption": { "type": "string", "maxLength": 300 },
        "focal": { "type": "array", "items": { "type": "number", "minimum": 0, "maximum": 1 }, "minItems": 2, "maxItems": 2 },
        "license": { "$ref": "#/$defs/license" }
      }
    },
    "video": {
      "type": "object",
      "required": ["file", "poster", "captions", "durationSec", "license"],
      "additionalProperties": false,
      "properties": {
        "file": { "type": "string", "pattern": "^[a-z0-9][a-z0-9._-]*\\.(mp4|webm)$" },
        "poster": { "$ref": "#/$defs/image" },
        "captions": { "type": "string", "pattern": "^[a-z0-9][a-z0-9._-]*\\.vtt$" },
        "durationSec": { "type": "number", "minimum": 1, "maximum": 1800 },
        "license": { "$ref": "#/$defs/license" }
      }
    },
    "refs": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "stories": { "type": "array", "items": { "$ref": "#/$defs/storyRef" }, "uniqueItems": true, "maxItems": 12 },
        "people": { "type": "array", "items": { "$ref": "#/$defs/personRef" }, "uniqueItems": true, "maxItems": 12 },
        "packs": { "type": "array", "items": { "$ref": "#/$defs/packId" }, "uniqueItems": true, "maxItems": 12 }
      }
    },
    "base": {
      "type": "object",
      "required": ["schema", "id", "title", "visibility", "approved"],
      "properties": {
        "schema": { "type": "string" },
        "id": { "$ref": "#/$defs/packId" },
        "title": { "$ref": "#/$defs/shortText" },
        "visibility": { "const": "public" },
        "approved": { "const": true },
        "date": { "$ref": "#/$defs/isoDate" },
        "tags": { "type": "array", "items": { "type": "string", "minLength": 1, "maxLength": 16 }, "maxItems": 8, "uniqueItems": true },
        "refs": { "$ref": "#/$defs/refs" },
        "aiAssisted": { "type": "boolean" },
        "titleEn": { "type": "string", "minLength": 1, "maxLength": 40, "pattern": "^[A-Za-z0-9 ,.'&:/—–-]+$" }
      }
    }
  }
}
```

### 3.3 各类型 Schema

`volume.schema.json`（I-03 书架）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:volume",
  "allOf": [{ "$ref": "urn:liti-shouji:v18:common#/$defs/base" }],
  "required": ["schema", "id", "spine", "shelf", "pages"],
  "properties": {
    "schema": { "const": "v18/volume@1" },
    "id": { "type": "string", "pattern": "^vol-" },
    "spine": {
      "type": "object", "required": ["color", "material"], "additionalProperties": false,
      "properties": {
        "color": { "$ref": "urn:liti-shouji:v18:common#/$defs/hex" },
        "material": { "enum": ["linen", "kraft", "cloth", "board"] }
      }
    },
    "shelf": {
      "type": "object", "required": ["bay"], "additionalProperties": false,
      "properties": {
        "bay": { "$ref": "urn:liti-shouji:v18:common#/$defs/spaceId" },
        "order": { "type": "integer", "minimum": 0, "maximum": 999 }
      }
    },
    "summary": { "type": "string", "maxLength": 240 },
    "pages": {
      "type": "array", "minItems": 1, "maxItems": 120,
      "items": {
        "type": "object", "required": ["title"], "additionalProperties": false,
        "properties": {
          "title": { "$ref": "urn:liti-shouji:v18:common#/$defs/shortText" },
          "body": { "$ref": "urn:liti-shouji:v18:common#/$defs/bodyText" },
          "image": { "$ref": "urn:liti-shouji:v18:common#/$defs/image" },
          "date": { "$ref": "urn:liti-shouji:v18:common#/$defs/isoDate" }
        }
      }
    }
  },
  "unevaluatedProperties": false
}
```

书脊厚度由 `pack:sync` 计算，作者不填：`thicknessMm = clamp(8, 46, round(pages.length × 0.35 + 8))`。

`artifact.schema.json`（I-07 展柜）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:artifact",
  "allOf": [{ "$ref": "urn:liti-shouji:v18:common#/$defs/base" }],
  "required": ["schema", "id", "kind", "status", "role", "images"],
  "properties": {
    "schema": { "const": "v18/artifact@1" },
    "id": { "type": "string", "pattern": "^art-" },
    "kind": { "enum": ["frame", "book", "terminal", "scroll", "object"] },
    "status": { "enum": ["shipped", "prototype", "attempt", "wish"] },
    "role": { "type": "string", "minLength": 1, "maxLength": 40 },
    "note": { "type": "string", "maxLength": 600 },
    "order": { "type": "integer", "minimum": 0, "maximum": 999 },
    "images": { "type": "array", "minItems": 1, "maxItems": 6, "items": { "$ref": "urn:liti-shouji:v18:common#/$defs/image" } },
    "video": { "$ref": "urn:liti-shouji:v18:common#/$defs/video" },
    "links": {
      "type": "array", "maxItems": 4,
      "items": {
        "type": "object", "required": ["label", "url"], "additionalProperties": false,
        "properties": {
          "label": { "$ref": "urn:liti-shouji:v18:common#/$defs/shortText" },
          "url": { "type": "string", "pattern": "^https://" }
        }
      }
    },
    "materials": { "type": "array", "maxItems": 8, "items": { "type": "string", "minLength": 1, "maxLength": 24 } }
  },
  "unevaluatedProperties": false
}
```

`status` 显示规则：`wish` 与 `attempt` 的展签必须显示状态字（「设想」「尝试」），不得与 `shipped` 同样式（对应六空间「不把设想说成已交付」）。

`lighttable.schema.json`（I-08 看片台）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:lighttable",
  "allOf": [{ "$ref": "urn:liti-shouji:v18:common#/$defs/base" }],
  "required": ["schema", "id", "programNote", "items"],
  "properties": {
    "schema": { "const": "v18/lighttable@1" },
    "id": { "type": "string", "pattern": "^lt-" },
    "programNote": { "type": "string", "minLength": 1, "maxLength": 600 },
    "items": {
      "type": "array", "minItems": 1, "maxItems": 24,
      "items": {
        "type": "object", "required": ["medium", "image"], "additionalProperties": false,
        "properties": {
          "medium": { "enum": ["photo", "painting", "drawing", "film-still", "scan"] },
          "image": { "$ref": "urn:liti-shouji:v18:common#/$defs/image" },
          "title": { "$ref": "urn:liti-shouji:v18:common#/$defs/shortText" },
          "year": { "type": "integer", "minimum": 1000, "maximum": 2100 },
          "video": { "$ref": "urn:liti-shouji:v18:common#/$defs/video" }
        }
      }
    }
  },
  "unevaluatedProperties": false
}
```

`ephemera.schema.json`（I-09a 剪报墙 + I-09b 线索网节点）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:ephemera",
  "required": ["schema", "id", "kind", "medium", "date", "text"],
  "properties": {
    "schema": { "const": "v18/ephemera@1" },
    "id": { "type": "string", "pattern": "^eph-" },
    "kind": { "enum": ["clipping", "ticket", "note", "quote"] },
    "medium": { "enum": ["book", "film", "music", "exhibition", "web", "other"] },
    "text": { "type": "string", "minLength": 1, "maxLength": 280 },
    "credit": { "type": "string", "maxLength": 120 },
    "date": { "type": "string", "pattern": "^\\d{4}-\\d{2}(-\\d{2})?$" },
    "image": { "$ref": "urn:liti-shouji:v18:common#/$defs/image" }
  },
  "allOf": [
    { "$ref": "urn:liti-shouji:v18:common#/$defs/base" },
    { "if": { "properties": { "kind": { "const": "quote" } } }, "then": { "required": ["credit"] } }
  ],
  "unevaluatedProperties": false
}
```

`postcards.schema.json`（I-10 静态模式数据源 `postcards/approved.json`）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:postcards",
  "type": "object",
  "required": ["schema", "updated", "items"],
  "additionalProperties": false,
  "properties": {
    "schema": { "const": "v18/postcards@1" },
    "updated": { "$ref": "urn:liti-shouji:v18:common#/$defs/fullDate" },
    "items": {
      "type": "array", "maxItems": 500,
      "items": {
        "type": "object",
        "required": ["id", "paper", "stamp", "seal", "body", "signature", "date"],
        "additionalProperties": false,
        "properties": {
          "id": { "type": "string", "pattern": "^pc-\\d{8}-[a-z0-9]{4}$" },
          "paper": { "enum": ["ivory", "kraft", "sage", "dusk-blue", "rose-clay", "graphite"] },
          "stamp": { "enum": ["st-window", "st-leaf", "st-bird", "st-cat", "st-book", "st-lamp"] },
          "seal": { "enum": ["wax-oxblood", "wax-forest", "wax-ink", "none"] },
          "body": { "type": "string", "minLength": 4, "maxLength": 280 },
          "signature": { "type": "string", "minLength": 1, "maxLength": 24 },
          "date": { "$ref": "urn:liti-shouji:v18:common#/$defs/fullDate" },
          "reply": { "type": "string", "maxLength": 280 }
        }
      }
    }
  }
}
```

`now.schema.json`（I-01 `/now` 活字日历）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:now",
  "type": "object",
  "required": ["schema", "updated", "items"],
  "additionalProperties": false,
  "properties": {
    "schema": { "const": "v18/now@1" },
    "updated": { "$ref": "urn:liti-shouji:v18:common#/$defs/fullDate" },
    "staleAfterDays": { "type": "integer", "minimum": 7, "maximum": 365, "default": 45 },
    "items": {
      "type": "array", "minItems": 1, "maxItems": 6,
      "items": {
        "type": "object", "required": ["label", "text"], "additionalProperties": false,
        "properties": {
          "label": { "enum": ["在读", "在做", "在想", "在听", "在学"] },
          "text": { "type": "string", "minLength": 1, "maxLength": 60 },
          "refs": { "$ref": "urn:liti-shouji:v18:common#/$defs/refs" }
        }
      }
    }
  }
}
```

超过 `staleAfterDays` 时，日历显示「上次更新：YYYY-MM-DD」，不显示「此刻」字样。

`postbox.config.json`（默认值）：

```json
{ "schema": "v18/postbox-config@1", "mode": "static", "endpoint": "", "mailto": "" }
```

`answers.schema.json`（A1 新增，方案乙「作者审定答案库」，I-01 / I-08 / I-05 三个向导入口共用）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:answers",
  "type": "object", "additionalProperties": false, "required": ["schema", "updated", "items"],
  "properties": {
    "schema": { "const": "v18/answers@1" },
    "updated": { "$ref": "urn:liti-shouji:v18:common#/$defs/fullDate" },
    "items": {
      "type": "array", "maxItems": 150,
      "items": {
        "type": "object", "additionalProperties": false,
        "required": ["id", "questions", "answer", "cites", "aiAssisted", "approved"],
        "properties": {
          "id": { "type": "string", "pattern": "^ans-[a-z0-9]+(-[a-z0-9]+)*$", "maxLength": 48 },
          "questions": { "type": "array", "minItems": 1, "maxItems": 8, "uniqueItems": true,
            "items": { "type": "string", "minLength": 2, "maxLength": 40 } },
          "answer": { "type": "string", "minLength": 4, "maxLength": 80 },
          "cites": { "allOf": [{ "$ref": "urn:liti-shouji:v18:common#/$defs/refs" }],
            "anyOf": [{ "required": ["stories"] }, { "required": ["people"] }, { "required": ["packs"] }] },
          "aiAssisted": { "type": "boolean" },
          "approved": { "const": true }
        }
      }
    }
  }
}
```

`postbox-config.schema.json`（A1 新增）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:postbox-config",
  "type": "object", "additionalProperties": false, "required": ["schema", "mode", "endpoint", "mailto"],
  "properties": {
    "schema": { "const": "v18/postbox-config@1" },
    "mode": { "enum": ["static", "worker"] },
    "endpoint": { "type": "string", "pattern": "^(|https://[^\\s]+)$" },
    "mailto": { "type": "string", "pattern": "^(|[^@\\s]+@[^@\\s]+)$" },
    "authorizedOn": { "$ref": "urn:liti-shouji:v18:common#/$defs/fullDate" }
  },
  "if": { "properties": { "mode": { "const": "worker" } } },
  "then": { "required": ["authorizedOn"], "properties": { "endpoint": { "pattern": "^https://[^\\s]+$" } } }
}
```

规则：`mailto` 为空则静态模式不显示邮件按钮；运行时一律用 `=== true` / `=== 'worker'` 判定开关，不做真值转换；`authorizedOn` 登记作者授权日期（INV-06 证据），`pack:sync` 回执打印。

### 3.4 `pack:sync` 契约

命令：`npm run pack:sync`（写入）、`npm run pack:sync -- --check`（只校验不写，`prebuild` 自动执行）。

| 步 | 动作 | 失败退出码 |
|---|---|---|
| 1 | 受保护文件守卫：`site/scripts/protected-guard.mjs` 对 160 份工作区文件计算 git blob 哈希，与 `tools/protected-160.blobs` 比对（S-1.1） | 3 |
| 2 | Schema 校验（`ajv` 2020 模式，`allErrors`），跳过 `_drafts/` | 2 |
| 3 | 许可校验：每个 `image` / `video` 有 `license`；`CC-BY-4.0` 条目汇总写入 `site/public/third-party-notices.txt` 的 V18 段（幂等重写该段） | 4 |
| 4 | 引用校验：`refs.stories` ∈ `content.json` 故事 ID；`refs.people` ∈ `people/index.json` 别名；`refs.packs` ∈ 本次全部包 ID | 6 |
| 5 | 图像管线（`sharp`）：每张图输出 480 / 960 / 1600 宽 WebP（q=82，`effort 5`，去 EXIF/GPS）；1600 宽 ≤ 350 kB，超出则 q 逐级降至 70 仍超 → 失败；主色（5 簇 k-means，取面积最大簇，输出 `#rrggbb`）；16×16 LQIP WebP base64（≤ 600 B） | 5 |
| 6 | 视频：只复制，不转码；单文件 ≤ 6 MB，视频合计 ≤ 6 MB；须带 `.vtt`。随后执行**字体子集**（§4.7）：扫描全站中文与英文用字（受保护文件、内容包、`captions.en.json`、`empty-states.json`、界面文案），用 `subset-font` 为每个字重生成 unicode-range 分片 WOFF2 与 `@font-face` 样式表，输出到 `site/public/fonts/`；超出 §4.7 字体预算 → 失败 | 5 |
| 7 | 生成 `manifest.v1.json`（键排序、无构建时间戳，同输入字节一致，须通过 `pack-manifest.schema.json`）、`search-index.v1.json`（第 4.3 节）、`answers.v1.json`（`answers.json` 原样输出；`cites` 走步 4 引用校验）与每个包的 `data/<id>.v1.json`（同样确定性输出）。检索索引只存原文字段、不存倒排表；故事类只收 ID 在 `public-content.json` 中的条目，且每条 `text` 须为 V17 `dist` 已公开字符串的子串，否则退出码 6（S-1.4）；gzip 后 ≤ 250 kB，超出则按 `kind` 优先级（故事 > 人物 > 包）截短 `text` 直至达标，回执报告截短条数 | 5 |
| 8 | 体积：`site/public/packs/` 总量 ≤ 17 MB、`site/public/fonts/` 总量 ≤ 4.5 MB（均计入 §5.3 dist 分账表） | 5 |
| 9 | 输出回执：新增 / 更新 / 删除条目数、总字节、最大单图、配置 `authorizedOn` | — |
| 10 | 仅 `--check`：在内存中重新生成 manifest、检索索引、答案库产物与全部 `data/<id>.v1.json`，并重算各字体字符集散列，与磁盘产物逐字节比较，不一致即「改了内容包却忘了 sync」（S-1.2） | 7 |

`manifest.v1.json` 结构：

```json
{
  "schema": "v18/pack-manifest@1",
  "protectedSha": "<160 份总 SHA-256>",
  "volumes":   [{ "id": "vol-…", "title": "…", "bay": "make", "order": 0, "thicknessMm": 19, "spine": { "color": "#6b4a32", "material": "linen" }, "pages": 31 }],
  "artifacts": [{ "id": "art-…", "kind": "frame", "status": "prototype", "cover": { "src": "img/art-…/cover", "w": 1600, "h": 1200, "dominant": "#a88f6b", "lqip": "data:image/webp;base64,…" } }],
  "lighttable": [], "ephemera": [], "postcards": { "count": 0 }, "now": { "updated": "2026-12-05", "stale": false }
}
```

`pack-manifest.schema.json`（A1 新增，S-1.3；界面只读 manifest，不读内容包原文件）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:liti-shouji:v18:pack-manifest",
  "type": "object", "additionalProperties": false,
  "required": ["schema", "protectedSha", "volumes", "artifacts", "lighttable", "ephemera", "postcards", "now"],
  "$defs": {
    "cover": {
      "type": "object", "required": ["src", "w", "h", "dominant", "lqip"], "additionalProperties": false,
      "properties": {
        "src": { "type": "string" }, "w": { "type": "integer", "minimum": 1 }, "h": { "type": "integer", "minimum": 1 },
        "dominant": { "$ref": "urn:liti-shouji:v18:common#/$defs/hex" },
        "lqip": { "type": "string", "pattern": "^data:image/webp;base64,", "maxLength": 900 }
      }
    },
    "entry": {
      "type": "object", "required": ["id", "title", "refs"],
      "properties": {
        "id": { "$ref": "urn:liti-shouji:v18:common#/$defs/packId" },
        "title": { "$ref": "urn:liti-shouji:v18:common#/$defs/shortText" },
        "date": { "$ref": "urn:liti-shouji:v18:common#/$defs/isoDate" },
        "order": { "type": "integer", "minimum": 0, "maximum": 999 },
        "refs": { "$ref": "urn:liti-shouji:v18:common#/$defs/refs" },
        "cover": { "$ref": "#/$defs/cover" }
      }
    }
  },
  "properties": {
    "schema": { "const": "v18/pack-manifest@1" },
    "protectedSha": { "type": "string", "pattern": "^[0-9a-f]{64}$" },
    "volumes": { "type": "array", "items": { "$ref": "#/$defs/entry", "required": ["bay", "thicknessMm", "spine", "pages"],
      "properties": { "bay": { "$ref": "urn:liti-shouji:v18:common#/$defs/spaceId" }, "thicknessMm": { "type": "integer", "minimum": 8, "maximum": 46 },
        "spine": { "type": "object", "required": ["color", "material"] }, "pages": { "type": "integer", "minimum": 1, "maximum": 120 } },
      "unevaluatedProperties": false } },
    "artifacts": { "type": "array", "items": { "$ref": "#/$defs/entry", "required": ["kind", "status", "role", "cover"],
      "properties": { "kind": { "type": "string" }, "status": { "enum": ["shipped", "prototype", "attempt", "wish"] },
        "role": { "type": "string" }, "note": { "type": "string" }, "links": { "type": "array" }, "materials": { "type": "array" } },
      "unevaluatedProperties": false } },
    "lighttable": { "type": "array", "items": { "$ref": "#/$defs/entry", "required": ["programNote", "count", "hasVideo"],
      "properties": { "programNote": { "type": "string" }, "count": { "type": "integer", "minimum": 1, "maximum": 24 }, "hasVideo": { "type": "boolean" } },
      "unevaluatedProperties": false } },
    "ephemera": { "type": "array", "items": { "$ref": "#/$defs/entry", "required": ["kind", "medium", "text", "date"],
      "properties": { "kind": { "type": "string" }, "medium": { "type": "string" }, "text": { "type": "string" }, "credit": { "type": "string" } },
      "unevaluatedProperties": false } },
    "postcards": { "type": "object", "required": ["count"], "properties": { "count": { "type": "integer", "minimum": 0 } }, "additionalProperties": false },
    "now": { "type": "object", "required": ["updated", "stale"], "properties": { "updated": { "type": "string" }, "stale": { "type": "boolean" } }, "additionalProperties": false },
    "floors": { "type": "object", "description": "§1.8 各界面是否达到内容下限", "additionalProperties": { "type": "boolean" } }
  }
}
```

---

## 第 4 章 · 155 人展厅、AIGC 双层、留笺箱、掌中手账

### 4.1 155 人核心展厅（I-04 / I-05 / I-06）

数据源：`site/public/people/index.json`（只读，`schema: people-index/1.0`，`count: 155`，字段 `alias / display / label / total / span / levels / major / top`）；单人详情 `site/public/people/人物NNN.json`（只读）。境三首次进入时只拉取 `index.json`，单人 JSON 在打开 I-06 时按需拉取。

编码禁令（防止暗示未授权的亲疏或排名）：星点大小、亮度、高度、距离中心远近**不得**映射 `total`、`levels`、`major`。**实测（A1）：别名编号本身按交流量排序（`人物001` 的 `total` 最高，编号与 `total` 的 Spearman ρ = −0.986），因此任何空间位置、默认排序、抽屉顺序都不得按别名数字排列，一律用 FNV-1a 哈希序。**全部星点同一几何、同一基色（黄铜 `#b08d57`）；仅选中、悬停、筛选命中三种状态改变实例颜色。

I-04 星群墙：

| 参数 | 值 |
|---|---|
| 布局 | 5 列 × 4 行 = 20 格；**按 `alias` 的 FNV-1a 哈希值升序**依次填格（不按别名数字），第 0–14 格各 8 人，第 15–19 格各 7 人（15×8 + 5×7 = 155） |
| 格内位置 | 每格再分 4 × 2 子格（第 15–19 格空 1 个子格）；人物位于子格中心 ± 0.18 **子格**宽抖动，以 `alias` 的 32 位 FNV-1a 哈希为种子；同一别名每次位置一致 |
| 星点几何 | 低多边形双锥 32 三角面；155 实例 = 4,960 三角面 |
| 材质 | 1 种不透明 `MeshStandardMaterial`（metalness 0.85 / roughness 0.38）；不投影、不参与额外深度 pass |
| 提交 | 主色彩 pass 1 次；选中光环 1 个独立网格 1 次 |
| 筛选 | 非命中实例颜色乘 0.35；命中保持 1.0 |
| 文字 | 只给选中的 1–2 人加 HTML 纸签；名单 DOM `wall-list` 始终存在（可隐藏视觉，不可移出可访问树） |
| 拾取 | `pointer: fine`：CPU 端 2D 网格 24 CSS px，22 px 内候选 > 1 → 弹出 DOM 候选列表（≤ 6 项）。`pointer: coarse`：两级拾取——第一级点格（20 格，映射后每格 ≥ 64×56 CSS px；墙在 390 宽下占宽 ≥ 330 px、高 ≥ 224 px），命中后镜头推近该格（≤ 320 ms，reduced-motion 直接置位）；第二级格内 8 个子格，每人触区 ≥ 48×48 且互不重叠。两级都可用 `wall-list` 文字名单替代。用 `instanceId → alias` 映射表，筛选后映射保持一致 |
| 更新 | 仅在选中 / 筛选改变时写 `instanceColor` 并 `needsUpdate = true`；移动实例后重算包围球 |

I-05 目录柜：

| 参数 | 值 |
|---|---|
| 分组方式 | `year`（`span` 起始年）或 `label`（分类名）二选一，访客在柜顶切换。实测（A1）只有 3 个年份（2026：129 人、2024：17 人、2025：9 人）和 3 个分类（学习与协作 77、日常交流 50、社群交流 28），因此每组再按哈希序切成**每抽屉 ≤ 9 人**：按年 15 + 2 + 1 = 18 个抽屉，按分类 9 + 6 + 4 = 19 个抽屉，都不超过 20；标签框写「学习与协作 · 3 / 9」 |
| 柜体 | 4 列 × 5 行 = 20 抽屉位；柜体烘焙静态；抽屉面板 1 个 `InstancedMesh`（20），黄铜拉手 1 个 `InstancedMesh`（20），标签框文字为 DOM |
| 抽屉动作 | 只沿导轨 Z 轴抽出 0.32 m，用时 220–320 ms；同一时刻最多 1 个抽屉打开 |
| 卡片池 | 1 个 `InstancedMesh`，capacity 12；桌面 `count ≤ 12`，移动 `count ≤ 8`；1 张 1024² 牛皮纸图集，per-instance UV 偏移区分纸面印记；**不生成 155 张个人贴图**，卡面文字全部 DOM |
| 翻叠 | 「前一叠 / 后一叠」按钮 + 滚轮 / 横滑；窗口按池大小平移；`aria-live="polite"` 播报「第 13–24 张，共 41 张」 |
| 卡片峰值 | 任意时刻渲染卡片实例 ≤ 12 |

`showCardWindow` 合同（沿用调研伪代码并加约束）：

```js
function showCardWindow(orderedAliases, first, portrait) {
  const size = portrait ? 8 : 12;
  const ids = orderedAliases.slice(first, first + size);
  cardPool.count = ids.length;                // 隐藏抽屉时 count = 0
  writeSlotsAndPickMap(cardPool, ids);         // instanceMatrix + uvOffset + instanceId→alias
  cardPool.instanceMatrix.needsUpdate = true;
  cardPool.computeBoundingSphere();
  syncAccessibleCardList(ids, archiveStore.selectedAlias);   // DOM 列表与 3D 同窗
  archiveStore.window = { first, size };
}
```

I-06 解剖台：沿用现有 `RelationshipMap.jsx` + `map-scene.js` + `a32-tie-board.mjs`（V17 Gate D-2 亚麻悬链）。V18 只做两件事：① 挂入境三宿主账本（不再自建 Renderer）；② 与 `archiveStore` 联动。打开 I-06 时星群墙与目录柜 `visible = false`（卡片池 `count = 0`），不卸载。

联动状态（`site/src/realms/archive/archive-store.mjs`，新建，单一来源）：`{ selectedAlias, groupBy: 'year'|'label', groupKey, window: { first, size }, filter }`。星点、抽屉、卡片、搜索、DOM 名单、I-06 均只读写此 store。

验收：155/155 别名可经文字检索定位并打开 I-06；星点 1 draw、卡片 1 draw、卡片实例峰值 ≤ 12；`#/people/<alias>` 直开 155 条全部 200 并正确回落 I-04。

境三 Draw Call 记账（桌面 `cinema` ≤ 45）：烘焙壳体 ≤ 12、星点 1、光环 1、抽屉 1、拉手 1、卡片 1、展柜（I-07）≤ 8、时间河（I-09b）≤ 5、阴影 pass ≤ 6、I-06 悬链 ≤ 3、卷八预留 6，合计 45。

### 4.2 AIGC 双层架构（¥0）

| 层 | 运行位置 | 内容 | 产物 / 接口 | 约束 |
|---|---|---|---|---|
| A · 离线生成 | 作者电脑（Codex 执行） | 程序化现代主义版画配图、纸纹 / 布纹法线、藏书票纹样库、邮戳模板 | `tools/aigc/gen_prints.py`、`gen_paper_normals.py`、`gen_exlibris.py`、`gen_postmarks.py`（新建）→ `site/public/v18/aigc/` | 每次生成写 `tools/aigc/seeds.json`：种子、参数、脚本 git SHA、输出 SHA-256；许可 `procedural-original`。2026-12-06 起（卷一 Gate 18 返工 R1）：上站版画改用博物馆公有领域馆藏（`CC0-1.0`），纸布改用 CC0 实拍质感，票证改用 Blender 立体渲染；程序化只保留藏书票 / 邮戳 / 票根纹样与第 C 层模板 |
| A′ · 离线文字辅助（可选） | 作者电脑本地模型；云端免费额度须按 INV-06 逐次授权 | 导语草稿、跨展区标签建议、**答案库草稿** | `tools/aigc/draft_meta.py`、`tools/aigc/draft_answers.py`（新建）→ 只写 `site/content-packs/_drafts/`，`aiAssisted: true`、`approved: false` | 作者逐条阅读、修改，改 `approved: true` 并移入 `answers.json` 或正式目录才会发布；仓库内不存任何 API 密钥 |
| B · 访客端 AI 工作室向导 | 浏览器 | 纯前端本地检索问答 + 镜头飞移指路 | `site/src/guide/`（新建） | 0 第三方请求；只返回原文摘句，不生成句子 |
| B′ · 作者审定答案库（方案乙） | 浏览器（答案由作者事先审定） | 访客问句命中常见问题时，显示作者批准过的一句话回答 + 原文出处 | `answers.json` → `public/packs/answers.v1.json` | 0 第三方请求；运行时不调用任何 LLM；见 4.3 |
| C · 运行时生成式微艺术 | 浏览器 | 每次访问不同的藏书票纹样、邮戳编号、窗外云影 / 叶影相位 | `site/src/realms/shared/procedural.mjs`（新建） | 种子 = `hash(YYYYMMDD + sessionNonce)`（`mulberry32`）；单次生成 ≤ 3 ms；0 网络 |

### 4.3 AI 工作室向导契约

- 入口：境一发条折纸小鸟、境二工作室小猫、境三目录柜「问询卡」；三者打开同一个向导面板（DOM 对话框，`role="dialog"`），兼容旧入口 `#/?ask=1`。
- 检索索引 `search-index.v1.json`（`pack:sync` 生成，向导首次打开时才加载）：文档来源 = `content.json` 中 ID 出现在 `public-content.json` 的故事（S-1.4）、`content-pieces.json`（以 `piece_id` 为 ID）、`public-content.json`、`people/index.json`（仅 `alias / label / top / span`）、全部内容包。实测（A1）：12 篇故事全部在 `public-content.json` 中，文档总数约 210 + 内容包。每文档字段：`{ id, kind, title, text(≤ 160 字), focusKey, route }`；实际文档数 ≤ 1,500；摘句只从 `text` 中截取。
- 引擎：CJK 二元切分 + BM25（`k1=1.2, b=0.75`）+ 精确命中加权（故事 ID / 别名 / 标题完全匹配 ×3）+ 手写同义词表 `site/src/guide/synonyms.json`（≤ 300 条）；索引在 Web Worker 内构建（只在首次打开时构建一次：桌面 ≤ 150 ms、移动 ≤ 400 ms）；单次查询桌面 ≤ 50 ms、移动 ≤ 120 ms，不含构建时间。
- 输出：最多 3 张结果卡，每张 = 标题 + 原文摘句（逐字取自来源，≤ 60 字，高亮命中词）+「带我去」按钮。按钮调用 `host.request({ realm, pose: focusKey, route })`，镜头飞移后回焦到目标 DOM 入口。最高分低于阈值 τ（τ 在 21.3 阶段用 50 条作者标注问句标定，召回 ≥ 0.8 时的最大分界）→ 显示「没找到，换个说法，或看目录」+ 目录 / 搜索链接。
- 作者审定答案库（B′，方案乙）：`answers.v1.json` 与检索索引同时加载（gzip 后 ≤ 40 kB）。访客问句先与全部 `questions` 做同一套 BM25 打分；最高分 ≥ τ_ans（21.4 用 U-5 的 50 条问句标定：误答率 ≤ 5% 时的最小分界）时，第一张卡显示「作者的回答」：`answer` 原文 + `cites` 指向的原文摘句卡与「带我去」；否则只显示普通结果卡。运行时不调用任何 LLM、不改写答案文字；`aiAssisted: true` 的条目在卡片角落以小字标「AI 协助起草 · 作者审定」。不提供任何远端端点，`GuideProvider` 远端实现不再建设。
- 纸签气泡（小鸟 / 小猫 / 植物）：被动提示每次访问最多 1 张；桌面细指针停留对象约 900 ms 才出现，移开即退；关闭、Esc、滚动、键入、镜头飞移、读层或抽屉打开时取消；同一物件关闭后本次访问不再出现；主动入口（「怎么看」按钮）始终可用；轻提示不夺焦；「去窗台休息」使该生物本次访问保持静止。
- 「随手逛一圈 →」导览：固定 5 站（I-01 → I-03 → I-08 → I-04 → I-07 → 回 I-01），每站停留由访客点「下一站」推进，不自动计时；任何时刻 Esc 退出并回到出发点焦点。

### 4.4 免登录明信片留笺箱双模契约（I-10）

禁止：任何形式要求访客登录（含 GitHub、邮箱验证码、第三方 OAuth）。

前端（`site/src/postbox/`，新建）：选纸色（6）→ 选邮票（6）→ 选火漆（4，含无）→ 写正文（4–280 字）与署名（1–24 字）→ 投递动画（明信片滑入木匣 600 ms；`reduced-motion` 直接切换）。

| 模式 | `static`（默认） | `worker`（作者授权后启用） |
|---|---|---|
| 投递 | 本地生成 1200×800 明信片 PNG 供下载 + 复制文字；`mailto` 非空时显示「用邮件寄出」 | `POST {endpoint}/v1/postcards` |
| 展示 | `postcards/approved.json`（`pack:sync` 打包） | `GET {endpoint}/v1/postcards/approved`（浏览器缓存 300 s）；失败回落 `approved.json` |
| 审核 | 作者手动把收到的内容写入 `approved.json` | 先审后显：新投递一律 `pending`，作者审批后才出现在 approved 列表 |

Worker 接口（`tools/postbox-worker/worker.js`，新建；Cloudflare Workers 免费层 + 1 个 SQLite 版 Durable Object 单例 `PostboxDO`，不使用 KV）：

| 接口 | 规则 |
|---|---|
| `POST /v1/postcards` | 请求体 ≤ 2 kB JSON：`{ paper, stamp, seal, body, signature, hp, elapsedMs }`；`hp`（隐藏蜜罐字段）必须为空；`elapsedMs ≥ 4000`；`Origin` 必须等于 `ALLOWED_ORIGIN`；正文 URL 数 ≤ 1；同一 IP 哈希 3 次 / 小时、10 次 / 天；全站 300 次 / 天；通过 → 写入 `PostboxDO` 的 pending 表，返回 `202 { id, status: "pending" }`；不回显内容 |
| `GET /v1/postcards/approved` | 返回与 `postcards.schema.json` 同构的 JSON：从 `PostboxDO` 读出单行快照，响应头 `Cache-Control: public, max-age=300`（workers.dev 上 Cache API 不可用，不依赖边缘缓存）；作者审批时重写快照 |
| `POST /v1/admin/postcards/<id>/approve`、`/reject` | `Authorization: Bearer <ADMIN_TOKEN>`（Worker Secret）；作者用 `tools/postbox_moderate.py`（新建）或 curl 调用 |
| 隐私 | IP 只存 `SHA-256(ip + IP_SALT)`，计数行 48 小时后由 DO alarm 清理；不存 UA、不存原始 IP |
| 免费层核算 | SQLite 版 Durable Objects 免费层：写入 10 万行 / 天、强一致，超额只报错、不计费。每次投递 = 1 行内容 + 3 行计数（IP 小时、IP 天、全站天；事务内 `UPDATE … RETURNING` 原子累加）= 4 行；全站 300 次 / 天 ≈ 1,200 行，远低于上限 |
| 失败回落 | 任何 5xx、429 或超时：前端自动降为 static 模式（生成 PNG + 复制文字），提示「暂时寄不出去，可以先保存这张明信片」 |

《5 分钟部署指南》（卷九 26.2 产出，宪法锁定步骤）：① 用邮箱注册 Cloudflare 免费账户（保持 Workers Free 计划，不绑定任何付款方式）；② Workers → 新建 → 粘贴 `worker.js`；③ 绑定 Durable Object `PostboxDO`（SQLite 存储）；④ 设置 Secrets `ADMIN_TOKEN`、`IP_SALT`、`ALLOWED_ORIGIN`；⑤ 把 Worker 地址填入 `site/content-packs/postbox.config.json` 并 `npm run pack:sync`。每步配截图位与预期结果。部署属于向第三方服务上传，执行前须作者明确授权（INV-06）。

### 4.5 手机端「掌中手账」390 / 360 双机位契约

| 参数 | 桌面 1440×900 | 手机 390×844（补测 360×780） |
|---|---|---|
| 相机轨道 | `overview → approach → inspect`，垂直 FOV 38°–44° | 同语义锚点单独起落点，FOV 44°–50°；目标物屏占比提高，竖向叠放，不裁掉信息 |
| 点击候选区 | 视口中间约 68% 宽；上区 `x230–1210, y155–435`；下区 `x230–884, y524–680` 与 `x912–1210, y542–680` | 横向 `x20–370`；上区 `y112–394`；主触区 `x20–242, y430–604`；次触区 `x252–370, y478–604`；360 宽两侧各留 20 CSS px，其余按比例重算；矮屏用容器可用高度计算 |
| 安全区 | 顶 / 底各 72 CSS px | 顶 56 CSS px；底部快捷栏 56 CSS px + `env(safe-area-inset-bottom)` |
| 触点 | ≥ 24×24（WCAG 2.2 AA）且主操作 ≥ 44×44 | 全部 ≥ 44×44 CSS px，互不重叠；3D 拾取体映射到 CSS 像素后同样 ≥ 44×44 |
| 命中换算 | `getBoundingClientRect()`；DPR 不参与 CSS 命中 | 同左 |
| 手势 | 拖拽环视仅在明确控件激活 | 横向位移 12 px 且横向分量占优才锁定为横滑；纵向交给原生滚动；`pointercancel` / 多指中断回原状态；双指缩放仅限放大镜与看片台图内；禁用陀螺仪 |
| 横向溢出 | — | `document.documentElement.scrollWidth ≤ innerWidth`（390 与 360 均为 0 溢出） |
| 正文 | ≥ 17 px / 行高 1.8 | ≥ 16 px / 行高 1.75；读层打开时快捷栏不遮挡正文（底部内边距 = 栏高 + 安全区） |

底部快捷栏（每境 4 个入口，文字 ≤ 4 个汉字，13 px，图标 + 文字）：

| 境 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 境一 | 读一篇 | 书架 | 问小鸟 | 去别处 |
| 境二 | 看片台 | 剪报墙 | 写明信片 | 去别处 |
| 境三 | 星群 | 目录柜 | 查人名 | 去别处 |

「去别处」打开底部抽屉：三境 + I-11 杂志视图 + 搜索。快捷栏按钮与 DOM 列表以同一 ID 调用同一次 `host.request()`。

### 4.6 英文题注（A1 新增：只做点缀，提升质感）

定位：英文不是翻译版，而是像美术馆展签、杂志栏目眉题那样的**小号题注**，与中文主文字配对出现，强化「瑞士平面 + 手记」的编辑感。

| 项 | 规则 |
|---|---|
| 用在哪里 | 栏目眉题（如「采光书房 · The Reading Room」）、界面标题副题、书架格签与书脊、展柜展签的品类与状态（`Prototype` / `Attempt` / `Wish`）、看片台节目单编号、时间河月份刻度（`Jul` `Aug`…）、明信片邮戳与火漆、页脚落款、打印画册扉页 |
| 不用在哪里 | 正文段落、故事内容、人物信息、按钮主文字、错误提示；不做整句机翻 |
| 长度 | 每条 ≤ 6 个英文单词；每屏同时可见 ≤ 3 条 |
| 排版 | 中文为主；英文字号为中文的 0.72 倍，字距 +0.08em，小型大写或全大写，颜色取同时段正文色降一级（仍须满足 WCAG AA 对比度）；与中文之间用细间隔点「·」或换行，不用括号 |
| 语义 | 包在 `<span lang="en">` 中；读屏顺序在中文之后；`aria-hidden` 不得用于唯一含义的英文 |
| 来源 | 全站题注集中在 `site/content-packs/captions.en.json`（键 → 英文），内容包条目可选字段 `titleEn`（见 §3.2 `base`）；全部由 Claude 起草、作者批准，不在代码里散写英文 |
| 字体 | 英文题注统一用 EB Garamond（斜体或小型大写，§4.7）；中文按所在界面的字体方案 |
| 禁止 | 中英混排的整句口号、装饰性乱码英文、为凑格调而用的生僻词 |

### 4.7 字体系统（A1 新增：按界面区分，精美有质感）

总则：字体是 V18 质感的第一要素。全部字体**自托管、免费可商用（SIL OFL 1.1）**，不请求任何第三方字体服务；全站最多 5 个字族，按界面性格搭配，不得每屏另起一套。

字族（许可均为 SIL OFL 1.1，`pack:sync` 将许可全文写入 `third-party-notices.txt`）：

| 代号 | 字族 | 角色 | 字重 |
|---|---|---|---|
| F1 | 思源宋体 Source Han Serif SC（Noto Serif SC） | 中文正文与标题主力：书卷气、编辑感 | Regular 400、SemiBold 600 |
| F2 | 思源黑体 Source Han Sans SC（Noto Sans SC） | 界面标签、按钮、杂志栏目大标题 | Light 300、Bold 700 |
| F3 | 霞鹜文楷 LXGW WenKai | 「手写」痕迹：纸签、便签、明信片、空态手写卡、小鸟与小猫气泡 | Regular |
| F4 | EB Garamond | 英文题注、卷册扉页、杂志期号与页码 | Italic、Small Caps（Regular） |
| F5 | IBM Plex Mono | 档案编号、目录卡编号、时间河刻度、明信片邮戳编号 | Regular |

2026-12-06 补充（卷一 Gate 18 返工 R1）：作者按 18.3b-r1 对比样张选定**丙套 + Fraunces**，各角色改为：标题 / 书脊 / 扉页 = 得意黑 Smiley Sans（F1 的标题角色移交给它）；中文正文 = 思源宋体 Regular（F1 保留正文）；界面小字 = 朱雀仿宋 Zhuque Fangsong（取代 F2 思源黑体）；手写 = 霞鹜文楷（F3 不变）；英文题注 = Fraunces（取代 F4 EB Garamond）；编号 = IBM Plex Mono（F5 不变）。字族因此为 6 个：总则「全站最多 5 个字族」改为「最多 6 个，其中第 6 个只许收拉丁字母与数字」；同一屏仍不超过 3 个字族；`site/public/fonts/` 总量、单片与首屏上限不变。上面按界面搭配表中的 F1 SemiBold（标题）一律读作得意黑，F2 一律读作朱雀仿宋，F4 一律读作 Fraunces。

按界面搭配（字号、行高、字距的精确值由各卷 ① 段给出，Antigravity 在 Style Frame 中定稿）：

| 界面 | 标题 | 正文 / 主要文字 | 点缀 |
|---|---|---|---|
| I-01 采光书房、`/now` 活字日历 | F1 SemiBold | F1 Regular；活字日历用 F1 加大字距模拟铅字 | F4 栏目眉题 |
| I-02 案台阅读器 | F1 SemiBold | F1 Regular，正文 ≥ 17 px / 行高 1.8（手机 16 / 1.75） | F4 页码与卷名 |
| I-03 成长书架 | F1 SemiBold（书脊竖排） | F1 Regular | F3 空书格手写卡；F4 卷号 |
| I-04 星群墙、I-05 目录柜、I-06 档案夹 | F2 Light | F2 Light / F1 Regular（档案正文） | F5 编号；F3 纸签 |
| I-07 器物展柜 | F1 SemiBold | F2 Light 展签 | F4 品类与状态（`Prototype` 等） |
| I-08 看片台 | F1 SemiBold | F1 Regular 节目单 | F4 画家与年代；F5 节目编号 |
| I-09a 剪报墙 | F1 / F3 混排（剪报用 F1，便签用 F3） | 同左 | F5 票根编号 |
| I-09b 时间河 | F2 Bold 年份 | F1 Regular | F5 月份刻度；F4 `Jul` `Aug` |
| I-10 留笺箱 | F1 SemiBold | 明信片正文与署名 F3 | F5 邮戳编号；F4 邮戳英文 |
| I-11 瑞士杂志 / 打印画册 | F2 Bold 大标题（瑞士网格） | F1 Regular | F4 期号、页码；F5 目录编号 |

体积与加载：

| 项 | 规则 |
|---|---|
| 子集方式 | `pack:sync` 步 6 扫描全站实际用字，为每个字重生成按 unicode-range 切分的 WOFF2 分片（每片 ≤ 60 kB），浏览器只下载当前页面用到的分片；F3 额外包含《通用规范汉字表》一级字 3500 字，保证访客写明信片时手写体不缺字 |
| 首屏 | 只预加载「境一首屏标题子集」（F1 SemiBold 仅含首屏可见标题字 + F4 眉题），≤ 60 kB，计入 §2.1；其余字体在 `LIVE_IDLE` 后按界面加载 |
| 防跳动 | 每个 `@font-face` 配系统回退字体的 `size-adjust`、`ascent-override`、`descent-override`，使字体替换前后行高与换行一致，CLS 仍须 ≤ 0.02；正文用 `font-display: swap`，3D 纸签用 `font-display: block`（≤ 300 ms） |
| 总量 | `site/public/fonts/` ≤ 4.5 MB（计入 §5.3 分账表）；单次访问实际下载字体 ≤ 400 kB（Gate 简报记录） |
| 3D 中的文字 | 仍按 §6.8 一律 DOM 或 SDF，不烘进贴图；SDF 文字使用同一套字体子集生成 |
| 禁止 | 引用第三方字体 CDN；使用许可不明或仅限个人使用的字体；同一屏出现 3 个以上字族；用伪粗体 / 伪斜体（必须加载真实字重） |

### 4.8 色彩系统（2026-12-06 新增：不锁死单一色调，按界面与场景搭配）

总则：V18 不再锁定「米色纸 + 棕墨」一种色调。全站用一套可以随时扩充的**色谱库**，每个界面、每个场景按自己的气质从库里取一套配色；七时段光线（§0.4 七时段锚点）只改变配色的明暗与冷暖，不替换配色本身。材质仍是纸、木、布、黄铜（`AGENTS.md`「纸木、自然光」），颜色落在墙面、布面、书封、印章、票证与界面强调色上，而不是把纸木本身染色。

**每套配色的结构**（色谱库 `site/src/theme/palettes.v1.json`，新建，代码落地阶段由卷二指定）

| 字段 | 含义 |
|---|---|
| `id` / `name` | 英文代号 / 中国传统色名，例 `qunqing` / 群青 |
| `dominant` | 主色：大面积色场（墙面、背景带、封面） |
| `support` | 辅色：次一级色场 |
| `accent` | 点缀：只用于需要强调的少量元素（按钮、印章、当前项） |
| `paper` / `ink` | 该配色下的纸色与墨色（正文底与正文字） |
| `night` | 同一套配色的夜间版本（以上各字段的夜间值） |

**色谱库初稿**（可随时增加；Antigravity 在各境 Style Frame 定稿具体色值）

| 代号 | 名称 | 主色 / 点缀 | 气质 |
|---|---|---|---|
| `qunqing` | 群青 | 群青 / 朱砂 | 现代、对比强，宜傍晚与夜间 |
| `shilv` | 石绿 | 石绿 / 藤黄 | 温和有生气，宜清晨到午后 |
| `yanzhi` | 胭脂 | 胭脂 / 石青 | 东方、浓烈，宜作点睛 |
| `daiqing` | 黛青 | 黛青 / 赭石 | 沉静、档案感 |
| `xiangse` | 缃色 | 缃色 / 黛蓝 | 明亮、纸本感，宜午后阅读 |
| `mizong` | 米棕（现行） | 米色 / 棕墨 | 保留作打印版与对照 |

**界面默认搭配**（初稿；每卷 ① 段登记本卷界面所用配色，Antigravity 可调整）

| 界面 | 默认配色 |
|---|---|
| I-01 采光书房、I-02 阅读器 | 白天 `xiangse`，傍晚起 `qunqing` |
| I-03 成长书架 | `yanzhi` 书封点缀，底色随书房 |
| I-04–I-07 档案馆与器物长廊 | `daiqing` |
| I-08 看片台 | 深底 + 作品本色（不给作品加色） |
| 境二花房的墙面与窗框（各界面共用） | 不用绿色系（植物本身是绿色，避免撞色），默认 `xiangse` |
| I-09a 剪报墙 | `xiangse` |
| I-09b 时间河 | `daiqing` |
| I-10 留笺箱 | `yanzhi`（邮政与印泥感） |
| I-11 杂志与打印 | 白底 + 单一 `accent`（瑞士网格）；打印用 `mizong` |

**规则**

- 同一屏最多 1 个主色 + 1 个辅色 + 1–2 个点缀；正文与背景对比度达到 WCAG 2.2 AA。
- 切境或换界面时，配色随镜头过渡渐变，不跳变；`prefers-reduced-motion` 下直接切换。
- 馆藏作品与实拍质感保持本色，不按配色调色（卷一 Gate 18 返工 R1）。
- §6.8 的禁区仍然有效：霓虹灯阵、全屏纯色平涂背景等一律不用；色场须带光影或材质，不做纯平涂。
- **增加或调整一套配色不需修宪**：作者在会话中同意即可，由 Codex 写入色谱库并在进度看板登记；删除已上线的配色或改动本节规则才需修宪。

---

## 第 5 章 · D 盘单根与过 Gate 滚动清理

### 5.1 目录（作者 Windows 本机）

```text
D:/CodexSiteHandoff/
  v17-immersion/            Codex 工作副本（V18 继续在此目录，分支切换为 codex/v18-realms）
    版本快照/               终包 + 同名 JSON 回执 + 当前回滚点
    回退预览/               V15 / V16 / V17 / V18 基线与 Gate 原帧
  website-archives/         作者确认后的离线归档：V15/ V16/ V17/ V18/（冻结包 + 清单 + SHA-256）
  website-cache/
    npm/                    npm_config_cache
    playwright/             PLAYWRIGHT_BROWSERS_PATH
    tmp/                    TEMP / TMP（Codex 会话内）、Blender 临时目录
  jobs/  recovery/  storage-audit/   既有目录，V18 不动
```

C 盘零写入：Codex 每次会话开头执行 `tools/v18_env.ps1`（新建），设定 `npm_config_cache`、`PLAYWRIGHT_BROWSERS_PATH`、`TEMP`、`TMP`、Blender `--temp-dir` 指向上述 D 盘路径，并在回执中打印 C 盘剩余字节。判定（2026-12-06 勘误）：本项目工具会写入的 C 盘缓存目录（清单见卷一 18.1a）会话前后合计增长 ≤ 50 MB，且会话结束时上述环境变量仍指向 D 盘，否则 FAIL；整机 C 盘剩余差值含其他应用写盘、无法归因，只报告不判定。

### 5.2 前置条件（V18 开工前必须完成）

1. V17 公网验收通过（仓库已改 Public，Pages 返回 200，792 个生产文件散列匹配）。
2. 按《V18 前期准备 · 磁盘空间盘点与安全清理建议》第 ② 档清理 8.374 GB（30 个普通中间 ZIP + 旧阶段预览）；第 ① 档永久保留项不动；第 ③ 档逐项等待作者确认。
3. 清理回执：删除清单（路径、字节、SHA-256）、清理前后 C / D 剩余字节。

### 5.3 预算

| 项 | 上限 | 检测 |
|---|---|---|
| `site/dist` | ≤ 63.5 MB，且下方分账表逐项达标 | 每阶段步骤 3 |
| **V18 增量**：18.1 记录基线 `B0`（`v17-immersion/` + `website-archives/` 字节），终态 − B0 | ≤ 1.5 GB（含 `website-archives/V18/`） | `tools/v18_disk_budget.py`（新建）每 Gate 输出 B0、当前值、增量 |
| 同上，不含 `node_modules` 增量 | ≤ 800 MB | 同上 |
| 判定时点（A1 勘误） | 上两行在每个 Gate 按「§5.4 清理后」口径判定，并在终态判定；Gate 之间各阶段的实时值只报告（各段快照属于待清理的临时件） | 同上 |
| `.git` 增量（V18 期间） | ≤ 300 MB；GLB / lightmap / Poster 只在小阶段第 ⑥ 段提交最终版，中间迭代不提交 | `git count-objects -vH` |
| `D:/CodexSiteHandoff/v18-sources/`（`.blend` 源文件） | 计入 V18 增量；不入 git | 同上 |
| `website-cache/` | 不计入，可整目录重建 | — |

`site/dist` 分账表（A1 新增，`v18_disk_budget.py` 逐项检测）：

| 分账 | 上限 |
|---|---:|
| V17 继承（现有 `site/public` + V17 chunk，冻结；A1 实测 `site/dist` = 23 MB） | 23 MB |
| `public/packs/`（其中视频合计 ≤ 6 MB、单个 ≤ 6 MB） | 17 MB |
| `public/fonts/` 自托管字体分片（§4.7） | 4.5 MB |
| `public/v18/` 三境 GLB + 色图（桌面 + 移动）+ 本地 AIGC 产物（不含 `curated/`） | 8 MB |
| `public/v18/curated/` 卷一馆藏版画、实拍纸布贴图、立体票证（2026-12-06 新增） | 3.5 MB |
| 三境 × 七时段 lightmap（桌面 1024² + 移动 512²） | 4 MB |
| Poster（3 境 × 7 时段 × 2 视口，均值 ≤ 60 kB，单张 ≤ 140 kB） | 2.5 MB |
| `#/magazine` 纯读档静图 | 1.0 MB |
| **合计** | **63.5 MB** |

单位口径（A1 勘误）：本宪法 kB = 1,000 字节、MB = 1,000,000 字节、GB = 10⁹ 字节（与 Vite 构建日志一致）；MiB 仅用于显存。

### 5.4 滚动清理规则

- 小阶段快照命名 `V18_<阶段号>_<短名>`（`python3 tools/version.py save V18_19.1_realm-host`）；预览目录 `回退预览/<阶段号>/`。
- Gate N 通过且作者签认后，Codex 执行：删除本卷各小阶段 ZIP 与 `回退预览/<阶段号>/`，保留 ① Gate N 里程碑 ZIP + JSON 回执；② Gate 简报引用的原帧（转 WebP q90 后归档到 `交付/V18_视觉验收/GateN/`）；③ 压测原始 JSON。删除前先校验保留项 SHA-256 与简报链接可打开。
- 每代永久保留 1 个终包 + 回执：V15（`v15-baseline`）、V16（`v16.0.0`）、V17（`版本快照/立体沉浸_V17.zip`，SHA-256 `ab528078fe0e01af131e08635d151fbffbe4d64dd48e2dd8c1546f15493edc4e`）、V18（卷十产出）。
- V18 增量超 1.5 GB 时，Codex 不自行删除第 ① 档内容，输出「超额清单 + 每项可节省字节 + 建议去向（离线归档 / 保留）」交作者决定。

---

## 第 6 章 · 10 卷 40 阶段总表、模型矩阵与协作协议

### 6.1 分支与所有权

| 分支 / 标签 | 所有者 | 内容 | 禁止 |
|---|---|---|---|
| `main`（`b8e52a9`）/ `v15-baseline`（`432aeebc`）/ `v16.0.0` | 作者 | 公开基线 | 任何 AI 直接写入；合并须作者授权 |
| `antigravity/redesign`（规划文档分支，沿用原名） | 作者 | 本宪法、10 卷规划书、Gate 结论与返工单、Style Frame 概念图登记 | 任何 AI 改写作者已批准的文件内容；Codex 只可**原样推送**作者批准的文件，并附 `v18_doc_lint.py` 报告 |
| `codex/v17-immersion`（`a11b026`） | Codex | V17 终审与 V18 调研，冻结 | V18 实现提交 |
| `codex/v18-realms`（新建） | Codex | V18 全部实现、资产、验收证据；从 `origin/codex/v17-immersion` 最新提交切出（须包含 `d6ac945` 与 `a11b026`） | 触碰 `main`；向 `antigravity/redesign` 写入原样推送以外的内容 |

本机预览端口：4285 候选（`npm run preview`）、4289 V17 终审基线（由 `d6ac945` 构建）、4288 V15 基线。

### 6.2 规划书撰写分工

三方角色（A1）：**Codex = 施工队兼质检员**（额度多：全部实现、自测、脚本核对、推送）；**Claude = 总设计师**（额度少：宪法、骨架卷、逻辑类升级）；**Antigravity = 美术总监**（额度少：概念图、视觉参数、Gate 美术审图）。不再使用 Gemini 网页版。

| 文档 | 骨架与规则（①③④⑥段） | 视觉参数（①中的色阶 / 材质 / 灯光 / 构图、②⑤段） | 核对与推送 | 审定 |
|---|---|---|---|---|
| 本宪法修订 | Claude | — | Codex（doc-lint + 原样推送） | 作者 |
| 卷一 Phase 18 内容管线 | Claude（全卷） | — | Codex | 作者 |
| 卷二 Phase 19 渲染内核 | Claude（全卷） | — | Codex | 作者 |
| 卷三 Phase 20 境一 书房 | Claude | Antigravity | Codex | 作者 |
| 卷四 Phase 21 书架、小生命、向导 | Claude | Antigravity（小鸟造型与纸签视觉） | Codex | 作者 |
| 卷五 Phase 22 境二 花房 | Claude | Antigravity | Codex | 作者 |
| 卷六 Phase 23 人际档案馆 | Claude（全卷） | Antigravity（仅暗木与黄铜材质参数） | Codex | 作者 |
| 卷七 Phase 24 器物长廊 | Claude | Antigravity | Codex | 作者 |
| 卷八 Phase 25 光影天气季节 | Claude | Antigravity | Codex | 作者 |
| 卷九 Phase 26 留笺箱、手机、打印 | Claude（全卷） | Antigravity（明信片纸色 / 邮票 / 火漆视觉） | Codex | 作者 |
| 卷十 Phase 27 压测与封包 | Claude（全卷） | — | Codex | 作者 |

合卷顺序：Claude 先交骨架（视觉参数位留 `【待美术】` 占位）→ Antigravity 只填占位、不改骨架 → Codex 跑 `v18_doc_lint.py`（路径真实存在、数值与宪法一致、无残留占位）→ 作者批准 → Codex 原样推送。

规划书路径：`交付/V18_规划书/卷<一…十>_Phase<NN>_<短名>.md`。每卷开头必须引用本宪法条款号，不得重述或改写数值。

**2026-12-06 补充（作者决定：Claude 多做前端审美，按额度灵活调整）**

| 角色 | 在上表之外新增的职责 | 不做 |
|---|---|---|
| Claude | 各卷看得见的部分出**网页原型**：场景首屏、切境转场节奏、纯读档 2D 页、3D 之上的文字排版与动效；给出配色与字号的具体取值；每个出样张的阶段做一次**审美复核**（看样张、按《V18 审美与决策备忘》判断、给 Codex 写返工要点） | 写生产实现代码；建模与烘焙；推送任何分支 |
| Codex | 照 Claude 原型实现到生产代码；建模、烘焙、管线、测试、性能 | 自行改原型定下的配色、字号与节奏（要改先回报） |
| Antigravity | 概念图与 Gate 美术审图（不变） | — |

工作量控制：
- Claude 每卷最多出 **2 轮**原型或审美返工；额度紧时改为只看截图、只写返工要点。
- 作者可随时在会话中调整分工，不需修宪。
- 原型是参考件，放 `交付/V18_原型/<卷>/`，不进 `site/`；它定下的取值写进该卷规划书 ① 段，Codex 以规划书为准。
- 所有 AI 开工前先读 `交付/V18_审美与决策备忘.md`（作者口味、已定选择与理由、踩过的坑），备忘每过一个 Gate 由 Claude 补充、作者批准后推送。

### 6.3 每小阶段「6 段硬规格模板」

```markdown
### <阶段号> <标题>
**模型**：<gpt-6.2-astra | gpt-6.2-sol> / <high | medium>　**引用宪法条款**：<§x.y, …>
**改动文件**：<现有路径（现有）/ 新建路径（新建）逐行列出>

#### ① 精确视觉与几何参数表
| 项 | 值 |  ← 相机（FOV / 位置 m / 目标 m / 倾角°，桌面与竖屏各一行）、物件米制尺寸、Hex 色阶（七时段各一列）、
               材质（baseColor / roughness / metalness / normal 强度 / AO 强度）、灯光（色温 K / 强度 / penumbra / 阴影尺寸）、
               动作时长 ms 与缓动曲线

#### ② 负面禁区（Anti-Patterns）
- 逐条可判定，例：「纸面 roughness < 0.6」「全屏纯色背景」「圆形硬边聚光」「文字烘进贴图」

#### ③ 交互状态机与打断 / 回焦契约
- 状态表（沿用 §1.7 五态）+ 本阶段特有状态；Esc / 返回 / 新意图 / reduced-motion / 失败 各自落点与焦点

#### ④ 自动化白盒机测指标
| 指标 | 阈值 | 工具 |  ← 三角面、Draw Call、纹理显存、账本归零、rAF 计数、首屏字节、WCAG 对比度、
                             390/360 横向溢出、触点 ≥ 44、INV-01…08

#### ⑤ Style Frame
- 新 3D 场景开工前：Antigravity 出概念定调图（AI 生成，仅作内部参考，不进入 site/，登记「AI 生成 · 内部参考」）
  + Codex Pillow 构图线框（1440 / 390 比例框 + 七时段色阶），路径 交付/V18_视觉验收/<阶段号>/style-frame/

#### ⑥ 执行与收尾
- 构建 → 机测 → 快照名 V18_<阶段号>_<短名> → commit → 对照 §6.5 矩阵判定连跑 / ⏸️ / Gate 停机
```

单阶段工作量上限（S-1.7）：新建文件 ≤ 8、改动现有文件 ≤ 6；超出则拆为 `<阶段号>a` / `<阶段号>b`，两段共用快照名前缀，不新增 Gate，⏸️ 判定看 b 段。脚本生成的产物（`site/public/packs/**`、`site/public/fonts/**`、`site/public/v18/aigc/**`、验收截图与 `metrics.json`、快照与回执）及包管理器自动改写的 `package-lock.json` 不计入文件数（A1 勘误）。

### 6.4 Codex 6 步原子闭环（V18 版）

1. **读卷定位**：只读本宪法被引用条款 + 当前小阶段章节 + 改动文件；先输出参数摘要（相机、材质、预算）再动手。
2. **实现**：Blender 离线脚本（`tools/blender/v18_*.py`）→ 资产输出 `site/public/v18/` → Three.js / GLSL / React / CSS。
3. **构建门禁**：`site/` 内 `npm run pack:sync -- --check && npm run build`；0 错误、0 条 `>500 kB` 告警、`base: './'`；`site/scripts/protected-guard.mjs` 通过；`site/dist ≤ 63.5 MB` 且 §5.3 分账表逐项达标。
4. **机测**：`python3 tools/v18_perf_gate.py --stage <X.Y>`（G1–G4 指标 + 预算表）与 `python3 tools/v18_route_audit.py`（INV-02/03）；采集 1440×900 与 390×844 的 15:30 / 21:30、360×780 21:30，及七时段条带；输出 `交付/V18_视觉验收/<X.Y>/metrics.json`。
5. **自查**：任何一项超阈值 → 原地修正后复测，单阶段最多 2 轮；2 轮仍超 → 写 `CONSTITUTION-CONFLICT` 并停机。
6. **快照与停顿判定**：`python3 tools/version.py save V18_<X.Y>_<短名>`；语义化 commit 推送 `codex/v18-realms`；查 §6.5：同档 → 直接进入下一阶段；跨档 → 输出 §6.6 停顿模板并停机；到达 Gate → 产出 Gate 简报并停机。

`metrics.json` 必含字段：`stage, commit, tier, viewport, firstScreenBytes, posterMs, domEntryMs, firstFrameMs, tris, drawCalls, textureMiB, gpuResidentMiB, handoffPeakMiB, frameWorkP95, ledgerAfterRelease, rafPer10sIdle, overflowX, minTouchPx, contrastMin, protected160, routes, faults`。

### 6.5 40 阶段总表与模型矩阵

| 卷 / Gate | 阶段 | 内容 | 模型 / 强度 | 完成后动作 | 返工升档 |
|---|---|---|---|---|---|
| **卷一 Phase 18** 内容管线与本地 AIGC | 18.1 | D 盘单根环境脚本 `tools/v18_env.ps1`、`tools/v18_disk_budget.py`、`.gitattributes`、`tools/protected-160.blobs` / `.sha256` + 守卫、`tools/v18_doc_lint.py`、`tools/v18_gate_check.py`（骨架）与阈值表（§6.9）、进度看板生成脚本（§6.11） | `gpt-6.2-sol / medium` | ⏸️ → `sol / high` | `sol / high` |
| | 18.2 | `site/content-packs/` 目录、10 份 Schema（§3.1）、`pack:sync` 步骤 1–4 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 18.3 | `pack:sync` 步骤 5–10：WebP 三宽、主色、LQIP、字体子集分片（§4.7）、`manifest` 与详情数据、检索索引、答案库产物、`--check` 过期检测 | `gpt-6.2-sol / high` | ⏸️ → `astra / high` | `astra / high` |
| | 18.4 | 本地程序化 AIGC：版画、纸纹 / 布纹法线、藏书票、邮戳 + `seeds.json` | `gpt-6.2-astra / high` | **Gate 18 停机** | 保持 |
| **卷二 Phase 19** 渲染内核 | 19.0 | 开工前检查 + G1 测法自证 + `site/dist` 分账实测（2026-12-06 新增） | `gpt-6.2-sol / medium` | 连跑 | `sol / high` |
| | 19.1 | `realm-host.mjs` + `resource-ledger.mjs` + 定格覆盖层 + 串行切境（先以 V17 书桌与 V17 微缩屋作两个临时境验证） | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 19.2 | `tier-probe.mjs` 三档 + 运行时降档 + `scheduler.mjs` 0 fps + KTX2 评估 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 19.3 | 首屏骨架：`index.html` 静态 DOM 入口、Poster **管线**（先用卷一素材在 Blender 摆临时书房角落渲染 Poster 验证 G1，作者看样后再继续；正式境一 Poster 由 20.1b 输出，Gate 20 复测 G1）、分包与预取、`v18-routes.mjs` 旧深链映射 + 意图分派表 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 19.4 | `v18_gate_check.py` 补齐 G1–G5 阈值 + 纯读档 `#/magazine` 双视图（静图槽位先用 V17 原帧，三境静图由 20.1b / 22.1b / 23.1b 补齐）、5 类故障注入、30 轮压测工装（先用 19.1 两个临时境跑通）+ `?debug=hud` | `gpt-6.2-sol / high` | **Gate 19 停机** | `astra / high` |
| **卷三 Phase 20** 境一 采光书房 | 20.1 | a：Blender 建景 + 境一 GLB + 竖屏 `portrait` pose 与境一快捷栏；b：七时段 Cycles lightmap 分片烘焙 + 正式 Poster + 纯读档静图 | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 20.2 | 实时动态件（窗影、台灯、茶汽、挂钟 1 fps）+ 首访 3.5–5 s 入场漫游（跳过按钮、回访与 reduced-motion 跳过）+ 450 ms 亚麻纱帘显影 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 20.3 | 静物轻把玩（台灯开关、放大镜局部放大、黑胶首访静音、明信片背面短注、01:30 折纸鹤）+ 艺廊动词微光标 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 20.4 | `/now` 活字日历 + 3D→2D 案台阅读接棒（继承 V17 B-2）+ P110 / P105 回归 | `gpt-6.2-sol / high` | **Gate 20 停机** | `astra / high` |
| **卷四 Phase 21** 书架、小生命、向导 | 21.1 | 成长书架：六空间书格 + `volumes/` 书脊 `InstancedMesh`、自动增厚、抽书摊开（前置：§6.12《内容地图》与扩写稿已获作者批准） | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 21.2 | 发条折纸小鸟（4 枢轴）+ 纸签规则（工作室小猫移至 22.2） | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 21.3 | 向导检索引擎 + 同义词表 + τ 标定 + 「带我去」镜头飞移（本阶段只验收境一内目标；跨境目标在 22.4、23.4 回执中各补一条回归） | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 21.4 | 作者审定答案库：`draft_answers.py` 起草（只写 `_drafts/`）+ `answers.json` 打包 + τ_ans 标定 + 运行时匹配与出处卡（「随手逛一圈」导览移至 24.4） | `gpt-6.2-sol / medium` | **Gate 21 停机** | `sol / high` |
| **卷五 Phase 22** 境二 玻璃花房 | 22.1 | a：Blender 花房与廊庭建景 + GLB + 左窗推镜切境 + 竖屏 pose 与境二快捷栏；b：七时段分片烘焙 + Poster + 纯读档静图 | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 22.2 | 植物顶点风场（叶根权重 0、两低频项共享 uniform）+ 工作室小猫（呼吸 ≤ 1%、抬头 ≤ 8°、尾 3 节，自 21.2 移入）+ 阳光地毯驻留 + 时段 / 天气联动 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 22.3 | 发光看片台 `lighttable/`：节目单、拾起放大、点「播放」才取媒体、字幕 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 22.4 | 剪报票根墙 `ephemera/` + 留笺箱实体占位 | `gpt-6.2-sol / medium` | **Gate 22 停机** | `sol / high` |
| **卷六 Phase 23** 境三 人际档案馆 | 23.1 | a：Blender 暗木档案馆建景 + GLB + 侧门滑入切境 + 竖屏 pose 与境三快捷栏；b：七时段分片烘焙 + Poster + 纯读档静图 | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 23.2 | 155 星群墙 `InstancedMesh` + 2D 拾取网格 + 候选列表 + 文字名单同步 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 23.3 | 目录柜 20 抽屉 + 12 / 8 卡片池 + 翻叠播报 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 23.4 | 解剖台挂入宿主账本 + `archive-store` 联动 + 155/155 深链回归 | `gpt-6.2-sol / high` | **Gate 23 停机** | `astra / high` |
| **卷七 Phase 24** 器物长廊 | 24.1 | 胡桃木玻璃展柜建模 + 玻璃材质（环境贴图反射 + 厚度色偏，禁用实时折射 pass） | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 24.2 | 展柜交互：一件主展品 + 相邻展签 + 快速档案；`status` 显示规则 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 24.3 | 横向建筑比例尺成长时间河：**按月**刻度与折叠（实测内容集中在 2026-07 至 2026-11，按年只有 1 个点），跨年处以年份分隔，未标日期单列，深链返回原节点 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 24.4 | 跨展区线索网（`refs` 图）：DOM 列表为主、CSS 细线装饰 + 「随手逛一圈」5 站导览（自 21.4 移入） | `gpt-6.2-sol / medium` | **Gate 24 停机** | `sol / high` |
| **卷八 Phase 25** 光影天气季节 | 25.1 | 天气状态机 + 晴 / 细雨：窗面折射与水波焦散（电影档）、2D 遮罩（轻盈档） | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 25.2 | 季节：秋叶 / 静雪粒子（GPU 实例，0 个逐粒子 JS） | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 25.3 | Selective Bloom + 胶片颗粒（仅电影档）+ 微光标统一 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 25.4 | 生成式微艺术（藏书票、邮戳、云影叶影相位）+ 三档回退逐项核对 | `gpt-6.2-sol / high` | **Gate 25 停机** | `astra / high` |
| **卷九 Phase 26** 留笺箱、掌中手账、打印 | 26.1 | 明信片前端（纸 / 邮票 / 火漆 / 投递动画）+ 静态模式 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 26.2 | `worker.js` + 防刷 + 先审后显 + `postbox_moderate.py` + 5 分钟指南（不部署） | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 26.3 | 三境竖屏一致性回归 + 360 补测 + 手势阈值（各境竖屏 pose 与快捷栏已在 20.1a / 22.1a / 23.1a 交付） | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 26.4 | 瑞士杂志双视图收口 + `@media print` 画册折页 PDF | `gpt-6.2-sol / medium` | **Gate 26 停机** | `sol / high` |
| **卷十 Phase 27** 压测与封包 | 27.1 | 体积瘦身、分包再平衡、`site/dist ≤ 63.5 MB` | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 27.2 | 三境 30 轮 + 15 分钟停留 + 5 类故障注入（WebKit 自动 + 作者 iPhone 清单） | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 27.3 | WCAG 2.2 AA、键盘、读屏、旧深链、160 份、V15 / V17 / V18 三代对照 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 27.4 | V18 封包 + D 盘终态校验 + 发布候选（公网发布另行授权）+ 回滚预案（`v17-final` 标签可在 10 分钟内重新部署，步骤写入简报）+《上线后维护手册》（作者如何加内容、勾素材、跑 `pack:sync`，每步一张截图） | `gpt-6.2-sol / medium` | **Gate 27 终审停机** | `sol / high` |

A1 规则：20.x–24.x 每个界面阶段同时交付该界面的 `portrait` pose；20.1 / 22.1 / 23.1 默认按 §6.3 拆为 a / b 两段。每卷首阶段的模型由该卷启动提示词指定；Gate 返工阶段编号为 `<阶段号>-r1`、`-r2`，按「返工升档」列执行。

### 6.6 跨模型 ⏸️ 自动停顿模板（Codex 回复末尾原样输出）

```text
⏸️【模型切换停顿点 · 等待您手动切换】
- 刚完成并已推送：<阶段号> <短名>（分支 codex/v18-realms，提交 <SHA 前 7 位>，快照 V18_<阶段号>_<短名>）
- 本阶段机测：G1 <PASS/FAIL> · G2 <PASS/FAIL> · G3 <PASS/FAIL> · G4 <PASS/FAIL> · INV-01 160/160
- 下一段：<阶段号或同档连跑区间>（<内容一句话>）
- 请将 Codex 切换为：<目标模型> / <目标推理强度>
- 切换完成后回复「继续」，我从 <下一阶段号> 第 ① 段开始执行。
```

Gate 停机模板：

```text
🚩【Gate <NN> 停机 · 等待联合审定】
- 本卷完成：<阶段区间>，最后提交 <SHA>，里程碑快照 V18_Gate<NN>
- 简报：交付/V18_视觉验收/Gate<NN>/Gate<NN>_brief.md（含 metrics.json 汇总与原帧清单）
- 红线：G1–G5 <结果>；INV-01…08 <结果>；磁盘：site/dist <MB>，D 盘网站总量 <GB>
- 费用 ¥0；外发：无
- 机器项：`tools/v18_gate_check.py` 自动判定 <PASS/FAIL>（FAIL 项清单附后）
- 等待 Antigravity 美术审图结论（机器项 FAIL 时不送审，先返工）。通过后执行本卷滚动清理（§5.4）。
```

### 6.7 Gate 审定流程

1. **机器项（脚本，不耗 AI 额度）**：Codex 运行 `tools/v18_gate_check.py`，把 `metrics.json` 与本宪法全部阈值逐项比对，输出 PASS / FAIL 清单写入 Gate 简报。任一 FAIL → 不送审，按 §6.9 升级路线直接返工。
2. **美术项（Antigravity）**：机器项全 PASS 后，作者把 Gate 简报与原帧清单转给 Antigravity，只审画面（构图、色阶、材质、负面禁区），不复核数字；除核对参数外，必须判断美感并指出最弱的 3 处。**作者签认是最终判定**：美术 PASS 而作者否决时，按作者意见返工（2026-12-06 补充）。
3. **逻辑项（Claude，仅在升级时）**：返工涉及状态机、切境、数据结构，或 Codex 报 `CONSTITUTION-CONFLICT` 时，作者把相关条款 + 一页简报 + `metrics.json` 交给 Claude 出逻辑返工单或修宪稿。
4. 结论二选一：**PASS** → 一页结论 + 下一卷启动提示词 + 清理授权提示；**REWORK** → 《Gate NN 返工单》，每条精确到文件、参数值、像素坐标，指定 `-r1` 阶段与升档模型。
5. 作者签认后 Codex 才执行滚动清理与下一卷。

### 6.8 全局负面禁区（所有阶段默认生效）

霓虹灯阵、赛博隧道、循环跑马灯、强制陀螺仪、全屏重滤镜、装饰性逐字抖动、滚动劫持、无限滚动；全屏纯色平涂背景、圆形硬边聚光、纸面 roughness < 0.6 的塑料感、文字烘进贴图（展签、卡片、书脊文字一律 DOM 或 SDF 不烘）、大号姓名标题（名字只用小署名）；首访自动播放声音；运行时请求第三方 CDN；未经作者批准的 AI 生成文字上线；星点大小 / 亮度编码人物交流量；要求访客登录。

### 6.9 额度分配与升级路线（A1 新增）

升级顺序（逐级向上，前一级解决即停）：

| 级 | 处理者 | 触发条件 | 产出 |
|---|---|---|---|
| 1 | Codex 自修 | 任何机测 FAIL | 原地修正，最多 2 轮（§6.4 步 5） |
| 2 | Codex 升档 | 2 轮仍 FAIL | 按 §6.5「返工升档」列切换模型重做 `-r1` |
| 3a | Antigravity | 美术项不合格（构图、色阶、材质、禁区） | 美术返工单：精确到文件、参数值、像素坐标 |
| 3b | Claude | 逻辑项失败（状态机、切境、数据、预算口径）或 `CONSTITUTION-CONFLICT` | 逻辑返工单或修宪稿 |
| 4 | 作者 | 需要修宪、放宽红线、外发授权 | 会话中明确同意 |

省额度规矩：

- 交给 Claude 或 Antigravity 的材料只限「相关宪法条款号 + 一页简报 + `metrics.json` / 原帧清单」，不交整个仓库、不交完整日志。
- 机器可判的事项（路径存在、数值一致、预算达标、占位残留）一律由脚本判定，不请 AI 复核。
- 每卷规划书由 Claude 一次写完骨架，Antigravity 一次填完视觉占位；同一卷的往返修改合计不超过 2 轮，超过即由作者裁定。
- Codex 承担全部重复性工作：实现、截图、测量、简报汇总、doc-lint、推送。

核对脚本（18.1 交付，后续每卷复用）：

| 脚本 | 职责 | 退出码 |
|---|---|---|
| `tools/v18_doc_lint.py` | 扫描规划书 / 修宪稿：标注「现有」的路径必须存在于 `codex/v18-realms`；引用的宪法条款号必须存在；出现的红线数值必须与宪法逐字一致；不得残留 `【待美术】` | 0 通过；1 路径；2 条款号；3 数值；4 占位 |
| `tools/v18_gate_check.py` | 读取 `metrics.json`，按宪法阈值表逐项判定，输出 PASS / FAIL 清单（18.1 先建骨架，19.4 补齐 G1–G5 全部阈值） | 0 全 PASS；1 有 FAIL |

### 6.10 接力卡（A1 新增，三方 AI 每次回复必带）

三方 AI 不能直接对话，由作者传话。为使作者只需复制粘贴，Codex、Claude、Antigravity **每次回复的最后**都必须原样输出下面这张卡（§6.6 的停顿模板和 Gate 停机模板之后也要接上）：

```text
🔁【接力卡 · <阶段号或事项>】
- 刚完成：<一句话>
- 下一步找：<Codex / Claude / Antigravity / 作者本人>
- 模型与强度：<仅 Codex 需要，如 gpt-6.2-sol / high；其余写「不用切换」>
- 复制下面这段发给它：
  「<提示词，≤ 200 字。超过 200 字时，写成：读取 交付/V18_接力/<编号>.md 并执行>」
- 需要一起给它的文件：<路径清单；没有则写「无」>
- 你（作者）需要做的事：<无 / 批准 / 提供素材 / 实机测试 / 授权>
```

规则：
- 「下一步找谁」按 §6.2 分工与 §6.9 升级路线判定，不得自创流程。
- 长提示词由 Codex 写成 `交付/V18_接力/<阶段号>_<序号>.md` 并提交；Claude、Antigravity 产出的长提示词由作者存入同一目录，或请 Codex 代存。
- 接力卡内容同时写进进度看板（§6.11）的「下一步」栏。

### 6.11 进度看板（A1 新增）

- 文件：沿用仓库现有 `CONTINUE_HERE.json`，新增 `v18` 段；另生成人类可读版 `交付/V18_进度看板.md`。两者由 Codex 在每个小阶段第 ⑥ 段、每次 Gate 停机、每次返工后更新。
- 必含栏目：当前卷 / 阶段；最后提交 SHA；已过 Gate 与待审 Gate；红线现状（G1–G5、INV、磁盘）；未决问题与卡点；素材清单状态（§6.12）；最新一张接力卡全文。
- 三方 AI 开工第一步先读进度看板，再读被引用的宪法条款；看板与实际仓库不一致时以仓库为准，并在接力卡中报告。

### 6.12 素材清单与分工（A1 新增；2026-12-06 作者决定「不拍照、全部由 AI 代找」后定稿）

总原则：**AI 代找的素材一律如实标注来源，不得冒充作者本人拍摄、收藏或创作**；作者的工作只剩「勾选」和「改字」，不需要拍照。

| 栏目 | 做法 | 谁来做 | 作者只需 | 最晚就绪 |
|---|---|---|---|---|
| 看片台 `lighttable/` | 定位改为「我收藏的画」：从博物馆开放馆藏的公有领域作品中挑选（大都会艺术博物馆 Open Access、芝加哥艺术博物馆、荷兰国立博物馆等标注 CC0 的作品），按主题编成 3–4 组节目单，与七时段光线呼应；每件展签写作者、年代、馆藏与来源链接 | Antigravity 按主题挑候选（每组 ≥ 12 件），Codex 下载、压缩、登记 `license`（`kind: CC0-1.0`） | 每组从候选里勾 6–10 件 | 22.3 开工前 |
| 器物展柜 `artifacts/` | 只放作者真实做过的东西：本网站 V15 / V16 / V17 各代（由 Codex 从已有快照和回退预览自动截图）、GitHub 上的其他项目（如 `yituoli-play`、`filmsoc-`、`film-`，由 Codex 本地运行或读取 README 后截图）；`status` 按实际情况标「已交付 / 原型 / 尝试 / 设想」 | Codex 截图与建条目，Claude 起草 `role / note` | 审一遍说明文字 | 24.2 开工前 |
| 剪报票根墙 `ephemera/` | 不用照片：票根、剪报、便签的外观由原创纹样 + CC0 实拍纸张质感经 Blender 立体渲染生成（卷一 18.4-r1b）；文字内容是作者喜欢的书、电影、音乐、展览名单。名单初稿由 AI 从现有 12 篇故事和 30 个内容片段里提取提到过的作品；引文只用公有领域原文或作者自己的一句话短评 | Claude 提取名单初稿，Codex 生成 JSON | 删改名单，可随口补几条 | 22.4 开工前 |
| `/now` 活字日历 `now.json` | AI 根据最近的故事起草 3–6 条「在读 / 在做 / 在想」 | Claude 起草 | 改或确认 | 20.4 开工前 |
| 成长书架 `volumes/` 与内容扩写 | 卷四（Phase 21）开工前先做《内容地图》：把现有 12 篇故事、30 个内容片段、4 张自我介绍卡逐条分配到 11 个界面并标出缺口，同时确定「旅行」类片段归入哪个书格；再把一句话故事结合对应片段润色扩写成卷册页（每页注明出处 `refs`，只润色不新增事实，`aiAssisted: true`） | Claude 写内容地图与扩写稿，Codex 编排 | 确认目录，逐篇批准扩写 | 21.1 开工前 |
| 50 条常见问题（U-5） | AI 起草问题与一句话答案（方案乙） | Claude 起草 | 逐条勾选、改字 | 21.3 开工前 |
| 材质贴图（纸、布、木、黄铜） | 优先用 CC0 实拍质感（ambientCG、Poly Haven）；程序化只作补充（2026-12-06） | Antigravity 挑选，Codex 下载登记 | 无 | 20.1 开工前 |
| 环境光 HDRI、植物与静物造型参考 | CC0 素材库 | Antigravity 挑选，Codex 下载登记 | 无 | 20.1 / 22.1 / 23.1 开工前 |
| 环境声与音效（雨声、翻页、木匣） | CC0 素材库 | Codex 搜索下载，Antigravity 试听把关 | 无 | 25.1 开工前 |

规则：
- 只允许 CC0、公有领域、CC-BY-4.0 或程序化原创；Codex 下载后按 §3.2 `license` 结构登记来源与许可，并同步 `third-party-notices.txt`；文件全部放进 `site/public/`，运行时不请求任何第三方网址（§6.8）。
- 「我收藏的画」等栏目的引导语必须写明是「收藏 / 喜欢」，不得写成作者本人作品或拍摄。
- 候选清单由 Codex 写成 `交付/V18_素材候选/<栏目>.md`（缩略图 + 来源），作者在文件里勾选后由 Codex 执行；勾选这一步写进接力卡的「你需要做的事」。
- 到截止阶段作者仍未勾选时，Codex 按 Antigravity 推荐的默认选择先上，作者之后可随时替换。

---

## 第 7 章 · 已知未决项（各卷撰写时须给出处理）

| 编号 | 未决项 | 处理阶段 |
|---|---|---|
| U-1 | 浏览器不暴露驱动显存字节；只能报告应用侧零遗留 | 19.4 / 27.2 明确证据口径 |
| U-2 | iOS 实机 30 轮依赖作者手动执行；Windows 上无 Safari Web Inspector | 19.4 产出作者手动清单与 HUD |
| U-3 | KTX2 是否采用 | 19.2 评估，未证明净收益则不采用 |
| U-4 | ~~子集中文字体是否引入~~ 已定：引入（2026-12-06 作者要求「按界面区分，必须精美有质感」），见 §4.7 | 18.3b 实现字体子集（`pack:sync` 步 6）；19.3 接入首屏预加载与防跳动回退；各境 Style Frame 阶段由 Antigravity 定稿字号字重 |
| U-5 | 向导阈值 τ 与 τ_ans 需作者提供 50 条标注问句；同一批问句作为答案库的起草种子 | 21.3 开工前向作者索取 |
| U-6 | Cloudflare Worker 部署须作者逐次授权 | 26.2 只交付代码与指南 |
| U-9 | 现有内容偏薄（12 篇故事各一句话；30 个片段约 1 万字；时间集中在 2026-07 至 11）：按 §6.12 在卷四前做《内容地图》与扩写，并由 §1.8 内容下限兜底 | 卷四开工前 |
| U-10 | 节奏与时间表：按 Codex 实际周额度排期 | 18.1 开工时由作者与 Claude 定 |
| U-8 | ~~远端 AI（B′）方案~~ 已定：方案乙「作者审定答案库」（2026-12-06 作者选定），见 §4.2、§4.3 | 已关闭 |
| U-7 | 境二、境三新增内容（看片台、展柜、剪报）：作者已决定不拍照、由 AI 代找；按 §6.12「不冒充、标来源、作者只勾选」执行，仍不得用占位假内容 | 22.3 / 22.4 / 24.2 |

---

## 第 8 章 · 补充条款 S-1（A1 新增）

本章条款与正文同等效力；正文中标注「S-1.x」处即为落地位置。

| 编号 | 内容 | 落地条款 |
|---|---|---|
| S-1.1 | **受保护文件守卫改用 git blob 比对**。18.1 先提交 `.gitattributes`：`site/src/content.json -text`、`site/src/content-pieces.json -text`、`site/src/public-content.json -text`、`site/src/scene/a31-public-ties.json -text`、`site/public/people/** -text`，防止 Windows 换行转换让 INV-01 误判；基准 `tools/protected-160.blobs` 由 `git ls-tree -r v15-baseline` 生成；守卫用 Node 实现，构建不依赖 Python | INV-01、§3.1、§3.4 步 1、§6.4 步 3 |
| S-1.2 | **pack:sync 可执行性**：脚本位于 `site/scripts/`；`--check` 发现产物过期时退出码 7；`site/public/packs/` 提交进 git；`third-party-notices.txt` 的 V18 段属于允许写入范围 | §3.1、§3.4 |
| S-1.3 | **界面数据完整性**：新增 `pack-manifest.schema.json`；`artifact` 增加 `links`、`materials`；`ephemera.date` 至少精确到月 | §3.3、§3.4 |
| S-1.4 | **检索索引隐私白名单**：故事类只收 `public-content.json` 中出现的 ID；每条正文须为 V17 已公开字符串的子串 | §3.4 步 7、§4.3 |
| S-1.5 | **回焦不破坏滚动**：`scrollRestoration = 'manual'`；先 `scrollTo` 再 `focus({ preventScroll: true })` | §1.7 第 1 条（守护 INV-03） |
| S-1.6 | **治理**：修宪与 10 卷由作者指定主笔起草，作者同意后生效，Codex 脚本核对并原样推送；三方角色与升级路线；「外发」范围界定 | §0.2、INV-06、§6.1、§6.2、§6.7、§6.9 |
| S-1.7 | **防止单阶段跑崩**：单阶段新建 ≤ 8 / 改动 ≤ 6 个文件，超出拆 a / b；Blender 烘焙按「境 × 时段」分片、可断点续跑、单片 ≤ 20 分钟 | §2.6、§6.3、§6.5 |

---

## 修订记录

| 日期 | 提交 | 条款 | 说明 |
|---|---|---|---|
| 2026-12-05 | 本次提交 | 全文 | 首版 |
| 2026-12-06 | `9d164bf` | §0.2、INV-01、INV-06、§1.2、§1.4、§1.6、§1.7、§1.8、§2.1、§2.2、§2.4、§2.5、§2.6、§2.7、§2.8、§2.9、§3.1、§3.3、§3.4、§4.1、§4.3、§0.4、§4.4、§4.6、§4.7、§5.3、§5.4、§6.1、§6.2、§6.3、§6.4、§6.5、§6.6、§6.7、§6.9、§6.10、§6.11、§6.12、§7、第 8 章 | 修订 A1：采纳《严格审查 v1》P0-01～P0-11、P0-13～P0-16 与补充条款 S-1（P1-01、P1-12、P1-13、P1-14、P1-16、P1-17、P1-18、P1-19）；P0-12 按作者选定的方案乙「作者审定答案库」处理（删除云端双模口与 `guide.config.json`，新增 `answers.schema.json`），U-8 关闭；三方 AI 分工（Codex 施工质检 / Claude 总设计 / Antigravity 美术），新增 §6.9 额度与升级路线、`v18_doc_lint.py`、`v18_gate_check.py`，停用 Gemini 网页版；新增 §6.10 接力卡、§6.11 进度看板、§6.12 素材清单（作者不拍照，全部 AI 代找并如实标来源；看片台改为公有领域收藏画，`lighttable.year` 下限改 1000）；iPhone 实机测试提前到 Gate 19；按 `a11b026` 实际代码核对后修正：别名编号按交流量排序（§4.1 改用哈希序）、目录柜按每抽屉 ≤ 9 人切分、首屏外壳排除 motion 且关键 CSS 上限改 45 kB、dist 分账 V17 23 MB / packs 21 MB、补齐 V17 无斜杠旧深链；新增 §1.8 内容下限与空态、§2.8 真实网络与分享、§2.9 设备与浏览器、§4.6 英文题注（`base.titleEn`）；时间河改按月；27.4 增回滚预案与维护手册；内容地图与扩写定于卷四前（U-9）；新增 §4.7 字体系统（5 个 OFL 字族按界面搭配、自托管分片、首屏 ≤ 60 kB、`site/public/fonts/` ≤ 4.5 MB，新增依赖 `subset-font`），U-4 关闭；packs 调为 17 MB、纯读档静图 1.0 MB |
| 2026-12-06 | `9d164bf` | §3.1、§3.4、§5.3、§6.3、§6.5、§7 | 写卷一时核出的 6 条勘误（不放宽任何红线）：18.2 行改为 10 份 Schema；18.3 行补齐步 5–10 与字体子集；U-4 明确 18.3b 做字体子集、19.3 做首屏接入；S-1.7 明确生成物不计入文件数；§5.3 补单位口径；§3.1 / §3.4 补每个包的详情数据 `data/<id>.v1.json`；18.1 行补阈值表与看板脚本 |
| 2026-12-06 | 待推送 | §1.4 | `v18_doc_lint.py` 在 18.1b 查出：问路组件路径缺 `site/src/` 前缀，补全为 `site/src/scene/a34-lookup.jsx`（只改路径写法，不改任何规定） |
| 2026-12-06 | 待推送 | §5.3 | 18.3b 预检发现各段临时快照会让增量在 Gate 前暂时超限；补「判定时点」：增量上限在每个 Gate 按 §5.4 清理后口径判定，并在终态判定，数值不变 |
| 2026-12-06 | 待推送 | §5.1 | 18.4 实测整机 C 盘剩余差值受其他应用写盘干扰（三轮读数见卷一勘误记录），无法归因；改为量本项目缓存目录的单向增长并断言环境变量指向 D 盘，整机差值只报告，50 MB 上限不变 |
| 2026-12-06 | 待推送 | §4.2、§4.7、§6.7、§6.12 | 作者否决 Gate 18 首轮美术 PASS（样张没有美感）：上站版画改用公有领域馆藏、纸布改用 CC0 实拍质感、票证改用 Blender 立体渲染；字体可在 OFL 候选中由作者按对比样张替换；美术项须判断美感，作者签认为最终判定。红线数值不变 |
| 2026-12-06 | 待推送 | §4.8（新增） | 作者要求「色彩不定死，按不同页面与场景搭配」：新增色谱库与界面默认搭配；增加或调整配色只需作者在会话中同意，不需修宪 |
| 2026-12-06 | 待推送 | §4.7 | 作者选定字体丙套 + Fraunces：标题得意黑、正文思源宋体、界面朱雀仿宋、手写霞鹜文楷、英文 Fraunces、编号 IBM Plex Mono；字族上限由 5 改为 6（第 6 个只收拉丁字母与数字），同屏 ≤ 3 与体积上限不变 |
| 2026-12-06 | 待推送 | §6.2 | 作者决定 Claude 多做前端审美：新增原型与审美复核职责、每卷最多 2 轮、额度紧时只看截图；新增《V18 审美与决策备忘》为各方开工必读；作者可随时调整分工 |
| 2026-12-06 | 待推送 | §1.6、§5.3、§6.4、§6.5 | 随卷二批准：宿主持有当前配色；`site/dist` 新增 `public/v18/curated/` 一栏 3.5 MB、总上限 60 → 63.5 MB（作者选方案丙：卷一素材已占 3.47 MB，原 `public/v18/` 8 MB 余量装不下三境）；§6.5 新增 19.0 行，19.3 临时 Poster 改用卷一素材的临时书房角落并加作者看样 |
| 2026-12-06 | 待推送 | §6.13、S-2 | 修订 A2：新增 Orca 编排模式（协调者 Codex，施工工人 Codex，Claude 工人做审美复核、原型与经作者同意的逻辑返工，Antigravity 不进 Orca）；按 Codex 只读核查校正设置与命令；⏸️ 自动切模型；8 类停机条件；自卷二试点，卷一不切换；不改任何红线与审定权 |
