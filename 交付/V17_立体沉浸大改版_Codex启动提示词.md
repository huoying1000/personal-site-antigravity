# 「立体手记」V17 · 立体沉浸大改版 · Codex 启动提示词

> 使用方法：先把本仓库同步到最新 `origin/antigravity/redesign`，然后直接复制下方 **「一键全自动提示词」** 发给本机 Codex 即可自动跑完 W1 ～ W5 并产出 V16 vs V17 实机对照与快照。如果你想先看首页（W1）效果再放行后面，也可以先发下方「单波次试跑提示词」。

---

## 一、一键全自动提示词（直接复制发给 Codex）

```text
请作为「立体手记」3D 图形与前端主程，严格按照仓库内的规划书《交付/V17_立体沉浸大改版_Codex自动化规划书.md》与《AGENTS.md》，连续全自动完成【V17 · 立体沉浸大改版（Wave 1 ～ Wave 5）】。

【最重要美术总纲——严禁保守微调】
上一版 V16 工程很稳但视觉太保守、第一眼变化不明显。本轮 V17 的唯一核心目标是「肉眼 1 秒可辨的强烈立体沉浸感与真实光影重量」。不要只改 5% 颜色或加 1px 边框；你必须在 3D 机位微视差、斜射窗棂光斑与夜灯聚光锥、书本/相片物理厚度、六空间巨幕微缩屋自由环视与推镜特写、人物图板 3D 垂坠悬链线与飞移聚焦、散页 3D 拾起倾角反光上做出大刀阔斧的可见升级。

【分支与安全红线】
1. 先 git fetch origin，确认 origin/antigravity/redesign 为最新提交，并从 origin/antigravity/redesign 切出独立新分支 codex/v17-3d-immersion（严禁触碰 main 与 antigravity/redesign，严禁公网发布，零额外付费）。
2. 受保护公开数据与 156 份化名档案（site/src/content.json、content-pieces.json、public-content.json、site/src/scene/a31-public-ties.json、site/public/people/）必须与 main 保持 0 字节差异。
3. 零新增外部 CDN / 第三方未授权资产；优先使用已有 site/public/ 资源 + Three.js 程序化几何/Canvas PBR 贴图/Shader。
4. 保持既有交互与工程底线：P110 390 往返滚动恢复（126->126）与焦点回位、P105 即点收起与焦点回位、首访静音、WebGL 禁用与 prefers-reduced-motion: reduce 完整回退、vite build 保持 base: './' 且 0 条 >500 kB 告警、0 控制台报错、0 外链。

【全自动执行闭环（W1 → W5 连续推进，中途不停顿）】
依次实现规划书中的 Wave 1（首页电影级实景书桌）→ Wave 2（实体翻书与桌案装帧阅读器）→ Wave 3（六空间巨幕微缩屋与电影运镜）→ Wave 4（人物软木案板 3D 悬链线与飞移聚焦）→ Wave 5（散页 3D 拾卡 + 星图景深 + 全站终检封包）。

每完成一个波次立即执行：
1. 在 site/ 运行 npm run build，确认 0 报错且 0 条 >500 kB 告警；
2. 用 Playwright 启动本地回环预览，抓取该波次 1440（日/夜）与 390（日/夜）实机截图保存到 交付/V17_立体沉浸总检/，并断言 consoleErrors=0、pageErrors=0、390 overflowX=0、首访静音；
3. 语义化 commit 到 codex/v17-3d-immersion 分支后自动进入下一波次。

【收口交付】
5 个波次全部完成后：
1. 跑一遍全路线回归（含 P110/P105 往返、WebGL 5 轮切换显存零泄漏、受保护 JSON 字节级比对）；
2. 运行 python3 tools/version.py save 立体沉浸_V17 生成并校验 版本快照/立体沉浸_V17.zip；
3. 推送 codex/v17-3d-immersion 至远端，输出一份简洁清晰的《交付/V17_立体沉浸_交付报告.md》（含每个波次肉眼可见变化对照、截图路径、回归结果与快照 SHA-256），停在 codex/v17-3d-immersion 等待我最终审阅。
```

---

## 二、可选：先只跑 Wave 1（首页书桌样板）看效果再决定后面

如果你想先用 10～15 分钟看首页有没有真正「脱胎换骨」，再决定要不要连续跑 W2–W5，可以直接发这段给 Codex：

```text
请先读取《交付/V17_立体沉浸大改版_Codex自动化规划书.md》与《AGENTS.md》，从最新的 origin/antigravity/redesign 切出分支 codex/v17-3d-immersion，先只执行【Wave 1 · 首页三维书桌「电影级实景舞台」重构】。

要求：必须做出肉眼一眼就能看出大变样的立体书桌效果——包括桌面鼠标微视差 3D 机位、斜射窗棂光斑与夜晚台灯暖黄聚光锥暗角、极细腻光束浮尘粒子、真实书壳/叠页厚度与桌面实体静物（黄铜镇纸/书签/接触阴影）。

完成后运行 npm run build 与 Playwright 抓取 1440 日/夜 + 390 日/夜实机截图保存到 交付/V17_立体沉浸总检/W1_*.png，提交并推送到 codex/v17-3d-immersion，把截图对照结果回报给我；等我点头满意后再继续自动推进 W2 ～ W5。严禁触碰 main 与公开档案数据，严禁公网发布。
```
