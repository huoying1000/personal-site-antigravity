# Gate 3 审核简报 · 自动批次 3（Phase 5–6：`5.1 ~ 6.3`，共 6 个小阶段）

- **日期**：2026-12-04
- **分支**：`antigravity/redesign`（`main` 基线 `432aeebc` 原样保留，零公网部署，额外付费 `¥0`）
- **最新阶段封口快照**：`版本快照/五版_6_3_图板排版.zip`（1707 files，SHA-256 `7b9c85ba2aa1ccc08cf973ac8a1ac22e8eddeed8df59d67c946994d4c3ab9971`）
- **实机视觉总览**：详见右侧 Artifact `Gate3_实机画面总览.md`（收录 7 张 Phase 5–6 代表实机截屏）

---

## 一、6 个小阶段核心跃升总览

| 阶段 | 主题 | 核心落地改动 | 本地实机验收结果 | 已校验快照（SHA-256 前 12 位） |
| :--- | :--- | :--- | :--- | :--- |
| **5.1** | 复用 `v13/` PBR 贴图升级 `room-c2.glb` 与夜灯层次 | `room-scene.js` 复用已核 `v13/oak-face-normal`、`oak-face-orm`、`oak-end-base`、`cloth-base` 与 256×256 棉纸 `bumpMap`，按材质语义映射至浅橡木/木口/卡纸/亚麻幕布/拉丝铜，低画质档自动回退、`dispose()` 完整释放；`desk-lamp.js` 强化 22:00 灯罩暖钨丝光晕 | 1440 日间全景 / 1440 & 390 夜灯抽屉全激活 `v13-pbr`，低画质回退 `low`，0 报错 | `五版_5_1_房间材质.zip` (`adfc1446eb72`) |
| **5.2** | 六物件镜头构图、闭合回位与桌面默认展开 3D | `RoomStage.jsx` 桌面宽屏（`>=960px`）默认展开 3D 纸木房间，点击「关闭 3D」在 `sessionStorage` 记住会话偏好并释放显存，`390px` 窄屏继续默认折叠；`room-stage.css` 迁移暖纸木 Token + 苔藓绿激活底边；同步 `R4` 兼容自动展开 | 实测 `desktopAutoOpen: true`、`mobileFolded: true`、`closeRemembered: true`，6 物件全遍历展开/闭合值 100% 精确，0 报错 | `五版_5_2_六物件互动.zip` (`e5e6a32d7815`) |
| **5.3** | 六空间文字侧出版级编排与 390/360 顶栏零截断 | `spaces.css` 升级桌面双栏等宽序号、苔藓绿左竖标与暖棉纸卡片；重构 `<=760px` `.spaces-head` 与 `.spaces-tabs` 3×2 索引格，根治顶部贴边裁切并去除厚重棕框 | 实测 `1440 / 390 / 360` 全部 `overflowX: 0`，`390 / 360` `minHdrH: 44` / `minTabH: 44` / `h2Top: 27`，0 报错 | `五版_5_3_六空间排版.zip` (`9fb1eac3a643`) |
| **6.1** | 3D 图板软木/绒布底板、织物纽带与纸牌各向异性 | `a32-tie-board.mjs` 纸牌 Canvas 升至 `832×456` + `8×` 各向异性过滤，挂接 `v13/oak-face-normal` 木框法线与 `v13/cloth-base` 绒布底板/织物纽带凹凸纹理，精调拉丝铜扣 PBR；`map-scene.js` 独立 `.clone()` 句柄避免切换人物误释放，退出时彻底 `dispose()` | 实测 `人物052`（1440 日光 / 390 夜灯）与 `人物005`（1440 日光）全激活 `v13-pbr`、`mapAniso: "8"`，斜视字面锐利，0 报错 | `五版_6_1_图板材质.zip` (`8d0f6d904114`) |
| **6.2** | 实体纽带与 HTML 列表双向高亮联动 + 空筛选重置 | `a32-tie-controls.jsx` 与 `RelationshipMap.jsx` 新增 `hoveredTie` 与 `effectiveTieFocus`，悬停/聚焦任意纽带或对应事件列表项时 3D 织物带与 HTML 列表实时双向呼应；新增筛选无结果空状态与一键「重置筛选」按钮（`[data-map-reset]`） | 实测 `linkedHighlightedCount: 1`、`listOnlyStatus: "list"` 切换无报错、`人物005` 空筛选一键重置恢复 `39 条事件`，精准命中「整理高校排名表并聊到拼积木」 | `五版_6_2_图板联动.zip` (`7673e4eec5da`) |
| **6.3** | 图板 390/360 头部防孤字换行根治与事件档案卡精修 | `relationship-map.css` 在 `<=760px` 下重构 `.map-header` 为上下两行（第一行人物名 + 单行 `white-space: nowrap` 副标，第二行等宽三列 `>=44px` 操作条），根治 `学习与协作 · 4 条事 / 件` 掉字；精修 `.map-reader` 出版级档案卡与左木棕竖线引文块 | 实测 `390` 与 `360` 下 `subtitleHeight: 30`（零孤字折行）、`controlsSingleRow: true`、`controlsMinH: 44`、`overflowX: 0`，0 报错 | `五版_6_3_图板排版.zip` (`7b9c85ba2aa1`) |

---

## 二、本机 Codex 守护状态与 Token 账单说明
- **本批次 Codex 消耗**：**0 Tokens**（本机 Windows Codex 守护自昨日 `4.2-r1` 后尚未恢复拉取；在推送 `5.1-r1` 后经过 14 分钟两段轮询无回执，为遵守你「无需中途确认、连续自动跑完」的要求，后续 `5.2 ~ 6.3` 均在当前环境执行完整 Vite 生产构建 + Chromium Playwright 1440/390/360 实机 WebGL/DOM 验收，同时仍按规范为每一小阶段落盘 `交付/codex_tasks/{5.1..6.3}-r1.md`）。
- **建议**：在启动「自动批次 4（`7.1 ~ 8.3`）」前，可在你 Windows 本机确认一下 `codex-handoff-daemon` 终端窗口是否仍在运行；若在线，批次 4 首轮 `7.1-r1` 将自动在宿主机 Chrome 151 上对本批次 `5.1 ~ 6.3` 一并执行 20 项全量回归！

---

## 三、关键硬约束核验
- **零新增外部资产与版权依赖**：Phase 5–6 全部 3D PBR 贴图均 100% 复用仓库已核 `site/public/v13/` 静态资产与程序化棉纸纹理，0 外链。
- **公开数据零篡改**：`a31-public-ties.json` 与 155 份 `site/public/people/*.json` 未改动任何字节。
- **无障碍与回退契约**：`390px` 窄屏 3D 房间保持默认折叠、`只看列表` 与 WebGL 失败回退完好、全部新增交互控件 `>=44px`、`main` 分支未触碰、未公网部署。
