> **【已被取代】** 本文件为首版总宪法，已被修订 A1（`V18_总控与双AI自动化协作总宪法_A1.md`，合并全文）取代；现行条款见 `V18_资料/宪法核心.md` 与 A1 全文。以下正文原样保全。

# 《立体手记》V18 总控与双 AI 自动化协作总宪法

> **效力**：V18 全部 10 卷（Phase 18–27，40 个小阶段，10 道 Gate）的唯一上位文件。各卷正文、Codex 每小阶段实现、Antigravity 与 Gemini 的审查，凡与本宪法冲突，以本宪法为准；本宪法与 `AGENTS.md` 冲突，以 `AGENTS.md` 为准。
> **撰写基线**：`origin/antigravity/redesign` `a7666f5`；`origin/codex/v17-immersion` `a11b026`；`origin/main` `b8e52a9`（V16 合并，PR #1）；标签 `v15-baseline` → `432aeebc`、`v16.0.0`。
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

- 只有 Antigravity 可改本文件，且须作者在会话中明确同意；每次修订在文末「修订记录」追加一行：日期、提交 SHA、改动条款号、理由。
- Codex 发现红线不可达时，不得自行放宽数值；在阶段回执写 `CONSTITUTION-CONFLICT: <条款号> <实测值> <建议值>` 并停机。

### 0.3 不变量（任一违反 = 该阶段直接判 FAIL，不进入视觉评审）

| 编号 | 不变量 | 检验方式 |
|---|---|---|
| INV-01 | 160 份受保护文件与 `v15-baseline`（`432aeebc`）逐字节一致：`site/src/content.json`、`site/src/content-pieces.json`、`site/src/public-content.json`、`site/src/scene/a31-public-ties.json`、`site/public/people/`（155 份 `人物NNN.json` + `index.json`）| `tools/v18_protected_guard.py`（新建）比对 `tools/protected-160.sha256`（新建，由 `git archive v15-baseline` 生成，一次生成后只读）|
| INV-02 | 旧深链全部可达且语义不变（第 1.4 节表） | `tools/v18_route_audit.py`（新建，扩展现有 `tools/site_audit_routes.py`）|
| INV-03 | P110 阅读返回滚动 `126→126`（±0 px）、P105 返回焦点落回原入口 | 同上，沿用 V17 Gate E 断言 |
| INV-04 | 首访静音；任何音频仅在访客点击「开启声音」后播放（现有 `site/src/audio/SoundControl.jsx`、`site/src/audio/site-audio.js`） | 首访 10 s 内 `AudioContext.state !== 'running'` 且无 `<audio>` 播放事件 |
| INV-05 | 图谱保留文字列表；WebGL 不可用、媒体失败、`webglcontextlost` 时有完整 DOM 路径；`<noscript>` 指向 `./stories.html`（现有 `site/public/stories.html`） | 故障注入 5 类（第 2.7 节）|
| INV-06 | 额外费用 ¥0；不向第三方服务上传；不做公网发布，除非作者在会话中逐次明确授权 | 阶段回执「费用 / 外发」两栏必填 |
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

依赖锁定（现有 `site/package.json`）：`three 0.187.0`、`react / react-dom 19.3.1`、`motion 14.9.1`、`vite 8.3.5`、`meshoptimizer 0.22.0`。V18 新增依赖仅允许：`ajv`（schema 校验）、`sharp`（`pack:sync` 图像管线），均为 devDependencies；其余新增须修宪。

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
| I-04 | 宏观关系星群墙 | archive | `#/archive`、`#/archive/wall` | `wall-list`（155 条文字名单） | `site/src/realms/archive/star-wall.mjs`（新建） | `public/people/index.json`（只读） | 155 人文字名单（按别名序） |
| I-05 | 图书馆实木卡片目录柜 | archive | `#/archive/catalog/year/<yyyy>`、`#/archive/catalog/label/<label>` | `catalog-drawers` | `site/src/realms/archive/catalog.mjs`（新建） | 同上 | 抽屉 = `<details>` 分组列表 |
| I-06 | 单人亚麻悬链解剖台 & 档案夹 | archive | `#/people/<alias>`（沿用） | `dossier` | 现有 `scene/map-scene.js`、`scene/a32-tie-board.mjs` | `scene/RelationshipMap.jsx`、`scene/a31-map-from-ties.mjs`、`scene/a32-tie-controls.jsx` | 现有档案夹 DOM |
| I-07 | 胡桃木玻璃器物展柜 | archive | `#/vitrine`、`#/vitrine/<art-id>` | `vitrine-list` | `site/src/realms/archive/vitrine.mjs`（新建） | — | 作品目录双栏 |
| I-08 | 发光看片台图集 | conservatory | `#/lighttable`、`#/lighttable/<lt-id>` | `lighttable-program`（节目单） | `site/src/realms/conservatory/lighttable.mjs`（新建） | `SlotImage.jsx` | 节目单 + 原图 |
| I-09a | 灵感剪报票根墙 | conservatory | `#/ephemera` | `ephemera-list` | `site/src/realms/conservatory/ephemera-wall.mjs`（新建） | — | 按月分组列表 |
| I-09b | 横向建筑比例尺成长时间河 + 跨展区线索网 | archive | `#/timeline`、`#/timeline/<yyyy>` | `timeline-years` | `site/src/realms/archive/timeline.mjs`（新建） | — | 按年折叠列表 |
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
| `#/?ask=1`、`?ask=1` | I-01 + 打开问路（现有 `scene/a34-lookup.jsx`）；V18 中由 AI 向导接管（第 4.3 节） | 向导面板获得焦点 |
| `#fragments` | I-11 散页视图（`mode='scattered'`） | 不进入任何 3D 境 |
| `#story=<Pnnn>` | I-02 | 从当前境进入阅读；无当前境（直开）则以境一 Poster 为底 |
| `#spaces` | I-03 `#/shelf` | 书架总览 |
| `#space=<中文名或 id>` | I-03 `#/shelf/bay/<id>` | 对应书格抽出 |
| `#space=together`、`#space=一起走过` | I-03 书格 `together` | 书格内提供「去档案馆」按钮 → I-04 |
| `#people` | I-04 `#/archive/wall` | 境三星群墙 + 文字名单 |
| `#/people/<alias>` | I-06 | 直开时先装境三，再开档案夹；返回落 I-04 并高亮该星 |
| `#/content`、`#/content/<id>` | I-11 目录 / 单篇 | 沿用 `ContentLayer.jsx` |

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

宿主位于 `site/src/realms/host/realm-host.mjs`（新建），持有唯一 `<canvas>`、唯一 `WebGLRenderer`、调度器、时段与导航状态；React 层只通过 `host.request(intent)` 发意图。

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
| FREEZE（捕获定格：长边 ≤ 1024 px，`toBlob` WebP 0.82） | ≤ 60 ms | ≤ 90 ms | 同左 |
| RELEASE + FETCH + MOUNT 总耗时（参考机，缓存未命中） | ≤ 1800 ms | ≤ 2500 ms | 同左 |
| 等待指示（>400 ms 才显示：覆盖层底边 1 px 亚麻线从左至右生长，无百分比数字） | 400 ms 后出现 | 同左 | 静态文字「正在走过去…」 |
| REVEAL（覆盖层淡出） | 160 ms（允许 120–200） | 160 ms | 0 ms |
| 超时判 FAILED | 8000 ms | 10000 ms | 同左 |

串行化：同一时刻只允许 1 个 GPU 交接；新意图到达时以 `generation` 计数作废旧意图的下载与挂载，只交付最后一次意图；覆盖层保持到接替画面就绪。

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

1. 浏览器后退恢复 `hash`、`scrollY`（±0 px）、`focusKey`；回焦在 REVEAL 结束后的下一帧执行（`requestAnimationFrame` 1 次）。
2. 镜头回到 `from.pose`；`reduced-motion` 下直接置位，不补间。
3. 抽屉窗口（I-05）恢复 `window.first` 与 `size`。
4. P110：从 I-02 返回，`scrollY` 126→126；P105：返回后 `document.activeElement` 为 P105 原入口。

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
| 应用外壳 JS（React + 路由 + DOM 入口，**不含 three**） | 120 kB |
| 关键 CSS 外链 | 25 kB |
| Poster WebP（当前时段 × 当前视口档：`1440w` / `780w`） | **140 kB** |
| 境一核心包（`vendor-three-core` + `vendor-three-webgl` + meshopt 解码器 + 境一 GLB + 境一贴图） | 1.35 MB |
| 字体 | 0（系统字体栈；如修宪引入子集字体，从境一核心包中扣减） |
| **合计** | **≤ 1.8 MB** |

规则：

- 0–300 ms：`index.html` 内联 `gallery-clock` 脚本（现有 Vite 插件 `gallery-first-paint`）写入时段底色；静态 `<nav data-focus-key="study-objects">` 写在 `index.html` 里，React 挂载后接管同一节点（不重建、不闪烁）。
- 300–1200 ms：`import()` 境一核心包；境二、境三、看片台、天气 Shader、后处理、音频、AI 向导检索索引全部独立 chunk，按意图加载。
- 预取：仅在 `LIVE_IDLE` 持续 ≥ 3 s、`navigator.connection.saveData !== true`、`effectiveType` 为 `4g` 时，`<link rel="prefetch">` 预取访客当前视线方向的相邻一境的**压缩字节**（不解码、不上传 GPU）。
- 构建检查：入口 chunk 的静态 import 图中不得出现 `vendor-three-*`（读 Vite manifest 判定）。

### 2.2 闸门 G2 · 单 `WebGLRenderer` + 切境定格 + 旧境 100% 释放

所有权：

- 宿主持有唯一 canvas、Renderer、调度器；切境复用 Renderer；只有整站卸载（不会发生于正常浏览）才 `renderer.dispose()`。
- 每个境实现 `RealmModule { mount(bytes, pose, signal) → Realm }`，`Realm { root, draw(dt), stop(), dispose(), focusKey }`。
- 每个境独占一个 `ResourceLedger`；共享资源（三境共用的纸纹 / 布纹法线、噪声贴图）由宿主的 `SharedLedger` 引用计数，最后一个使用者离开时释放。
- `preserveDrawingBuffer` 保持 `false`；定格在旧境最后一帧 `render()` 后同一任务内调用 `canvas.toBlob`。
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

// realm-host.mjs —— 串行切境
let active = null;             // 当前 Realm
let generation = 0;
const queue = createSerialQueue();   // 同一时刻 1 个 GPU 交接

export function request(intent) {
  const job = { gen: ++generation, signal: abortPrevious() };
  job.check = () => { if (job.gen !== generation) throw new Superseded(); };
  return queue.run(() => handoff(intent, job));
}

async function handoff(intent, job) {
  let candidate = null;
  try {
    if (active) await active.approach?.(intent.via, job.signal);          // 左窗推镜 / 侧门滑入
    const still = await captureFrameOrPoster(active, intent, { maxEdge: 1024 });
    await cover.show(still);                                            // 解码并可见后才继续
    job.check();
    releaseActive();                                                    // stop → scene 脱离 → ledger.drain → active = null
    renderer.renderLists.dispose();
    const bytes = await assetBytes.read(intent.realm, job.signal);      // 只读字节，可并行有上限
    job.check();
    candidate = await realmModules[intent.realm].mount(bytes, intent.pose, job.signal); // 解码 / 上传 / 编译在此之后
    job.check();
    await host.compileAndDrawFirstFrame(candidate);                     // renderer.compileAsync + 1 帧
    active = candidate; candidate = null;
    await cover.fadeOut(prefersReducedMotion() ? 0 : 160, job.signal);
    job.check();
    restoreFocus(intent.focusKey);
  } catch (err) {
    candidate?.dispose();
    if (!(err instanceof Superseded)) {
      releaseActive(); cover.clear(); openDomRoute(intent);             // FAILED → READ_ONLY
      markGpuInitIncomplete(false);
    }
  }
}

function releaseActive() {
  if (!active) return;
  active.stop();
  scene.remove(active.root);
  active.dispose();            // 内部调用 ledger.drain()
  active = null;
}
```

释放验收（每次切境后 2 帧内读取，`?debug=1` 时通过 `window.__v18Debug` 暴露）：

| 计数 | 要求 |
|---|---|
| 旧境 `ledger.counts()` 所有 kind | = 0 |
| `renderer.info.memory.geometries` / `.textures` | 回到「同境同档首次进入后」基线，差值 = 0 |
| `renderer.info.programs.length` | ≤ 基线 + 该境着色器变体数（缓存允许，不得逐轮增长） |
| 存活 `ImageBitmap` / ObjectURL（宿主计数器） | 仅当前境 + 1 张定格；定格在 REVEAL 后 `close()` / `revoke` 归 0 |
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

运行时降档：滚动窗口 120 个活动帧，帧时间 P95 > 33.3 ms 连续 2 个窗口 → 降一级（`cinema → light → lite → read`）；同一会话不自动升档；访客可在现有 `site/src/lighting/LightingControl.jsx` 内新增的「画质」三选一中手动设定，写入 `v18:tier:1`。

三档定义（`lite` 为轻盈档的移动保守子档，不算第四档）：

| 项 | 电影档 `cinema` | 轻盈档 `light` | 轻盈保守子档 `lite` | 瑞士杂志纯读档 `read` |
|---|---|---|---|---|
| WebGL | 是 | 是 | 是 | **否（0 上下文）** |
| DPR 上限 | 2.0 | 1.5 | 1.0 | — |
| 绘制缓冲上限 | 5.2 MP | 2.9 MP | 0.5 MP | — |
| 实时阴影 | 2048² PCFSoft，1 盏 | 1024² PCF，1 盏 | 无（烘焙阴影） | — |
| 雨滴折射 / 水波焦散 | GLSL 实时 | 2D 遮罩序列 | 静态雨痕贴图 | 静态图 |
| Selective Bloom / 胶片颗粒 | 是 / Shader | 否 / CSS 叠层 | 否 / 否 | 否 |
| 植物风场 | 全叶丛 | 叶丛分组低频 | 静态叶影 | 静态图 |
| 小鸟 / 小猫动作 | 全部 | 全部 | 只保留点按触发动作 | DOM 插图 |
| 后处理 MSAA | 4× | 关（FXAA 1 pass） | 关 | — |
| 画面 | 实时三境 | 实时三境 | 实时三境 | 烘焙高清静图 + 瑞士网格排版（I-11 `#/magazine`） |

### 2.5 单境显存 / 几何 / 提交预算表（硬上限）

纹理显存估算公式：RGBA8 `w × h × 4 × 1.333`（含 mip 链）；压缩格式按设备实际 GPU 格式字节计，回退 RGBA8 时按 RGBA8 重算。例：1024² RGBA8 含 mip ≈ 5.33 MiB；1024×576 定格解码 ≈ 2.25 MiB。

| 项（单境，峰值） | 桌面 `cinema` | 桌面 `light` | 移动 `light` | 移动 `lite` |
|---|---:|---:|---:|---:|
| 三角面 | **≤ 80k** | ≤ 60k | **≤ 35k** | ≤ 25k |
| Draw Call（主色彩 pass + 阴影 pass 合计） | **≤ 45** | ≤ 35 | **≤ 25** | ≤ 20 |
| 纹理显存 | **≤ 64 MiB** | ≤ 48 MiB | **≤ 24 MiB** | ≤ 16 MiB |
| GPU 常驻估算（纹理 + 顶点 / 索引 + 深度 + 阴影 + 渲染目标） | ≤ 96 MiB | ≤ 72 MiB | ≤ 32 MiB | ≤ 24 MiB |
| 切境交接峰值（旧境释放后新境 + 1 张定格 + 共享资源） | ≤ 128 MiB | ≤ 96 MiB | ≤ 48 MiB | ≤ 36 MiB |
| 单张色图上限 | 2048²（每境 ≤ 4 张），其余 1024² | 2048²（每境 ≤ 2 张） | 1024² | 1024² |
| 着色器程序数 | ≤ 24 | ≤ 18 | ≤ 14 | ≤ 12 |
| 境核心包线上字节（不含共享 vendor） | ≤ 2.4 MB | 同左 | ≤ 1.4 MB（移动专用贴图集） | 同左 |

155 人与卡片专门约束（境三）：星点 1 个 `InstancedMesh`（capacity 155）= 主色彩 pass 1 次提交；卡片池 1 个 `InstancedMesh`（capacity 12，移动 `count ≤ 8`）= 1 次提交；抽屉面板与拉手各 1 个 `InstancedMesh`。

贴图格式决策：默认 WebP + 运行时 mipmap；KTX2（Basis）仅作为 19.2 阶段评估项——须证明「transcoder wasm 字节 + 转码耗时」小于其节省的显存与传输，且 transcoder 不进入首屏包，否则不采用。

### 2.6 闸门 G5 · 离线 Cycles AO 烘焙，实时只驱动动态件

- 静态件（墙、地、柜体、书架框、窗框、固定静物）的 AO、间接光、接触阴影全部在 Blender Cycles 离线烘焙到 lightmap（第二 UV），七时段各一套 `lightmap_<period>.webp`；运行时按时段 20 分钟混合两套（单 uniform）。
- 实时灯仅：1 盏主方向光（窗光，投影）+ 1 盏台灯聚光（夜间，`penumbra ≥ 0.6`）+ 环境 hemisphere；其余灯光不得实时。
- 实时投影的对象仅限动态件：翻开的书页、抽出的抽屉、拾起的胶片、小鸟、小猫、明信片。
- 烘焙脚本放 `tools/blender/v18_*.py`（新建），沿用现有 `tools/blender/v17_pbr_materials.py` 的材质库，输出 `site/public/v18/<realm>/`（新建目录）。

### 2.7 iOS Safari 30 轮压测红线与故障注入

| 项 | 要求 |
|---|---|
| 设备 | ① Windows 上 Playwright WebKit（Codex 自动）；② 作者实机 iPhone（至少一部最旧受支持机型）由作者按清单手动执行，开 `?debug=hud` 屏显计数 |
| 路线 | 书房 → 花房 → 档案馆 → 书房 = 1 轮，共 30 轮；交替 15:30 / 21:30、横竖屏、前后台各 5 次、快速连点打断 10 次；之后 15 分钟停留 |
| 上下文 | 1 个 WebGL 上下文、1 个活跃场景、1 张定格；`lite` DPR 1.0、绘制缓冲 ≤ 0.5 MP；首版禁用双场景 FBO、全屏景深、MSAA 后处理 |
| 尺寸变化 | `resize` 等待布局稳定 150 ms 后才重分配缓冲；地址栏收放期间不逐帧重分配 |
| 结果 | 0 次 `webglcontextlost`、0 次页面重载；每轮结束旧境账本 0、位图 0、定格 URL 0；同境同档回到首次进入基线；移动活动帧 P95 ≤ 33 ms |
| 失败保护 | `webglcontextlost` → 停渲染、切当前时段静帧 + DOM（`CONTEXT_LOST → READ_ONLY`）；系统恢复后只在访客点「重试 3D」时重建；GPU 初始化开始写 `sessionStorage['v18:gpu-init-pending']='1'`，首帧成功后删除 |
| 证据边界 | 浏览器不暴露驱动显存字节；报告只声明「应用侧零遗留 + 观测趋势」，不得写「显存已测」 |

故障注入 5 类（每 Gate 必跑）：WebGL 不可用（`?nowebgl=1` 拦截 `getContext`）；`WEBGL_lose_context.loseContext()`；GLB / 贴图 404；音频 404；`pack:sync` 产物缺失（`manifest.v1.json` 404）。每类都必须落到可读、可操作、可返回的 DOM 路径。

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
  guide.config.json                 ← AI 向导远端开关（默认关闭）
  postbox.config.json               ← 留笺箱模式（默认 static）
  _drafts/                          ← 草稿与 AI 辅助稿，pack:sync 一律跳过
site/public/packs/                  ← 生成物（只由 pack:sync 写入，可整目录删除重建）
  manifest.v1.json
  search-index.v1.json
  img/<id>/<name>-480.webp | -960.webp | -1600.webp
  media/<id>/<name>.(mp4|webm|vtt)
tools/pack_sync.mjs                 ← 新建；npm 脚本 "pack:sync": "node ../tools/pack_sync.mjs"
tools/pack-schemas/*.schema.json    ← 新建；下列 Schema 原文
```

与受保护数据的解耦：

- `pack:sync` 只读 `site/content-packs/**` 与受保护文件（用于引用校验），只写 `site/public/packs/**`。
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
        "aiAssisted": { "type": "boolean" }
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
    "video": { "$ref": "urn:liti-shouji:v18:common#/$defs/video" }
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
          "year": { "type": "integer", "minimum": 1990, "maximum": 2100 },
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

`guide.config.json` / `postbox.config.json`：

```json
{ "schema": "v18/guide-config@1", "remote": { "enabled": false, "endpoint": "", "timeoutMs": 4000 } }
```

```json
{ "schema": "v18/postbox-config@1", "mode": "static", "endpoint": "", "mailto": "" }
```

`mode` 取值 `static | worker`；`endpoint` 须以 `https://` 开头；`mailto` 为空则静态模式不显示邮件按钮。

### 3.4 `pack:sync` 契约

命令：`npm run pack:sync`（写入）、`npm run pack:sync -- --check`（只校验不写，`prebuild` 自动执行）。

| 步 | 动作 | 失败退出码 |
|---|---|---|
| 1 | 受保护文件守卫：调用 `tools/v18_protected_guard.py`，160 份 SHA-256 与 `tools/protected-160.sha256` 比对 | 3 |
| 2 | Schema 校验（`ajv` 2020 模式，`allErrors`），跳过 `_drafts/` | 2 |
| 3 | 许可校验：每个 `image` / `video` 有 `license`；`CC-BY-4.0` 条目汇总写入 `site/public/third-party-notices.txt` 的 V18 段（幂等重写该段） | 4 |
| 4 | 引用校验：`refs.stories` ∈ `content.json` 故事 ID；`refs.people` ∈ `people/index.json` 别名；`refs.packs` ∈ 本次全部包 ID | 6 |
| 5 | 图像管线（`sharp`）：每张图输出 480 / 960 / 1600 宽 WebP（q=82，`effort 5`，去 EXIF/GPS）；1600 宽 ≤ 350 kB，超出则 q 逐级降至 70 仍超 → 失败；主色（5 簇 k-means，取面积最大簇，输出 `#rrggbb`）；16×16 LQIP WebP base64（≤ 600 B） | 5 |
| 6 | 视频：只复制，不转码；单文件 ≤ 25 MB；须带 `.vtt` | 5 |
| 7 | 生成 `manifest.v1.json`（键排序、无构建时间戳，同输入字节一致）与 `search-index.v1.json`（第 4.3 节）；gzip 后检索索引 ≤ 250 kB | 5 |
| 8 | 体积：`site/public/packs/` 总量 ≤ 30 MB（计入 `site/dist ≤ 60 MB`） | 5 |
| 9 | 输出回执：新增 / 更新 / 删除条目数、总字节、最大单图 | — |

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

---

## 第 4 章 · 155 人展厅、AIGC 双层、留笺箱、掌中手账

### 4.1 155 人核心展厅（I-04 / I-05 / I-06）

数据源：`site/public/people/index.json`（只读，`schema: people-index/1.0`，`count: 155`，字段 `alias / display / label / total / span / levels / major / top`）；单人详情 `site/public/people/人物NNN.json`（只读）。境三首次进入时只拉取 `index.json`，单人 JSON 在打开 I-06 时按需拉取。

编码禁令（防止暗示未授权的亲疏或排名）：星点大小、亮度、高度、距离中心远近**不得**映射 `total`、`levels`、`major`。全部星点同一几何、同一基色（黄铜 `#b08d57`）；仅选中、悬停、筛选命中三种状态改变实例颜色。

I-04 星群墙：

| 参数 | 值 |
|---|---|
| 布局 | 5 列 × 4 行 = 20 格；按别名数字升序，第 0–14 格各 8 人，第 15–19 格各 7 人（15×8 + 5×7 = 155） |
| 格内位置 | 以 `alias` 的 32 位 FNV-1a 哈希为种子，±0.18 格宽抖动；同一别名每次位置一致 |
| 星点几何 | 低多边形双锥 32 三角面；155 实例 = 4,960 三角面 |
| 材质 | 1 种不透明 `MeshStandardMaterial`（metalness 0.85 / roughness 0.38）；不投影、不参与额外深度 pass |
| 提交 | 主色彩 pass 1 次；选中光环 1 个独立网格 1 次 |
| 筛选 | 非命中实例颜色乘 0.35；命中保持 1.0 |
| 文字 | 只给选中的 1–2 人加 HTML 纸签；名单 DOM `wall-list` 始终存在（可隐藏视觉，不可移出可访问树） |
| 拾取 | CPU 端 2D 网格：桌面格 24 CSS px、触屏 44 CSS px；22 px 内候选 > 1 → 弹出 DOM 候选列表（≤ 6 项）；用 `instanceId → alias` 映射表，筛选后映射保持一致 |
| 更新 | 仅在选中 / 筛选改变时写 `instanceColor` 并 `needsUpdate = true`；移动实例后重算包围球 |

I-05 目录柜：

| 参数 | 值 |
|---|---|
| 分组方式 | `year`（`span` 起始年）或 `label`（分类名）二选一，访客在柜顶切换 |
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

境三 Draw Call 记账（桌面 `cinema` ≤ 45）：烘焙壳体 ≤ 14、星点 1、光环 1、抽屉 1、拉手 1、卡片 1、展柜（I-07）≤ 10、时间河（I-09b）≤ 6、阴影 pass ≤ 8、余量 ≥ 2。

### 4.2 AIGC 双层架构（¥0）

| 层 | 运行位置 | 内容 | 产物 / 接口 | 约束 |
|---|---|---|---|---|
| A · 离线生成 | 作者电脑（Codex 执行） | 程序化现代主义版画配图、纸纹 / 布纹法线、藏书票纹样库、邮戳模板 | `tools/aigc/gen_prints.py`、`gen_paper_normals.py`、`gen_exlibris.py`、`gen_postmarks.py`（新建）→ `site/public/v18/aigc/` | 每次生成写 `tools/aigc/seeds.json`：种子、参数、脚本 git SHA、输出 SHA-256；许可 `procedural-original` |
| A′ · 离线文字辅助（可选） | 作者电脑本地模型或免费额度 | 导语草稿、跨展区标签建议 | `tools/aigc/draft_meta.py`（新建）→ 只写 `site/content-packs/_drafts/`，`aiAssisted: true`、`approved: false` | 作者手动改 `approved: true` 并移出 `_drafts/` 才会发布；仓库内不存任何 API 密钥 |
| B · 访客端 AI 工作室向导 | 浏览器 | 纯前端语义检索问答 + 镜头飞移指路 | `site/src/guide/`（新建） | 0 网络请求（远端关闭时）；只返回原文摘句，不生成句子 |
| B′ · 云端双模口 | 远端免费 LLM | 用检索结果组织一句话 | `GuideProvider` 接口 | 默认关闭；见 4.3 |
| C · 运行时生成式微艺术 | 浏览器 | 每次访问不同的藏书票纹样、邮戳编号、窗外云影 / 叶影相位 | `site/src/realms/shared/procedural.mjs`（新建） | 种子 = `hash(YYYYMMDD + sessionNonce)`（`mulberry32`）；单次生成 ≤ 3 ms；0 网络 |

### 4.3 AI 工作室向导契约

- 入口：境一发条折纸小鸟、境二工作室小猫、境三目录柜「问询卡」；三者打开同一个向导面板（DOM 对话框，`role="dialog"`），兼容旧入口 `#/?ask=1`。
- 检索索引 `search-index.v1.json`（`pack:sync` 生成，向导首次打开时才加载）：文档来源 = `content.json` 公开故事、`content-pieces.json`、`public-content.json`、`people/index.json`（仅 `alias / label / top / span`）、全部内容包。每文档字段：`{ id, kind, title, text(≤ 400 字), focusKey, route }`。
- 引擎：CJK 二元切分 + BM25（`k1=1.2, b=0.75`）+ 精确命中加权（故事 ID / 别名 / 标题完全匹配 ×3）+ 手写同义词表 `site/src/guide/synonyms.json`（≤ 300 条）；桌面 2,000 文档单次查询 ≤ 50 ms，移动 ≤ 120 ms。
- 输出：最多 3 张结果卡，每张 = 标题 + 原文摘句（逐字取自来源，≤ 60 字，高亮命中词）+「带我去」按钮。按钮调用 `host.request({ realm, pose: focusKey, route })`，镜头飞移后回焦到目标 DOM 入口。最高分低于阈值 τ（τ 在 21.3 阶段用 50 条作者标注问句标定，召回 ≥ 0.8 时的最大分界）→ 显示「没找到，换个说法，或看目录」+ 目录 / 搜索链接。
- 远端（B′）：仅当 `guide.config.json` `remote.enabled = true` 且访客在面板内点击「请远端帮我说成一句话」才调用；请求体只含问句 + 本地检索前 8 条摘句；返回须为 `{ answer, citations[] }` 且 `citations ⊆ 本次检索 ID`，否则丢弃并显示本地结果；超时 4 s 或 HTTP 429 → 本地结果。远端端点的开通属于向第三方服务发送访客输入，须作者另行明确授权（INV-06）。
- 纸签气泡（小鸟 / 小猫 / 植物）：被动提示每次访问最多 1 张；桌面细指针停留对象约 900 ms 才出现，移开即退；关闭、Esc、滚动、键入、镜头飞移、读层或抽屉打开时取消；同一物件关闭后本次访问不再出现；主动入口（「怎么看」按钮）始终可用；轻提示不夺焦；「去窗台休息」使该生物本次访问保持静止。
- 「随手逛一圈 →」导览：固定 5 站（I-01 → I-03 → I-08 → I-04 → I-07 → 回 I-01），每站停留由访客点「下一站」推进，不自动计时；任何时刻 Esc 退出并回到出发点焦点。

### 4.4 免登录明信片留笺箱双模契约（I-10）

禁止：任何形式要求访客登录（含 GitHub、邮箱验证码、第三方 OAuth）。

前端（`site/src/postbox/`，新建）：选纸色（6）→ 选邮票（6）→ 选火漆（4，含无）→ 写正文（4–280 字）与署名（1–24 字）→ 投递动画（明信片滑入木匣 600 ms；`reduced-motion` 直接切换）。

| 模式 | `static`（默认） | `worker`（作者授权后启用） |
|---|---|---|
| 投递 | 本地生成 1200×800 明信片 PNG 供下载 + 复制文字；`mailto` 非空时显示「用邮件寄出」 | `POST {endpoint}/v1/postcards` |
| 展示 | `postcards/approved.json`（`pack:sync` 打包） | `GET {endpoint}/v1/postcards/approved`（边缘缓存 300 s）；失败回落 `approved.json` |
| 审核 | 作者手动把收到的内容写入 `approved.json` | 先审后显：新投递一律 `pending`，作者审批后才出现在 approved 列表 |

Worker 接口（`tools/postbox-worker/worker.js`，新建；Cloudflare Workers 免费层 + 1 个 KV 命名空间 `POSTBOX`）：

| 接口 | 规则 |
|---|---|
| `POST /v1/postcards` | 请求体 ≤ 2 kB JSON：`{ paper, stamp, seal, body, signature, hp, elapsedMs }`；`hp`（隐藏蜜罐字段）必须为空；`elapsedMs ≥ 4000`；`Origin` 必须等于 `ALLOWED_ORIGIN`；正文 URL 数 ≤ 1；同一 IP 哈希 3 次 / 小时、10 次 / 天；全站 300 次 / 天；通过 → 写 `pending:<id>`，返回 `202 { id, status: "pending" }`；不回显内容 |
| `GET /v1/postcards/approved` | 返回与 `postcards.schema.json` 同构的 JSON |
| `POST /v1/admin/postcards/<id>/approve`、`/reject` | `Authorization: Bearer <ADMIN_TOKEN>`（Worker Secret）；作者用 `tools/postbox_moderate.py`（新建）或 curl 调用 |
| 隐私 | IP 只存 `SHA-256(ip + IP_SALT)`，计数键 TTL 2 天；不存 UA、不存原始 IP |
| 免费层核算 | KV 免费写入 1,000 次 / 天：每次投递 = 1 次内容写 + 2 次计数写 = 3 次 → 全站 300 次 / 天上限与之对齐 |

《5 分钟部署指南》（卷九 26.2 产出，宪法锁定步骤）：① 用邮箱注册 Cloudflare 免费账户；② Workers → 新建 → 粘贴 `worker.js`；③ 绑定 KV `POSTBOX`；④ 设置 Secrets `ADMIN_TOKEN`、`IP_SALT`、`ALLOWED_ORIGIN`；⑤ 把 Worker 地址填入 `site/content-packs/postbox.config.json` 并 `npm run pack:sync`。每步配截图位与预期结果。部署属于向第三方服务上传，执行前须作者明确授权（INV-06）。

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

C 盘零写入：Codex 每次会话开头执行 `tools/v18_env.ps1`（新建），设定 `npm_config_cache`、`PLAYWRIGHT_BROWSERS_PATH`、`TEMP`、`TMP`、Blender `--temp-dir` 指向上述 D 盘路径，并在回执中打印 C 盘剩余字节；会话前后 C 盘剩余差值 ≤ 50 MB，否则 FAIL。

### 5.2 前置条件（V18 开工前必须完成）

1. V17 公网验收通过（仓库已改 Public，Pages 返回 200，792 个生产文件散列匹配）。
2. 按《V18 前期准备 · 磁盘空间盘点与安全清理建议》第 ② 档清理 8.374 GB（30 个普通中间 ZIP + 旧阶段预览）；第 ① 档永久保留项不动；第 ③ 档逐项等待作者确认。
3. 清理回执：删除清单（路径、字节、SHA-256）、清理前后 C / D 剩余字节。

### 5.3 预算

| 项 | 上限 | 检测 |
|---|---|---|
| `site/dist` | ≤ 60 MB（其中 `public/packs` ≤ 30 MB） | 每阶段步骤 3 |
| D 盘网站总占用（`v17-immersion/` + `website-archives/`，含 `site/node_modules`） | 终态 ≤ 1.5 GB | `tools/v18_disk_budget.py`（新建）每 Gate 输出 |
| 同上不含 `node_modules` | 终态 ≤ 800 MB | 同上 |
| `website-cache/` | 不计入，可整目录重建 | — |

### 5.4 滚动清理规则

- 小阶段快照命名 `V18_<阶段号>_<短名>`（`python3 tools/version.py save V18_19.1_realm-host`）；预览目录 `回退预览/<阶段号>/`。
- Gate N 通过且作者签认后，Codex 执行：删除本卷各小阶段 ZIP 与 `回退预览/<阶段号>/`，保留 ① Gate N 里程碑 ZIP + JSON 回执；② Gate 简报引用的原帧（转 WebP q90 后归档到 `交付/V18_视觉验收/GateN/`）；③ 压测原始 JSON。删除前先校验保留项 SHA-256 与简报链接可打开。
- 每代永久保留 1 个终包 + 回执：V15（`v15-baseline`）、V16（`v16.0.0`）、V17（`版本快照/立体沉浸_V17.zip`，SHA-256 `ab528078fe0e01af131e08635d151fbffbe4d64dd48e2dd8c1546f15493edc4e`）、V18（卷十产出）。
- 终态超 1.5 GB 时，Codex 不自行删除第 ① 档内容，输出「超额清单 + 每项可节省字节 + 建议去向（离线归档 / 保留）」交作者决定。

---

## 第 6 章 · 10 卷 40 阶段总表、模型矩阵与协作协议

### 6.1 分支与所有权

| 分支 / 标签 | 所有者 | 内容 | 禁止 |
|---|---|---|---|
| `main`（`b8e52a9`）/ `v15-baseline`（`432aeebc`）/ `v16.0.0` | 作者 | 公开基线 | 任何 AI 直接写入；合并须作者授权 |
| `antigravity/redesign` | Antigravity | 本宪法、10 卷规划书、Gate 审查意见与返工单 | Codex 写入 |
| `codex/v17-immersion`（`a11b026`） | Codex | V17 终审与 V18 调研，冻结 | V18 实现提交 |
| `codex/v18-realms`（新建） | Codex | V18 全部实现、资产、验收证据；从 `origin/codex/v17-immersion` 最新提交切出（须包含 `d6ac945` 与 `a11b026`） | 触碰 `main`、`antigravity/redesign` |

本机预览端口：4285 候选（`npm run preview`）、4289 V17 终审基线（由 `d6ac945` 构建）、4288 V15 基线。

### 6.2 规划书撰写分工

| 文档 | 撰写 | 路径对齐与推送 | 首轮审读 |
|---|---|---|---|
| 本宪法 | Opus（Antigravity 内） | Antigravity | 作者 |
| 卷二 Phase 19 渲染内核 | Opus | Antigravity | Gemini 网页版 |
| 卷六 Phase 23 人际档案馆 | Opus | Antigravity | Gemini 网页版 |
| 卷一、三、四、五、七、八、九、十 | Gemini 网页版（独立额度） | Antigravity（核对全部源码路径真实存在、数值与宪法一致后推送） | Opus |

规划书路径：`交付/V18_规划书/卷<一…十>_Phase<NN>_<短名>.md`。每卷开头必须引用本宪法条款号，不得重述或改写数值。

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

### 6.4 Codex 6 步原子闭环（V18 版）

1. **读卷定位**：只读本宪法被引用条款 + 当前小阶段章节 + 改动文件；先输出参数摘要（相机、材质、预算）再动手。
2. **实现**：Blender 离线脚本（`tools/blender/v18_*.py`）→ 资产输出 `site/public/v18/` → Three.js / GLSL / React / CSS。
3. **构建门禁**：`site/` 内 `npm run pack:sync -- --check && npm run build`；0 错误、0 条 `>500 kB` 告警、`base: './'`；`tools/v18_protected_guard.py` 通过；`site/dist ≤ 60 MB`。
4. **机测**：`python3 tools/v18_perf_gate.py --stage <X.Y>`（G1–G4 指标 + 预算表）与 `python3 tools/v18_route_audit.py`（INV-02/03）；采集 1440×900 与 390×844 的 15:30 / 21:30、360×780 21:30，及七时段条带；输出 `交付/V18_视觉验收/<X.Y>/metrics.json`。
5. **自查**：任何一项超阈值 → 原地修正后复测，单阶段最多 2 轮；2 轮仍超 → 写 `CONSTITUTION-CONFLICT` 并停机。
6. **快照与停顿判定**：`python3 tools/version.py save V18_<X.Y>_<短名>`；语义化 commit 推送 `codex/v18-realms`；查 §6.5：同档 → 直接进入下一阶段；跨档 → 输出 §6.6 停顿模板并停机；到达 Gate → 产出 Gate 简报并停机。

`metrics.json` 必含字段：`stage, commit, tier, viewport, firstScreenBytes, posterMs, domEntryMs, firstFrameMs, tris, drawCalls, textureMiB, gpuResidentMiB, handoffPeakMiB, ledgerAfterRelease, rafPer10sIdle, overflowX, minTouchPx, contrastMin, protected160, routes, faults`。

### 6.5 40 阶段总表与模型矩阵

| 卷 / Gate | 阶段 | 内容 | 模型 / 强度 | 完成后动作 | 返工升档 |
|---|---|---|---|---|---|
| **卷一 Phase 18** 内容管线与本地 AIGC | 18.1 | D 盘单根环境脚本 `tools/v18_env.ps1`、`tools/v18_disk_budget.py`、`tools/protected-160.sha256` + 守卫 | `gpt-6.2-sol / medium` | ⏸️ → `sol / high` | `sol / high` |
| | 18.2 | `site/content-packs/` 目录、7 份 Schema、`pack:sync` 步骤 1–4 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 18.3 | `pack:sync` 步骤 5–9：WebP 三宽、主色、LQIP、`manifest`、检索索引 | `gpt-6.2-sol / high` | ⏸️ → `astra / high` | `astra / high` |
| | 18.4 | 本地程序化 AIGC：版画、纸纹 / 布纹法线、藏书票、邮戳 + `seeds.json` | `gpt-6.2-astra / high` | **Gate 18 停机** | 保持 |
| **卷二 Phase 19** 渲染内核 | 19.1 | `realm-host.mjs` + `resource-ledger.mjs` + 定格覆盖层 + 串行切境（先以 V17 书桌与 V17 微缩屋作两个临时境验证） | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 19.2 | `tier-probe.mjs` 三档 + 运行时降档 + `scheduler.mjs` 0 fps + KTX2 评估 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 19.3 | 首屏：`index.html` 静态 DOM 入口、七时段 × 2 视口 Poster、分包与预取、`v18-routes.mjs` 旧深链映射 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 19.4 | 纯读档 `#/magazine` 双视图、5 类故障注入、30 轮压测工装 + `?debug=hud` | `gpt-6.2-sol / high` | **Gate 19 停机** | `astra / high` |
| **卷三 Phase 20** 境一 采光书房 | 20.1 | Blender 建景 + 七时段 Cycles lightmap 烘焙 + 境一 GLB | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 20.2 | 实时动态件（窗影、台灯、茶汽、挂钟 1 fps）+ 首访 3.5–5 s 入场漫游（跳过按钮、回访与 reduced-motion 跳过）+ 450 ms 亚麻纱帘显影 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 20.3 | 静物轻把玩（台灯开关、放大镜局部放大、黑胶首访静音、明信片背面短注、01:30 折纸鹤）+ 艺廊动词微光标 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 20.4 | `/now` 活字日历 + 3D→2D 案台阅读接棒（继承 V17 B-2）+ P110 / P105 回归 | `gpt-6.2-sol / high` | **Gate 20 停机** | `astra / high` |
| **卷四 Phase 21** 书架、小生命、向导 | 21.1 | 成长书架：六空间书格 + `volumes/` 书脊 `InstancedMesh`、自动增厚、抽书摊开 | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 21.2 | 发条折纸小鸟（4 枢轴）+ 工作室小猫（呼吸 ≤ 1%、抬头 ≤ 8°、尾 3 节）+ 纸签规则 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 21.3 | 向导检索引擎 + 同义词表 + τ 标定 + 「带我去」镜头飞移 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 21.4 | 远端双模口（默认关）+ 引用守卫 + 「随手逛一圈」5 站导览 | `gpt-6.2-sol / medium` | **Gate 21 停机** | `sol / high` |
| **卷五 Phase 22** 境二 玻璃花房 | 22.1 | Blender 花房与廊庭建景 + 烘焙 + 左窗推镜切境 | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 22.2 | 植物顶点风场（叶根权重 0、两低频项共享 uniform）+ 阳光地毯小猫驻留 + 时段 / 天气联动 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 22.3 | 发光看片台 `lighttable/`：节目单、拾起放大、点「播放」才取媒体、字幕 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 22.4 | 剪报票根墙 `ephemera/` + 留笺箱实体占位 | `gpt-6.2-sol / medium` | **Gate 22 停机** | `sol / high` |
| **卷六 Phase 23** 境三 人际档案馆 | 23.1 | Blender 暗木档案馆建景 + 烘焙 + 侧门滑入切境 | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 23.2 | 155 星群墙 `InstancedMesh` + 2D 拾取网格 + 候选列表 + 文字名单同步 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 23.3 | 目录柜 20 抽屉 + 12 / 8 卡片池 + 翻叠播报 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 23.4 | 解剖台挂入宿主账本 + `archive-store` 联动 + 155/155 深链回归 | `gpt-6.2-sol / high` | **Gate 23 停机** | `astra / high` |
| **卷七 Phase 24** 器物长廊 | 24.1 | 胡桃木玻璃展柜建模 + 玻璃材质（环境贴图反射 + 厚度色偏，禁用实时折射 pass） | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 24.2 | 展柜交互：一件主展品 + 相邻展签 + 快速档案；`status` 显示规则 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 24.3 | 横向建筑比例尺成长时间河：按年折叠、未标日期单列、深链返回原节点 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 24.4 | 跨展区线索网（`refs` 图）：DOM 列表为主、CSS 细线装饰 | `gpt-6.2-sol / medium` | **Gate 24 停机** | `sol / high` |
| **卷八 Phase 25** 光影天气季节 | 25.1 | 天气状态机 + 晴 / 细雨：窗面折射与水波焦散（电影档）、2D 遮罩（轻盈档） | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 25.2 | 季节：秋叶 / 静雪粒子（GPU 实例，0 个逐粒子 JS） | `gpt-6.2-astra / high` | 连跑 | 保持 |
| | 25.3 | Selective Bloom + 胶片颗粒（仅电影档）+ 微光标统一 | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 25.4 | 生成式微艺术（藏书票、邮戳、云影叶影相位）+ 三档回退逐项核对 | `gpt-6.2-sol / high` | **Gate 25 停机** | `astra / high` |
| **卷九 Phase 26** 留笺箱、掌中手账、打印 | 26.1 | 明信片前端（纸 / 邮票 / 火漆 / 投递动画）+ 静态模式 | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 26.2 | `worker.js` + 防刷 + 先审后显 + `postbox_moderate.py` + 5 分钟指南（不部署） | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 26.3 | 三境 390 / 360 机位轨道 + 底部快捷栏 + 手势阈值 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 26.4 | 瑞士杂志双视图收口 + `@media print` 画册折页 PDF | `gpt-6.2-sol / medium` | **Gate 26 停机** | `sol / high` |
| **卷十 Phase 27** 压测与封包 | 27.1 | 体积瘦身、分包再平衡、`site/dist ≤ 60 MB` | `gpt-6.2-astra / high` | ⏸️ → `sol / high` | 保持 |
| | 27.2 | 三境 30 轮 + 15 分钟停留 + 5 类故障注入（WebKit 自动 + 作者 iPhone 清单） | `gpt-6.2-sol / high` | 连跑 | `astra / high` |
| | 27.3 | WCAG 2.2 AA、键盘、读屏、旧深链、160 份、V15 / V17 / V18 三代对照 | `gpt-6.2-sol / high` | ⏸️ → `sol / medium` | `astra / high` |
| | 27.4 | V18 封包 + D 盘终态校验 + 发布候选（公网发布另行授权） | `gpt-6.2-sol / medium` | **Gate 27 终审停机** | `sol / high` |

每卷首阶段的模型由该卷启动提示词指定；Gate 返工阶段编号为 `<阶段号>-r1`、`-r2`，按「返工升档」列执行。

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
- 等待 Antigravity / Gemini 审图结论。通过后执行本卷滚动清理（§5.4）。
```

### 6.7 Gate 审定流程

1. Codex 推送 Gate 简报 → 作者转告 Antigravity。
2. Antigravity 拉取 `origin/codex/v18-realms`，核对 `metrics.json` 与本宪法阈值（机器项），逐张审原帧（美术项）；可将原帧与简报交 Gemini 网页版做首轮视觉批评，Antigravity 合并结论。
3. 结论二选一：**PASS** → 一页结论 + 下一卷启动提示词 + 清理授权提示；**REWORK** → 《Gate NN 返工单》，每条精确到文件、参数值、像素坐标，指定 `-r1` 阶段与升档模型。
4. 作者签认后 Codex 才执行滚动清理与下一卷。

### 6.8 全局负面禁区（所有阶段默认生效）

霓虹灯阵、赛博隧道、循环跑马灯、强制陀螺仪、全屏重滤镜、装饰性逐字抖动、滚动劫持、无限滚动；全屏纯色平涂背景、圆形硬边聚光、纸面 roughness < 0.6 的塑料感、文字烘进贴图（展签、卡片、书脊文字一律 DOM 或 SDF 不烘）、大号姓名标题（名字只用小署名）；首访自动播放声音；运行时请求第三方 CDN；未经作者批准的 AI 生成文字上线；星点大小 / 亮度编码人物交流量；要求访客登录。

---

## 第 7 章 · 已知未决项（各卷撰写时须给出处理）

| 编号 | 未决项 | 处理阶段 |
|---|---|---|
| U-1 | 浏览器不暴露驱动显存字节；只能报告应用侧零遗留 | 19.4 / 27.2 明确证据口径 |
| U-2 | iOS 实机 30 轮依赖作者手动执行；Windows 上无 Safari Web Inspector | 19.4 产出作者手动清单与 HUD |
| U-3 | KTX2 是否采用 | 19.2 评估，未证明净收益则不采用 |
| U-4 | 子集中文字体是否引入（当前 0 字体字节） | 19.3 评估；引入须修宪并从境一核心包扣减 |
| U-5 | 向导阈值 τ 需作者提供 50 条标注问句 | 21.3 开工前向作者索取 |
| U-6 | Cloudflare Worker 部署与远端 LLM 端点须作者逐次授权 | 26.2 / 21.4 只交付代码与指南 |
| U-7 | 境二、境三新增内容（看片台、展柜、剪报）需作者提供真实素材；无素材时以「待本人补充」空位呈现，不得用占位假内容 | 22.3 / 22.4 / 24.2 |

---

## 修订记录

| 日期 | 提交 | 条款 | 说明 |
|---|---|---|---|
| 2026-12-05 | 本次提交 | 全文 | 首版 |
