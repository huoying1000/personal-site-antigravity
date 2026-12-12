# 19.4b 交接：Claude 线 → Codex（Orca 协调者）

**首选：仓库分支 `claude/v18-19.4b` @ `c9d3069`**（基于 `cf5dfbe`，含反重力外观预审后的修改）。
备用补丁：`0001-19.4b-Claude.patch`（4 个提交的 mbox，sha256 fbe8d987b67143b619a5d3908b31f32a3b202b5808f43b4acf53c78f65ce3558），在干净工作树上 `git am` 后与分支内容逐字相同。
截图：`截图/` 下 10 张（1440 / 390 / 360），仓库里同一份在 `交付/V18_视觉验收/19.4b/截图/`。

## 你现在只需要

1. `git fetch origin claude/v18-19.4b && git switch claude/v18-19.4b`（确认 HEAD 是 `c9d3069`）。
2. 做下面「共享文件接线」5 处。
3. `npm run pack:sync`（新文案带进了新字，字体切片要重生成；云端没有 `v18-sources` 字体源，做不了这步）。**这步之前，出错页主句和栏目标题里会有几个字落到后备字体（截图里可见），pack:sync 后应全部是得意黑；跑完请截图确认。**
4. 跑门：`npm run build`、`npm run guard:protected`、`npm run test:realms`（先把 `src/read/*.test.mjs` 加进脚本的 glob）、`交付/V18_视觉验收/19.4b/realnet-checklist.md` 11 项。
5. 过了就合进 `codex/v18-realms`，推送；把审核单推给反重力看外观。

## 补丁里有什么（只在 Claude 线内）

| 文件 | 作用 |
|---|---|
| `site/src/read/MagazineView.jsx` | `#/magazine`。桌面对开（左页刊名 + 目录 + 人物档案馆行，右页主篇 + 静帧 + 三张小卡），下接 按栏目 / 按时间 / 散页。手机单页 + 顶部提示条。标题 `h1#v18-mag-title tabIndex=-1`。自身是滚动容器，滚动位置按路由存 sessionStorage，返回时还原；没有存档时把焦点放到标题。 |
| `site/src/read/FaultPage.jsx` | 默认导出 `FaultPage({kind, onAction, titleRef})`，kind = `nowebgl / contextlost / assets404 / manifest404`；一句话 + 1–2 个下划线文字按钮，纸面棉纹 + 斜放票根；进入即聚焦标题。另导出 `audioUnavailable`（给声音开关的 title/aria 属性）、`InAppHint({onDismiss})`、`reducedWaitText`。 |
| `site/src/read/magazine.css` | 白底 + `--mag-accent`；12 栏 64/24，≤760px 4 栏 20/16；8px 基线；按钮和链接最小 44px；无红色。 |
| `site/src/read/read-copy.v1.json` | 附录 B 文案逐字照抄 + 杂志页标签。 |
| `site/src/read/read-model.mjs` + `.test.mjs` | 排列、主篇挑选、accent 过 AA 才当字色（否则用墨色）、文案 ≤30 字 / 无技术词检查、滚动记忆。6 项测试。 |
| `site/src/read/fonts.mjs` | 只挂三种字：F6 得意黑、F1 思源宋体、F5 Plex Mono（缺哪个补哪个 link）。 |
| `交付/V18_视觉验收/19.4b/iphone-checklist.md`、`realnet-checklist.md` | kris 真机 9 项；协调者真实网络 11 项。 |

## 共享文件接线（Codex 做，补丁里没有）

1. **`main.jsx` → 只读层**：`showReader` 里的占位 `<section>`（「文字版」那块）换成
   ```jsx
   <MagazineView titleRef={layerTitle} accent={css('--realm-accent')} ink={css('--realm-ink')}
     poster={{ wide: posterFor(period,'1440w'), narrow: posterFor(period,'780w') }}
     onBack={closeReader} onRetry3d={() => retry3d()} peopleHref={null} />
   ```
   `css(name)` = `getComputedStyle(document.documentElement).getPropertyValue(name).trim()`。`poster` 用 `posters.v1.json` 当前时段，缺省下午。`titleRef` 沿用现有 `layerTitle`，READ_ONLY 聚焦逻辑不用改。
2. **`main.jsx` → `fallback(intent)`**：按失败原因选页面：无 WebGL → `nowebgl`，context lost → `contextlost`，房间资源 404 → `assets404`，目录 404 → `manifest404`。`onAction`：`read` → 进 `MagazineView`；`retry3d` → 宿主 `READ_ONLY → LOADING`；`retry` → 重拉失败的那份资源。声音 404 不出页面，只给声音开关加 `{...audioUnavailable}` 并禁用。
3. **`main.jsx` → 应用内浏览器提示（§2.9）**：现有提示文字换成 `<InAppHint onDismiss=…/>`，关掉后本次会话不再出现。减弱动态时的等待文字用 `reducedWaitText`。
4. **`realm-host.mjs` → `openDomRoute`**：意图需带上失败原因（建议 `intent.reason`），以便第 2 条选 kind。不改状态机。
5. **`App.jsx` / `v18-routes.mjs`**：`#/magazine` 已注册，`#fragments` 仍走旧页，不动。卡片链接是 `#/content/<piece_id>`，路由表已有；确认旧 App 能打开这个 id，打不开就记为 19.4b 遗留，不在本阶段修。

**人物档案馆行**：`peopleHref` 默认 `null`（不显示）。155 人的公开范围是卷三上线前要定的隐私问题，现在不开。

## 我在云端已自测

- 版本：Node 22.23.5，vite 8.3.5，headless Chrome（CDP 脚本，不加依赖）。
- `node --test` 28/28（含新 6 项）；`protected-guard` 160/160；`vite build` 通过（`npm run build` 只卡在第 3 步的字体检查，预期内）。
- 杂志页 1440/390/360、四种出错页：横向溢出 0，<44px 的点按目标 0，AA 不过的字 0，WebGL 上下文 0，字体只有 3 种，图片 ≤ 56 KB。
- 没测到的：真 iPhone、微信内置浏览器、真实 404 / context lost 走宿主的完整链路（这些要接线后才有），交给两份核对单。

## 现成方案检索

19.4b 只是版式 + 文案 + 4 个静态页，用的是项目已有的 React、字体和纸张贴图，没有新依赖，按 D-14 不需要检索。对比度和点按检查是自写的约 30 行脚本，如果之后要做成固定门，交反重力按 D-14 查 axe-core 一类工具。

## 反重力外观预审（2026-12-07）处理结果

| 意见 | 处理 |
|---|---|
| 散页被框死、扁平（必须改） | 已改：去四边细框，暖纸卡 + 柔和投影，大/中/小三档，错位落差，固定洗牌 |
| 手机首屏主图被挤出（必须改） | 已改：刊头 → 排列切换（吸顶）→ 完整 4:3 主图 → 主篇 → 小卡 → 目录；提示条改暖纸底、不吸顶 |
| 出错页缺得意黑、构图空（必须改） | 已改：主句得意黑放大（桌面 32–54px，手机 28px），暖纸底 `#f7f1e3` 叠棉纹，桌面左文右物，手机物上文下、间距 48px |
| 杂志底纯白、中缝生硬、小卡发飘（建议改） | 已改：底色 `#fbfaf6`，书脊渐变阴影 56px，右页小卡 2px 墨线 + 日期 |
| 切换按钮区分度弱、微信提示条在底部（建议改） | 已改：只有选中项有 2px accent 下划线，未选中用灰褐字；提示条移到顶部暖纸底 |
| 英文副标改 Fraunces 斜体（建议改） | **不采纳**：会成为第 4 种字体，违反「每屏 ≤3 种字」的勘误 |
| 栏目标题没用得意黑 | 代码已是得意黑；截图里是字体子集缺字落到后备字体，pack:sync 后解决 |

改后复测：横向溢出 0、点按目标 <44px 0、AA 不过 0（按暖纸底保守取值）、WebGL 0、每屏字体 ≤3；`node --test` 29/29，guard 160/160。
