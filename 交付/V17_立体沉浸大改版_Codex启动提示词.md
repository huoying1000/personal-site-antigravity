# 「立体手记」V17 · 立体沉浸大改版 · Codex 五批次一键启动提示词手册（含全 26 阶段模型与强度标注）

> **配套总体系**：
> - 总控与双 AI 协作总流程：[V17_总控与双AI自动化协作总流程.md](V17_总控与双AI自动化协作总流程.md)（第六节含完整 26 小阶段模型矩阵与第 2 轮加深升档策略）
> - 五卷深度规划书：[V17_立体沉浸大改版总规划/](V17_立体沉浸大改版总规划/)（每个小阶段正文均已单独标注 `建议 Codex 模型与强度`）
>
> **关于本机 Codex 选模说明**：
> - 若在 **Codex 交互界面 / 单会话整批连跑**：每个批次上方已给出**本批次推荐会话模型与推理强度**（重 Blender/Shader 批次推荐 `gpt-6.2-astra` + `high`，偏常规 3D/CSS/联动批次可用 `gpt-6.2-sol` + `high` 省额度）；
> - 若用 **CLI `codex exec` 按小阶段自动化拆跑**：直接按下面每行小阶段标注的 `-m <model> -c 'model_reasoning_effort="<effort>"'` 调用（遇到套餐不含某模型时按总流程降级链平滑回落：`gpt-6.2-astra → gpt-6.2-sol → gpt-6.1-sol → default`）。

---

## 自动批次 A（卷一 `11.1 ~ 12.4` → 直达 Gate A · 首页电影级立体书桌样板）

- **交互会话整批推荐**：**`gpt-6.2-astra` + `High`**（含 3 个核心 Blender 建模/Cycles 重烘阶段 + 1 个自定义 GLSL 大气阶段，建议开旗舰档保第一眼震撼度）
- **逐阶段模型标注**：
  - `11.1` 反保守视觉反差验收引擎：`gpt-6.2-sol` / `medium`
  - `11.2` Blender 重建深暖胡桃木桌面与静物群：**`gpt-6.2-astra` / `high`**
  - `11.3` Blender 重塑精装手记与 3 层 Pop-up 纸雕：**`gpt-6.2-astra` / `high`**
  - `11.4` Blender Cycles + AgX 5 时段戏剧光影重烘：**`gpt-6.2-astra` / `high`**
  - `12.1` 实时 3D 指针微视差机位与防穿帮校准：`gpt-6.2-sol` / `high`
  - `12.2` GLSL 动态窗棂光斑 Gobo + 3D 浮尘 + 夜灯聚光锥：**`gpt-6.2-astra` / `high`**
  - `12.3` 悬停 Pop-up 折纸弹簧微翘 + 丝带物理：`gpt-6.2-sol` / `high`
  - `12.4` 立体木牌纸签 UI + 390 立面书案 + Gate A 简报：`gpt-6.2-sol` / `medium`

```text
请作为「立体手记」主力 3D 美术工程与前端执行引擎，严格执行【V17 · 立体沉浸大改版 · 自动批次 A（卷一：Phase 11–12，共 8 个小阶段 11.1 ~ 12.4，直达 Gate A）】。

请先执行 git fetch origin，确认 origin/antigravity/redesign 为最新提交，并从中切出独立工作分支 codex/v17-immersion（严禁触碰 main 与 antigravity/redesign，严禁公网发布，零额外付费）。依次读取 AGENTS.md、交付/V17_总控与双AI自动化协作总流程.md 与 交付/V17_立体沉浸大改版总规划/卷一_Phase11-12_Blender实体书房重建与首页电影级立体书桌.md。

【核心美术铁律（1B + 电影书房 × 立体纸艺微缩书融合）】
本轮绝不允许保守微调！必须严格遵守总流程中的「七大视觉否决铁律」（V-01 视觉变化幅度 ≥18%、V-02 夜间明暗动态比 ≥4.5:1、V-04 真实纸木厚度与接触投影、V-05 3D 视差实测有效、V-07 零退化与 0 字节数据防篡改）。
若本机暂未安装 Blender 4.0+，先尝试零费用安装官方 Blender 4.0+；若本机环境受限无法安装，不得擅自降级为简陋图形，立即回报 BLOCKED 由云端 Antigravity 代跑 Blender 离线烘焙。

请按卷一逐阶段规范与总流程 6 步原子闭环，连续无人值守推进 8 个小阶段（括弧内为各阶段推荐模型/强度）：
- 11.1 [gpt-6.2-sol / medium] 升级 V17 反保守视觉反差验收引擎（tools/v17_visual_audit.py）
- 11.2 [gpt-6.2-astra / high] Blender 4.x 重建深暖胡桃木拼板桌面 + 黄铜镇纸/钢笔/蜡封信笺/亚麻台灯静物群
- 11.3 [gpt-6.2-astra / high] Blender 4.x 重塑布面精装手记本 + 24 层毛边纸叠 + 3 层 Pop-up 纸雕折页与双丝带书签
- 11.4 [gpt-6.2-astra / high] Blender Cycles + AgX 5 时段电影戏剧光影重烘（午后窗棂斜阳 × 深夜孤灯聚光锥）
- 12.1 [gpt-6.2-sol / high] 首页实时渲染器接入 V17 资产 + 平滑阻尼 3D 指针微视差机位（零露边防穿帮）
- 12.2 [gpt-6.2-astra / high] 自定义 GLSL 动态窗棂光斑 Gobo + 3D 光束微尘粒子 + 夜灯丝绒聚光锥暗角
- 12.3 [gpt-6.2-sol / high] 手记悬停 Pop-up 折纸微翘弹簧物理 + 丝带书签微摆 + 钨丝渐暖
- 12.4 [gpt-6.2-sol / medium] 立体木牌/厚棉纸签 UI 升格 + 390/360 立面书案构图重塑 + 产出《交付/V17_GateA_首页电影级立体书桌_审核简报.md》

每完成一个小阶段均立即执行 npm run build（0 报错 0 条 >500kB 告警）→ v17_visual_audit.py 实机对照校验（若 V-01/V-02 未达标主动原地加深重做，最多 2 轮）→ python3 tools/version.py save 保存校验快照 → commit 并推送至 origin/codex/v17-immersion。全部完成后停在 Gate A，将简报与 6 组 V16 vs V17 对比结果回报给我，等待我与 Antigravity 联合审定。
```

---

## 自动批次 B（卷二 `13.1 ~ 13.4` → 直达 Gate B · 实体翻书与胡桃木案台阅读器）

- **交互会话整批推荐**：**`gpt-6.2-sol` + `High`**（若追求 `13.1` 顶点弯曲翻页一次成型，可先用 `gpt-6.2-astra / high` 跑完 `13.1`，再切 `gpt-6.2-sol / medium~high`）
- **逐阶段模型标注**：
  - `13.1` 3D 镜头俯冲 + 实体书页弧形弯曲翻折转场：**`gpt-6.2-astra` / `high`**
  - `13.2` 胡桃木案台精装书阅读器（多层纸叠/书沟/丝带尺/暖灯夜读）：`gpt-6.2-sol` / `high`
  - `13.3` `SlotImage` 和纸胶带微倾相片贴片 + 活版藏书票文字卡：`gpt-6.2-sol` / `medium`
  - `13.4` 独立 3D 手记自由轻转检视 + `FirstVisitCard` 蜡封信笺 + Gate B：`gpt-6.2-sol` / `medium`

```text
Gate A 已审定通过。请继续留在 codex/v17-immersion 分支，读取 交付/V17_总控与双AI自动化协作总流程.md 与 交付/V17_立体沉浸大改版总规划/卷二_Phase13_实体翻书转场与桌案装帧立体阅读器.md，连续无人值守推进【自动批次 B（Phase 13：13.1 ~ 13.4，直达 Gate B）】：

- 13.1 [gpt-6.2-astra / high] 3D 镜头俯冲（Dolly-dive）+ 实体书页弧形弯曲翻折无缝接棒（严保 popstate 与 Esc 焦点回位）
- 13.2 [gpt-6.2-sol / high] 胡桃木案台精装摊开手记阅读器（左右多层纸叠边缘、书沟立体阴影、实体丝带进度尺、深夜暖灯夜读模式；严保 P110 390 126->126 滚动恢复）
- 13.3 [gpt-6.2-sol / medium] SlotImage 和纸胶带/铜夹微倾相纸贴片 + 活版凹印藏书票无图文字卡
- 13.4 [gpt-6.2-sol / medium] 独立 3D 手记预览器（BookScenePreview / book-p110.glb）胡桃木展台与自由轻转检视 + FirstVisitCard 蜡封信笺 + 产出《交付/V17_GateB_翻书转场与桌案阅读_审核简报.md》

每小阶段严格执行 6 步原子闭环与快照保存，全部完成后推送 origin/codex/v17-immersion 并停在 Gate B 等待联合审定。
```

---

## 自动批次 C（卷三 `14.1 ~ 14.4` → 直达 Gate C · 六空间巨幕立体微缩屋）

- **交互会话整批推荐**：**`gpt-6.2-astra` + `High`**（含 `14.1` Blender 非破坏深化 `room-v17.glb` 与 `14.3` 球面阻尼环视 + 6 物件推镜运镜）
- **逐阶段模型标注**：
  - `14.1` Blender 离线深化 `room-c2.glb → room-v17.glb`：**`gpt-6.2-astra` / `high`**
  - `14.2` 桌面端 `68vh–74vh` 巨幕全景舞台 + 可收放悬浮纸签抽屉：`gpt-6.2-sol` / `medium`
  - `14.3` 自由拖拽环视（Damped Orbit）+ 6 物件弧线推镜特写：**`gpt-6.2-astra` / `high`**
  - `14.4` 室内外冷暖双光域 + 台灯体积光晕 + 悬停微浮起 + Gate C：`gpt-6.2-sol` / `high`

```text
Gate B 已审定通过。请继续留在 codex/v17-immersion 分支，读取 交付/V17_总控与双AI自动化协作总流程.md 与 交付/V17_立体沉浸大改版总规划/卷三_Phase14_六空间巨幕立体纸艺微缩屋重塑.md，连续无人值守推进【自动批次 C（Phase 14：14.1 ~ 14.4，直达 Gate C）】：

- 14.1 [gpt-6.2-astra / high] Blender 4.x 非破坏深化 room-c2.glb → room-v17.glb（胡桃木斜角建筑展台、切纸立面与 3×3 木格窗棂、抽屉内纸卡与拉丝铜把手，100% 保留 6 活动节点与开关行程）
- 14.2 [gpt-6.2-sol / medium] 桌面端 68vh–74vh 全景巨幕主舞台重构（严守 V-03 ≥65vh）+ 可收放悬浮厚棉纸册抽屉 + 390 零截断适配
- 14.3 [gpt-6.2-astra / high] 电影级阻尼自由拖拽环视（Damped Orbit 防穿模）+ 6 物件非线性弧线推镜特写与黄金偏移构图
- 14.4 [gpt-6.2-sol / high] 室内外冷暖双光域（2048 清晰窗格影 + 夜晚台灯体积光晕 + 特写氛围压暗 + 悬停微浮起投影）+ 5 轮进出显存零泄漏验证 + 产出《交付/V17_GateC_六空间巨幕微缩屋_审核简报.md》

每小阶段严格执行 6 步原子闭环与快照保存，全部完成后推送 origin/codex/v17-immersion 并停在 Gate C 等待联合审定。
```

---

## 自动批次 D（卷四 `15.1 ~ 15.4` → 直达 Gate D · 人物关系 3D 实体软木悬链案板）

- **交互会话整批推荐**：**`gpt-6.2-sol` + `High`**（若单跑 `15.2` `TubeGeometry` 悬链线物理与批处理，推荐 **`gpt-6.2-astra` + `high`**）
- **逐阶段模型标注**：
  - `15.1` 胡桃木斜角软木案板 + 车削立体图钉 + 3.5mm 厚卡分层：`gpt-6.2-sol` / `high`
  - `15.2` `THREE.TubeGeometry` 真 3D 重力垂坠悬链棉线 + 拨弦微振：**`gpt-6.2-astra` / `high`**
  - `15.3` 3D 相机飞移聚焦（Fly-to-Node）+ 卡片抬立 + 155 档案联动：`gpt-6.2-sol` / `high`
  - `15.4` 「牛皮纸档案袋」详情抽屉 + 390/360 零孤字精修 + Gate D：`gpt-6.2-sol` / `medium`

```text
Gate C 已审定通过。请继续留在 codex/v17-immersion 分支，读取 交付/V17_总控与双AI自动化协作总流程.md 与 交付/V17_立体沉浸大改版总规划/卷四_Phase15_人物关系3D实体软木悬链案板重构.md，连续无人值守推进【自动批次 D（Phase 15：15.1 ~ 15.4，直达 Gate D）】：

- 15.1 [gpt-6.2-sol / high] 胡桃木斜角相框实体软木案板（≥62vh）+ 车削立体朱砂红/拉丝黄铜图钉 + 3.5mm 厚棉纸 Z 轴错落档案卡
- 15.2 [gpt-6.2-astra / high] THREE.TubeGeometry 真 3D 重力垂坠悬链棉线（带螺旋编织肌理与落地投影）+ 悬停拨弦微振物理与 HTML 双向联动
- 15.3 [gpt-6.2-sol / high] 3D 相机平滑飞移聚焦（Fly-to-Node）+ 档案卡绕图钉轴抬立检视 + 155 份化名档案丝滑联动
- 15.4 [gpt-6.2-sol / medium] 「牛皮纸档案袋」实体事件详情抽屉 + 390/360 零孤字零溢出精修 + 产出《交付/V17_GateD_人物3D软木悬链案板_审核简报.md》

严禁改动 site/public/people/ 156 份档案及 a31-public-ties.json 一字节！每小阶段完成构建、验收、快照保存与推送，停在 Gate D 等待联合审定。
```

---

## 自动批次 E（卷五 `16.1 ~ 17.3` → 直达 Gate E · 散页 3D 拾卡、立体星图、极限压测与 V17 终审封包）

- **交互会话整批推荐**：前半段 Phase 16 可用 **`gpt-6.2-sol` + `High`**，后半段 Phase 17（资产瘦身、Vite 0 告警与终审封包）推荐 **`gpt-6.2-astra` + `High`**（若一整会话跑完直接选 `gpt-6.2-astra / high` 或 `gpt-6.2-sol / high`）
- **逐阶段模型标注**：
  - `16.1` 散页工作台胡桃木桌垫景深 + 3D Tilt 拾卡物理：`gpt-6.2-sol` / `high`
  - `16.2` 星图 3 层视差立体纸雕星象盘 + 脉冲流光轨道：`gpt-6.2-sol` / `high`
  - `16.3` 近况/目录/搜索/问路全站胡桃木×纸雕器物统合：`gpt-6.2-sol` / `medium`
  - `17.1` V17 资产体积瘦身 + 按需底板 + Vite 0 告警再平衡：**`gpt-6.2-astra` / `high`**
  - `17.2` 4 场景 10 轮 WebGL 显存零泄漏 + 5 类故障 + WCAG 总检：`gpt-6.2-sol` / `high`
  - `17.3` V15/V16/V17 三代对照 + 防篡改总检 + `立体沉浸_V17.zip` 封包：**`gpt-6.2-astra` / `high`**

```text
Gate D 已审定通过。请继续留在 codex/v17-immersion 分支，读取 交付/V17_总控与双AI自动化协作总流程.md 与 交付/V17_立体沉浸大改版总规划/卷五_Phase16-17_散页3D拾卡_立体星图_全站氛围与V17终审封包.md，连续无人值守推进最终【自动批次 E（Phase 16–17：16.1 ~ 17.3，直达 Gate E 终审封包）】：

- 16.1 [gpt-6.2-sol / high] 散页工作台（#fragments）胡桃木亚麻桌垫景深 + 鼠标跟手 3D Tilt 拾卡反光底影 + 贴纸 P102 立体撕角（严保 12/12 视口零碰撞）
- 16.2 [gpt-6.2-sol / high] 星图（Atlas）3 层视差立体纸雕星象盘 + 脉冲流光编织轨道
- 16.3 [gpt-6.2-sol / medium] 近况作品、目录书目、全局搜索（安全 <mark> 零 XSS）、问路（?ask=1）全站胡桃木×纸雕器物语言统合
- 17.1 [gpt-6.2-astra / high] V17 高精 3D 资产瘦身、按需时段底板加载与 Vite 0 告警分包再平衡（base: './'、0 条 >500kB 告警）
- 17.2 [gpt-6.2-sol / high] 4 大 WebGL 场景 10 轮循环显存零泄漏压测 + 5 类破坏性故障注入 + WCAG AA 日/夜对比度与零鼠标键盘总检
- 17.3 [gpt-6.2-astra / high] V15 vs V16 vs V17 三代同机位 8 组终极对照图集 + 公开数据 0 字节防篡改总检 + 封存校验 版本快照/立体沉浸_V17.zip + 产出《交付/V17_GateE_立体沉浸终审与发布授权简报.md》

全部完成后推送至 origin/codex/v17-immersion（严禁合并 main、严禁公网部署、零额外付费），正式停在 Gate E 等待我与 Antigravity 联合终审拍板！
```
