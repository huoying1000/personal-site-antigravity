# 书房换装后第二包 · 回执（study-pkg2）

你现在只需要：打开 http://127.0.0.1:4291/#/study 看一遍首访推近（首访才有，要看请清掉站点存储或加 `?intro=1`）、点台灯开关，再决定是否放行。

![总表](总表.webp)

## 实际测试总表（真 GPU Chromium，回环地址，固定时钟，1440×900；32/32 通过）

| # | 项目 | 结果 | 实测 |
|---|---|---|---|
| 1 | 首访推近：封面离开后 armed→running→done，约 3.6 s | 通过 | states=['', 'running', 'done'] ms=3600 |
| 2 | 首访推近：开始位置明显不同于终点（拉远） | 通过 | start vs final mean/Δ/=22.601 |
| 3 | 跳过按钮 ≥44 px 且在首屏 | 通过 | rect=[1336, 780, 88, 48] |
| 4 | 点击跳过：立即到书桌终点（<300 ms，画面与终点基线一致） | 通过 | ms=35 skipped vs baseline=0.0 |
| 5 | 键盘按键也能跳过 | 通过 | Tab 键使 data-intro=skipped |
| 6 | 回访自动跳过 | 通过 | revisit={'dataIntro': '', 'skipButton': False} key=1 |
| 7 | 减少动效自动跳过 | 通过 | reduced={'dataIntro': '', 'skipButton': False} |
| 8 | 台灯 late_night：默认亮→点击切换→键盘切回 | 通过 | 灯区亮度 [54.58, 38.26, 55.37] (-29.9%)，整帧 -13.2%，复位均差 0.267，重载后 true，存档键 [] |
| 9 | 台灯 predawn：默认亮→点击切换→键盘切回 | 通过 | 灯区亮度 [54.83, 39.31, 55.78] (-28.3%)，整帧 -11.5%，复位均差 0.268，重载后 true，存档键 [] |
| 10 | 台灯 morning：默认暗→点击切换→键盘切回 | 通过 | 灯区亮度 [42.77, 70.36, 42.75] (64.5%)，整帧 8.5%，复位均差 0.02，重载后 false，存档键 [] |
| 11 | 台灯 noon：默认暗→点击切换→键盘切回 | 通过 | 灯区亮度 [97.62, 110.49, 96.87] (13.2%)，整帧 3.2%，复位均差 0.111，重载后 false，存档键 [] |
| 12 | 台灯 afternoon：默认亮→点击切换→键盘切回 | 通过 | 灯区亮度 [60.4, 48.18, 61.98] (-20.2%)，整帧 -3.8%，复位均差 0.273，重载后 true，存档键 [] |
| 13 | 台灯 dusk：默认亮→点击切换→键盘切回 | 通过 | 灯区亮度 [60.39, 44.77, 61.37] (-25.9%)，整帧 -10.3%，复位均差 0.269，重载后 true，存档键 [] |
| 14 | 台灯 night：默认亮→点击切换→键盘切回 | 通过 | 灯区亮度 [58.68, 41.56, 59.34] (-29.2%)，整帧 -13.3%，复位均差 0.266，重载后 true，存档键 [] |
| 15 | 减少动效：灯开关即时生效 | 通过 | 120 ms 后均差 2.799 |
| 16 | 静物 magazine/pointer：打开路由并返回原位置焦点 | 通过 | #/magazine → back #/study，焦点 hot-magazine |
| 17 | 静物 magazine/keyboard：打开路由并返回原位置焦点 | 通过 | #/magazine → back #/study，焦点 hot-magazine |
| 18 | 静物 calendar/pointer：打开路由并返回原位置焦点 | 通过 | #/now → back #/study，焦点 hot-calendar |
| 19 | 静物 calendar/keyboard：打开路由并返回原位置焦点 | 通过 | #/now → back #/study，焦点 hot-calendar |
| 20 | 静物 magnifier/pointer：打开路由并返回原位置焦点 | 通过 | #/content/C2-THOUGHT-01 → back #/study，焦点 hot-magnifier |
| 21 | 静物 magnifier/keyboard：打开路由并返回原位置焦点 | 通过 | #/content/C2-THOUGHT-01 → back #/study，焦点 hot-magnifier |
| 22 | 静物 teacup/pointer：打开路由并返回原位置焦点 | 通过 | #/content/C2-NOW-05 → back #/study，焦点 hot-teacup |
| 23 | 静物 teacup/keyboard：打开路由并返回原位置焦点 | 通过 | #/content/C2-NOW-05 → back #/study，焦点 hot-teacup |
| 24 | 静物 stub/pointer：打开路由并返回原位置焦点 | 通过 | #/content/C2-TRAVEL-01 → back #/study，焦点 hot-stub |
| 25 | 静物 stub/keyboard：打开路由并返回原位置焦点 | 通过 | #/content/C2-TRAVEL-01 → back #/study，焦点 hot-stub |
| 26 | 静物 postmark/pointer：打开路由并返回原位置焦点 | 通过 | #/content/C2-TRAVEL-06 → back #/study，焦点 hot-postmark |
| 27 | 静物 postmark/keyboard：打开路由并返回原位置焦点 | 通过 | #/content/C2-TRAVEL-06 → back #/study，焦点 hot-postmark |
| 28 | 地板：书房首屏所有点按目标 ≥44 px，仅 3 个 36×41 控件（作者豁免，仅电脑端） | 通过 | 低于 44 的：[{"el": "input.", "text": "", "w": 36, "h": 41, "kind": "radio", "label": "电影 44x44"}, {"el": "input.", "text": "", "w": 36, "h": 41, "kind": "radio", "label": "轻盈 44x44"}, {"el": "input.", "t |
| 29 | 地板：study-intro 全部点按目标 ≥44 px（共 12 个） | 通过 | [] |
| 30 | 地板：#/now 全部点按目标 ≥44 px（共 23 个） | 通过 | [] |
| 31 | 地板：#/magazine 全部点按目标 ≥44 px（共 52 个） | 通过 | [] |
| 32 | 控制台无 error/warning | 通过 | [] |

## 其他实测

| 项目 | 结果 | 实测 / 命令 |
|---|---|---|
| 泄露扫描 | 通过，新增 0 | `npm run build` → `[public-people] ... hits=155 (han 155, en-letters 0, en-words 0), limit=155`。第一版新增文案撞到 2 处私有片段（157），改写后回到 155 |
| 受保护文件 | 通过 160/160 | `npm run guard:protected` → `[protected-guard] 160/160 OK 183fd4f8a027` |
| 单元测试 | 通过 | `npm run test:realms` 73/73（含新增 `study-blender/interact.test.mjs` 5 项）；`npm run test:packs` 33/33 |
| 故障注入（1440） | 5/5 类通过 | `python tools/v18_fault_inject.py --stage study-pkg2 --out <dir> --url http://127.0.0.1:4291/`：无 WebGL、上下文丢失、GLB 404（实际命中 study-desktop.glb）、贴图 404（lm-noon.webp 等）、音频 404、manifest 404 均落到 READ_ONLY 的 DOM 阅读路径。原始行 `fault-injection.json` |
| 故障注入（390） | 6 项里 4 项未过，**与本包无关** | 手机视口里书房是杂志直达（桌面书房，手机走杂志），工具按旧 study-c 手机 3D 的流程找 canvas／“继续阅读”。在 98fc0dd 基线上同一命令得到完全相同的 4 项失败（`fault-injection-baseline-98fc0dd.json`），留给手机批次 |
| 无 WebGL 快速阅读退路 | 通过 | 上表 no-webgl 1440：`getContext('webgl*')` 为 null，宿主状态 READ_ONLY，DOM 阅读页可读可返回 |
| 阻断模型 | 通过 | 上表 glb-404 1440：`study-desktop.glb` 404 命中，落到纸本阅读 |
| 控制台 | 0 条 error/warning | 整个验收脚本的 pageerror 与 console 监听 |
| GPU | ANGLE (NVIDIA GeForce RTX 5070 Ti Laptop GPU, D3D11) | 真实硬件，不是 SwiftShader |

## 地板（点按目标）

- 书房首屏（含推近期间 12 个、`#/now` 23 个、`#/magazine` 52 个）逐个量宽高，除 3 个电脑端豁免控件外全部 ≥44 px。
- **3 个豁免控件的实际尺寸：36 × 41 px**（`input[type=radio]`，质量档「电影 / 轻盈 / 纸本」，各自在 44×44 的 `label` 里，label 本身仍满足 44）。本次仅电脑端豁免，手机批次再处理。
- 本包新增的控件：跳过按钮 88 × 48、台灯热区 135 × 290（实测）、`/now` 新增 6 行链接 737 × 65（1440）／350 × 61–116（390）。

## 磁盘台账（作者批准的新上限）

| 项 | 实测 | 上限 | 结果 |
|---|---|---|---|
| 桌面书房 `v18/study-blender/` | 20,228,069 B（20.2 MB） | ≤ 60 MB | 通过 |
| 七时段光照图合计 | 2,837,244 B（2.84 MB） | ≤ 24 MB | 通过 |
| 站点 dist 总量 | 48,459,479 B | — | 记录 |

七时段资源预算（首次进入该时段 = GLB 16,801,812 + 基础转码器 584,862 + scene.json 1,304 + 该时段光照图；磁盘字节，预览服务器未压缩）：

| 时段 | 光照图 B | 首次载入合计 B |
|---|---|---|
| 深夜 | 256,380 | 17,644,358 |
| 黎明前 | 316,086 | 17,704,064 |
| 清晨 | 475,708 | 17,863,686 |
| 正午 | 586,234 | 17,974,212 |
| 午后 | 578,110 | 17,966,088 |
| 黄昏 | 389,080 | 17,777,058 |
| 夜晚 | 235,646 | 17,623,624 |

## 做了什么

1. **首访推近**（`site/src/realms/study-blender/`）：首次进书房，封面离开后相机从原机位后方 1.15 m、上方 0.16 m 起，3.6 s 缓动推到书桌机位；右下「跳过」按钮（88×48，键盘也可用任意键跳过）。回访（`localStorage v18:intro:blender:1`）、减少动效、轻量档、站内返回自动跳过。自动化浏览器默认不触发，要用 `?intro=1`（验收里另用屏蔽 webdriver 的方式走过自然路径）。
2. **台灯开关**：点击或回车切换，不存档，刷新回到该时段默认。烘焙房间的做法：光照图里本来就带灯的时段（深夜、黎明前、午后、黄昏、夜晚）关灯时在灯罩附近按衰减裁掉烘焙灯池；清晨、正午灯本来是暗的，开灯时加一个暖色灯池，灯罩自发光、灯泡、光晕同步。七时段灯区亮度变化 −29.9% 至 +64.5%（正午最小，+13.2%）。
3. **`/now` 补条目**：见下。
4. 保留：既有路由、DOM 入口、杂志／日历／四件静物点击与返回原位置焦点、首访静音、无 WebGL 与资源失败退路。旧 study-c 场景文件未归档、未删除。

## `/now` 补条目（来源与新增项）

- **对照依据**：作者总控宪法 A1 `now.schema.json`（1–6 条，标签限「在读／在做／在想／在听／在学」，每条 ≤60 字）与宪法「内容待作者审定」表中 `now.json`「AI 根据最近的故事起草 3–6 条 在读／在做／在想」，以及卷三 20.4 现状（`/now` 只列 6 条 C2-NOW，无标签）。**仓库与桌面资料里找不到名为「20.5 规划书」的文件**，这里按上面的对照理解；若协调者指的是别的清单，请指出，增补是纯数据+一个区块，易改。
- **新增 6 条（`public-copy-overrides.v1.json` 的 `now.more`，仅取公开层已有文章）**：

| 标签 | 来源文章 | 新文案（公开层改写，不带名字与具体人事） |
|---|---|---|
| 在读 | C2-INTEREST-06 | 在两套微积分教材里，我选了更“重”、也更成体系的那一套，正在慢慢读。 |
| 在做 | C2-MAKE-02 | 给活动网站找一台固定服务器，现在卡在域名和账号接入上。 |
| 在做 | C2-MAKE-05 | 想让 AI 帮忙分辨图书馆里的座位，是有人在用，还是被占着。 |
| 在想 | C2-THOUGHT-02 | 微电子值不值得投入：先查老师、算绩点，再看名额。 |
| 在学 | C2-THOUGHT-06 | 先背专业词，再逼自己开口讲全英文。 |
| 在学 | C2-INTEREST-04 | 用手机记课堂、交给 AI 整理，卡在语音时长的上限。 |

- 「在听」没有可用的公开文章来源，未补。每条都链到原文 `#/content/<piece>`，与现有 6 条同一排版。泄露扫描仍 155 +0。未改规划书与宪法。

## 构建与快照

- 分支 `claude/v18-study-pkg2`（从远端 `codex/v18-realms` = 98fc0dd 派生，快进），预览 `http://127.0.0.1:4291/#/study`（`cd site && npx vite preview --host 127.0.0.1 --port 4291 --strictPort`）。
- 构建身份：入口 `assets/index-DSwaW4fT.js`，dist 全文件 SHA-256 摘要 `8635ac29844f86a2c1b6270cacffbf4fb6799876a1e3696d4b39eb07237c01b4`（算法见 `budget.py`）。
- 快照名 `V18_study-pkg2`（见接力卡）。
- 复跑：`V18_URL=http://127.0.0.1:4291/ PYTHONUTF8=1 python tools/v18_study_pkg2.py --out <新目录>`。
