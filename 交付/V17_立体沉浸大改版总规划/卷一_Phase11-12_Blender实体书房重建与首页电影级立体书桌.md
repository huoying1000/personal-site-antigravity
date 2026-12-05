# 卷一 · Phase 11–12：Blender 实体胡桃木书房重建与首页电影级立体书桌重塑

> **本卷覆盖**：`Phase 11`（`11.1`、`11.2`、`11.3`、`11.4`）与 `Phase 12`（`12.1`、`12.2`、`12.3`、`12.4`），共 **8 个精细小阶段**。  
> **所属批次与审定门**：**自动批次 A**（本机 Codex 连续无人值守推进 `11.1 → 12.4`）→ **`Gate A`（首页震撼样板审定：作者 + Antigravity 联合把关）**。  
> **核心视觉目标**：彻底打破 V15/V16 偏平、温吞的俯拍桌面感，以 **「深暖胡桃木电影书房 × 手作立体纸艺微缩书（Pop-up Diorama）」** 融合美学，用 **Blender 4.x Cycles + AgX 离线高精度资产重塑** 叠加 **Three.js 实时微视差 / 动态窗棂光斑 Gobo / 3D 光束浮尘 / 折纸微翘物理**，让访客打开首页的前 **1 秒** 就产生强烈的空间纵深、触手可及的纸木重量与戏剧性昼夜光影震撼。

---

## Phase 11 · V17 视觉反差验收引擎与 Blender 4.x 实体书房/纸艺手记离线重建

### 小阶段 11.1：升级 V17 反保守视觉反差与明暗动态范围验收引擎（`tools/v17_visual_audit.py`）

- **阶段定位**：想要真正大刀阔斧而不落回「5% 调色敷衍」，必须先在第一小阶段升级度量尺。本阶段在保留既有 `tools/site_audit.py` 与 `tools/site_audit_routes.py` 全路线回归能力的基础上，新建独立的 `tools/v17_visual_audit.py`，为后续 25 个小阶段提供**像素级 V16 vs V17 视觉落差量化（`V-01`）**、**明暗动态范围直方图（`V-02`）**、**3D 舞台视口占比测量（`V-03`）**、**交互视差/相机位移实证（`V-05`）**与 **同机位并排拼图生成**。
- **涉及文件与分支**：
  - 开发分支：`codex/v17-immersion`（从最新 `origin/antigravity/redesign` 切出）
  - 新增：`tools/v17_visual_audit.py`（只读测试脚本，严禁放入 `site/public/`）
  - 只读复用：`tools/site_audit_routes.py`、`tools/version.py`
- **双 AI 分工**：
  - **Antigravity**：审核本阶段定义的定量门禁是否足够严格，后续 Gate 审图直接读取其产出的拼图与 JSON。
  - **Codex CLI**：自主实现零外部付费依赖的 Python 3.12 + Playwright + Pillow 验收脚本，并在本机拉起 V16 基线预览（端口 `4289`）与候选预览（端口 `4285`）跑通首次基线采集。
- **工具必须实现的 6 大核心指标与能力**：
  1. **双服务器同机位矩阵抓帧**：支持 `--baseline-url`（指向 V16 构建快照）与 `--candidate-url`（指向当前 V17 构建），在固定光照时间注入（`dawn / noon / afternoon / dusk / night`，通过 `localStorage` 确定性设置时钟覆盖）下，同步采集 `1440×900 @2x`、`390×844 @3x`、`360×740 @3x` 的高清 PNG。
  2. **V-01 视觉落差度量（Anti-Conservatism Delta）**：对每组同机位 V16 vs V17 截图计算全图及非 UI 主画面区域的 Mean Absolute Pixel Difference、感知亮度分布偏移（Luminance Earth Mover Distance）与 `1 - SSIM` 结构变化率；若核心主舞台差异低于 `18%` 自动标记 `WARN_TOO_CONSERVATIVE`，低于 `12%` 直接标记 `FAIL_TOO_TIMID`。
  3. **V-02 电影明暗反差比（Chiaroscuro Ratio）**：自动统计 `1440` 夜间图与午后日光图的亮度分位数（`P10` 边缘暗角区、`P50` 中灰木面区、`P95` 纸面/台灯高光区），计算 `P95 / max(P10, 8)` 明暗比值；断言夜间模式必须 `>= 4.5:1`，确保呈现真实的孤灯聚光锥与桌外暗角，而非灰蒙蒙一片。
  4. **V-03 3D 主舞台占比与几何指标**：自动查询 `.desk-stage canvas`、`[data-room-stage] canvas`、`[data-map-stage] canvas` 的实际 CSS 宽高与视口占比（`vh`），同时读取 WebGL `renderer.info`（draw calls、triangles、geometries、textures）与 `poster -> ready` 接替耗时。
  5. **V-05 交互动效实证采集**：在桌面端执行真实鼠标轨迹移动（从左上 `20%,25%` 缓移至右下 `80%,75%`）并截取两帧差异图，验证 3D 指针视差或 3D Tilt 确实生效（`parallaxDelta > 0`），再在 `reduced_motion="reduce"` 上下文中确认 `parallaxDelta === 0`。
  6. **自动拼图与机读简报**：输出 `compare_<view>_<time>.png`（左 V16、右 V17、顶部醒目标签与关键指标水印条）以及 `v17_audit_report.json` + `v17_audit_summary.md`。
- **建议 Codex 模型与强度**：`gpt-6.2-sol` + `medium`。
- **验收标准**：脚本在 V16 自对比时报错/告警 0，能正常输出拼图与全套 JSON 字段，且环境探针准确回报本机 Blender 版本、Node 版本与 Playwright 状态。

#### 完整执行提示词（11.1 · 发给本机 Codex）

> 请作为「立体手记」主力 3D 美术工程与前端执行引擎，执行 **V17 自动批次 A · 小阶段 `11.1`：搭建 V17 反保守视觉反差验收引擎（`tools/v17_visual_audit.py`）与环境探针**。
>
> 请严格按以下步骤推进：
> 1. 执行 `git fetch origin`，确认 `origin/antigravity/redesign` 为最新，并从中切出全新工作分支 `codex/v17-immersion`（严禁触碰 `main` 与 `antigravity/redesign`）。同时探测本机 `blender --version`、`node -v`、`python3 --version` 与 Playwright Chromium 可用性，并把本机环境清单写入 `交付/V17_视觉验收/env_probe.json`（若未安装 Blender 4.0+，按总流程先尝试零费用安装官方 Blender 4.0+，若受阻则立即如实回报 `BLOCKED`）。
> 2. 将当前 V16 源码在 `site/` 构建一份静态基线副本解压或复制到临时目录（如 `版本快照/回退预览/V16基线/`，确保不入 git），供后续所有 V17 阶段做同机位 V16 vs V17 实机对照。
> 3. 新增 `tools/v17_visual_audit.py`（严禁放入 `site/public/`），实现以下全部功能：
>    - 接收 `--stage`、`--baseline-url`、`--candidate-url`、`--out`、`--routes`、`--check-parallax`、`--strict-delta` 参数；
>    - 自动采集 `1440×900 @2x`（午后日光 `15:30`、琥珀黄昏 `17:45`、深夜孤灯 `22:00`）及 `390×844 @3x`（日光/深夜）的 V16 与 V17 同机位截图，并自动合成左右并排带顶部标题与定量指标条的对比图 `compare_*.png`；
>    - 用 Pillow 计算 `V-01`（感知差异率 / `1 - SSIM` 近似结构差异）、`V-02`（夜间 `P95 / max(P10, 8)` 明暗动态比）、`V-03`（3D Canvas 占视口高度比 `vh`）、`V-05`（鼠标左→右移动前后画布像素差分以实证 3D 视差生效，并在 `prefers-reduced-motion: reduce` 下实证归零）；
>    - 集成调用 `tools/site_audit_routes.py` 回归检查，同时断言 `consoleErrors === 0`、`pageErrors === 0`、`externalRequests === 0`、`firstVisitAudioRequests === 0`、`overflowX === 0`；
>    - 输出 `v17_audit_report.json` 与 `v17_audit_summary.md`。
> 4. 对当前 V16 进行一次干跑测试验证脚本零报错运行完毕，保存快照 `V17_11_1_反差验收引擎`，提交并推送至 `codex/v17-immersion`。
> 5. **⏸️ 模型切换自动停顿**：因下一段 `11.2 ~ 11.4` 需切换为 **`gpt-6.2-astra / high`**，请在此**立刻自动停止**，按总流程标准模板提醒作者手动切换模型，待作者回复「继续」后再开始 `11.2`。

---

### 小阶段 11.2：Blender 4.x 程序化重建「深暖胡桃木电影书房桌面 + 实体手作静物群」

- **阶段定位**：V16 的 `site/public/v14/desk.glb` 桌面几何过于简素（几乎是一块平滑矩形板加稀疏块体），单靠 CSS 调色永远无法生出电影级的木作厚重感与真实器物反光。本阶段编写**100% 可复现、零外部付费版权依赖的 Blender 4.x Python 建模脚本** `tools/blender/build_v17_desk_assets.py`，彻底重建具有「真实胡桃木拼板倒角、木作桌面缝隙、拉丝黄铜镇纸、复古墨水瓶与镀金钢笔、压花朱砂蜡封信笺、木质笔搁与精工布面台灯灯罩」的电影书房桌面环境。
- **涉及文件与资产**：
  - 新增离线可复现脚本：`tools/blender/build_v17_desk_assets.py`、`tools/blender/v17_pbr_materials.py`
  - 资产输入（只读参考锚点与坐标系）：`site/public/v14/desk.glb`、`site/public/v14/layers.json`
  - 新增构建产物（存入独立版本目录，绝不破坏 `v14/` 回退）：`site/public/v17/desk-room-env.blend`（留存在 `tools/blender/cache/`，**严禁进入 `site/public/`**）、`site/public/v17/desk-v17.glb`、`site/public/v17/layers-v17.json`
- **关键 Blender 3D 建模与美术规格（大刀阔斧质感细则）**：
  1. **坐标系与交互锚点绝对兼容**：
     - 读取 `site/public/v14/layers.json` 中的 `wide` 与 `narrow` 基准视锥与锚点世界坐标（`hinge: [-0.1424, 0.0290, 0.1844]`、`board: [-0.1302, 0.0958, -0.2593]`、`deskContact: [-0.1424, 0.0, 0.1844]`），确保所有新加静物严格避开中心手记开合扫掠体积、点击热区与 390 窄屏文字安全区；
     - 允许在 `layers-v17.json` 中适度优化机位俯角（例如将 `wide` 相机略微降低高度并拉出更有纵深感的 `~26°–31°` 书房坐姿视角，而非呆板平俯拍），同时重新精确导出对应的新 `anchors.*.pixel` 投影坐标，使 Three.js 与 DOM 热点严丝合缝。
  2. **深暖美国黑胡桃木拼板桌面（Walnut Plank Desk）**：
     - 不再是一块单面贴图平板，而是由 5 块带 `1.8mm` 微倒角（Bevel Modifier, 3 segments）的实木拼板拼接而成，板间保留 `0.8mm` 真实微凹木缝（在斜射窗光下会形成极具高级感的细长光影线）；
     - 使用程序化多层节点材质（Noise + Wave + Voronoi 导管微孔）合成胡桃木纹理：主色深暖褐 `#3a261a` ~ `#543928`，Roughness `0.36 ~ 0.58` 随木纹导管变化，带 `Clearcoat 0.12` 模拟手工木蜡油温润哑光包浆，绝不做廉价镜面塑料漆！
  3. **桌面四角与远景「实体器物静物群」（电影感 + 纸艺微缩感双重拉满）**：
     - **左上/远景台灯底座与亚麻褶皱灯罩（`DeskLamp_V17`）**：实木底座 + 黄铜立杆弯曲鹅颈 + 带真实细微褶皱几何的温润粗麻布灯罩，夜晚透光时呈现真实次表面暖琥珀漫射（Subsurface / Translucent BSDF），成为画面视觉锚点；
     - **右上方「手绘立体纸雕远景窗格剪影框 / 木质文具托盘」**：胡桃木掏空浅托盘（带倒角内壁），内放一枚**拉丝老黄铜圆柱镇纸**（Metallic `0.94`、Roughness `0.26`、精细圆周拉丝各向异性高光）与一支**黑檀木笔杆 + 黄铜笔尖沾水钢笔**；
     - **左上方「牛皮纸信封 + 朱砂火漆印章 + 干花压花纸签」**：厚纸板叠放信封（倾斜 `11°`，可见清晰多层纸边缘与软投影）、一枚高浮雕立体朱砂红火漆印章（`#922f24`，微光泽蜡质 Roughness `0.32`）；
     - **桌沿近景虚化暗示**：桌面最前端带实木包边倒角与微暗景深，强化「访客正坐在书桌前低头翻看」的第一人称沉浸代入感。
  4. **严格面数与体积纪律**：所有桌面与静物网格导出前执行合理减面与法线烘焙，确保 `desk-v17.glb` 在未开启 Draco 前原始几何干净利落、总三角形数控制在 `45k ~ 75k` 区间（桌面高精而不卡顿），严禁无意义的百万面冗余细分。
- **建议 Codex 模型与强度**：**`gpt-6.2-astra` + `high`**。
- **验收标准**：Blender 离线白模/材质审视渲染图（1440 日/夜各 1 张保存到 `交付/V17_视觉验收/11_2_blender_desk_*.png`）肉眼可见清晰的胡桃木拼板缝、黄铜金属高光、火漆印厚度与台灯实体质感；`desk-v17.glb` 可被 Three.js `GLTFLoader` 无报错解析，包含全部必需静态深度节点。

#### 完整执行提示词（11.2 · 发给本机 Codex）

> 请执行 **V17 自动批次 A · 小阶段 `11.2`：Blender 4.x 程序化重建深暖胡桃木书房桌面与实体手作静物群**。
>
> 请先读取 `site/public/v14/layers.json` 与 `site/src/desk/a24-hybrid-renderer.mjs` 了解现有节点命名、相机投影矩阵与 `staticDepthNodes` 依赖机制，然后严格按卷一 `11.2` 规范执行：
> 1. 编写可复现的 Blender Python 模块 `tools/blender/v17_pbr_materials.py` 与 `tools/blender/build_v17_desk_assets.py`（严禁放入 `site/public/`，临时 `.blend` 仅存 `tools/blender/cache/` 并写入 `.gitignore` 避免污染仓库）：
>    - 导入参考坐标系（以 `v14/desk.glb` 既有 `Book_Pivot` / `P110_Card_Hinge` 空间位置为绝对基准，禁止静物侵入书本开合包络区与点击热区）；
>    - 重建 5 块实木拼板带 `1.8mm` 倒角与 `0.8mm` 木缝的深暖黑胡桃木桌面（手工木蜡油包浆材质：Roughness `0.36~0.58`、Clearcoat `0.12`、多层木纹导管凹凸）；
>    - 在桌面安全视觉区精细建模并摆放实体静物群：实木黄铜鹅颈亚麻褶皱台灯（`DeskLamp_V17`）、胡桃木掏空文具托盘、拉丝老黄铜镇纸（Metallic `0.94`）、黑檀木黄铜尖钢笔、倾斜 `11°` 的多层牛皮纸信封 + 立体朱砂火漆印（`#922f24`）+ 手工切纸干花书签；
>    - 在 `layers-v17.json` 中导出升级后的 `wide`（更具沉浸坐姿纵深的自然透视视角）与 `narrow` 相机参数及重新投影校准的精确 `anchors` 像素坐标。
> 2. 导出 `site/public/v17/desk-v17.glb`（不含未完成的书本替换部分，或与旧书本临时装配验证）并运行 Blender Cycles 离线预检渲染两张检查图 `交付/V17_视觉验收/11_2_blender_desk_day.png` 与 `11_2_blender_desk_night.png`，自检无穿模、无漂浮悬空（所有静物精确贴地形成 Contact Shadow）、无塑料反光。
> 3. 保存快照 `V17_11_2_胡桃木桌面静物`，提交推送至 `codex/v17-immersion`（与 `11.3` 同为 `gpt-6.2-astra / high`，免切换直接自动连续进入 `11.3`）。

---

### 小阶段 11.3：Blender 4.x 重塑「布面精装立体手记本 + 24 层手工毛边纸叠 + Pop-up 纸雕折页」

- **阶段定位**：手记本是整站灵魂 C 位。V16 的书本在近看时依然显得薄、平、边缘生硬。本阶段将书本本身重塑为**「能一眼看出手工精装份量与立体纸雕工艺」的艺术品级核心主角**：真圆弧布纹精装封壳、24 层错落微翘的手工毛边纸页切口、深凹自然弯曲的装订书沟、双色编织垂坠丝带书签、以及右页卡片区极具「Pop-up 立体书」辨识度的**多层切纸阶梯浮雕纸艺卡片（保留 `P110_Card_Hinge` 与 `Book_Pivot` 零破坏兼容）**。
- **涉及文件与资产**：
  - 新增：`tools/blender/build_v17_hero_book.py`
  - 更新装配产出：`site/public/v17/desk-v17.glb`（合入最终重塑的 `Book_Pivot` 与 `P110_Card_Hinge` 精装立体手记本）
- **关键几何与纸艺工艺规格**：
  1. **圆脊布面精装书壳（Linen Hardcover）**：
     - 书壳厚度提升至真实精装 `3.2mm`，采用苔松深绿（`#283d30`）或深亚麻暖褐粗纺布纹材质（带程序化经纬编织法线 + 轻微边缘磨损包浆），书脊边缘做精细压凹槽（French Groove）与黄铜包角护片（4 枚极细致的微斜角拉丝黄铜护书角，在斜阳和夜灯下反射出点睛的金属高光线）。
  2. **真弯曲书页与 24 层手工毛边纸叠（Stacked Deckle Pages）**：
     - 告别平直长方体块！左右翻开的书页采用真实物理拱形贝塞尔曲线（从书脊中心深凹下陷 → 中段优雅微拱 → 外侧切口轻盈落回书壳），两侧页块由多层错落 `0.2mm~0.4mm` 阶梯切口几何 + 细腻横纹纸叠 Bump 构成，在侧光下每一层纸缘都能拉出丝绸般的明暗条纹。
  3. **Pop-up 立体纸艺卡片机关（挂载于 `P110_Card_Hinge`）**：
     - 右页的实体交互卡片不再是紧贴纸面的单层薄片，而是由 **3 层不同厚度的镂空切纸叠层（底座卡纸 + 中层拱门纸雕剪影 + 前景正文卡片与折痕折脚）** 组成！
     - 当 `P110_Card_Hinge` 在关闭/静止状态时，卡片与纸雕之间自带 `1.5mm` 真实立体缝隙与清晰切纸暗影；当悬停微翘（`8°~14°`）或点击翻开（`0° → 64°+`）时，底层 V 型纸艺撑脚随之立体立起，像打开一本珍藏版立体书！
  4. **双层立体编织丝带书签**：
     - 从书脊顶端探出两条自然垂落到胡桃木桌面的编织丝带（一条深朱砂红、一条原麻金褐），尾部剪出经典燕尾缺口（V-notch），并保留独立命名节点 `Ribbon_Bookmark_Primary` / `Ribbon_Bookmark_Secondary`，供阶段 `12.3` 在 Three.js 中驱动极柔和的微风/互动摆动。
  5. **节点命名与程序接口零破坏**：
     - 必须保留原 `a24-hybrid-renderer.mjs` 识别的所有关键节点名（`Book_Pivot`、`P110_Card_Hinge` 以及全部静态遮挡代理集合），确保无缝切换与零异常。
- **建议 Codex 模型与强度**：**`gpt-6.2-astra` + `high`**。
- **验收标准**：产出 2 张微距特写检查图（`交付/V17_视觉验收/11_3_book_closeup_day.png` 与 `11_3_book_popup_angle.png`），清晰展现黄铜包角、拱形书沟、多层毛边纸叠、V 型纸艺折层与双丝带书签；合入后的 `site/public/v17/desk-v17.glb` 体积可控（目标 `< 2.8 MB` 未压前，后续 17.1 再做 Draco 精压）。

#### 完整执行提示词（11.3 · 发给本机 Codex）

> 请执行 **V17 自动批次 A · 小阶段 `11.3`：Blender 4.x 重塑布面精装立体手记本、24 层毛边纸叠与 Pop-up 纸雕卡片机关**。
>
> 请严格按卷一 `11.3` 规范实现 `tools/blender/build_v17_hero_book.py` 并装配产出完整的 `site/public/v17/desk-v17.glb`：
> 1. 严格保持 `Book_Pivot` 与 `P110_Card_Hinge` 两个核心骨骼节点的精确局部坐标系与旋转轴（`X` 轴翻起与原逻辑一致），绝不破坏既有开卡与点击射线命中逻辑；
> 2. 精细建模精装手记本主体：
>    - `3.2mm` 厚深苔松绿粗纺布面硬壳封面 + 书脊压凹槽（French Groove）+ 四角超细致拉丝黄铜护书包角；
>    - 左右真实拱形曲线翻页页面 + 24 层错落毛边切口纸叠（Deckle Stacked Edges）+ 左页压凹手工边框与复古书票印记几何微浮雕；
>    - 挂载于 `P110_Card_Hinge` 下的 **3 层 Pop-up 纸雕卡片组件**（底层暖棉卡座 + 中层精细切纸镂空窗景浮雕 + 顶层主卡片与 V 型折脚），静置时即带立体分层阴影，旋转翻起时展现真实立体书弹出结构；
>    - 两条从书脊垂落至胡桃木桌面的燕尾编织丝带书签，独立命名为 `Ribbon_Bookmark_Primary`（朱砂红）与 `Ribbon_Bookmark_Secondary`（原麻金褐）。
> 3. 将手记本与 `11.2` 的胡桃木书房桌面/静物群无穿模装配导出为 `site/public/v17/desk-v17.glb`，同步更新 `site/public/v17/layers-v17.json`。
> 4. 用 Blender Cycles 渲染两张书本斜角微距检查图保存到 `交付/V17_视觉验收/11_3_book_closeup_day.png` 与 `11_3_book_popup_angle.png`（验证翻起 `32°` 时 Pop-up 折层完全不穿模且纸艺投影犀利优雅）。
> 5. 保存快照 `V17_11_3_精装立体手记`，提交推送至 `codex/v17-immersion`（与 `11.4` 同为 `gpt-6.2-astra / high`，免切换直接自动连续进入 `11.4`）。

---

### 小阶段 11.4：Blender Cycles + AgX **5 时段电影戏剧光影全套重烘（窗棂斜阳 × 深夜孤灯聚光锥）**

- **阶段定位**：**全卷最决定「第一眼惊艳度」的一刀！** V16 之所以不够立体，根本原因在于底板光照太平均、太像影棚无影灯。本阶段编写 `tools/blender/bake_v17_plates.py`，在 Blender 4.x Cycles（高采样 + OpenImageDenoise + AgX Punchy / Medium High Contrast 色调映射）下，把 5 个真实时段（**晨光 `dawn` / 正午 `noon` / 午后斜阳窗棂 `afternoon` / 琥珀黄昏长影 `dusk` / 深夜孤灯聚光锥 `night`**）烘焙成极具电影摄影感的高清 `plate` 与 `poster` 资产，存入 `site/public/v17/plates/`。
- **涉及文件与产出**：
  - 新增：`tools/blender/bake_v17_plates.py`
  - 新增高清 WebP 资产（独立于 `v14/`，零破坏旧回退）：
    - `site/public/v17/plates/plate-{dawn,noon,afternoon,dusk,night}-{wide,narrow}.webp`（桌面 `wide` 目标 `2480×1334` 级超清、窄屏 `narrow` `1086×960` 级超清）
    - `site/public/v17/plates/poster-{dawn,noon,afternoon,dusk,night}-{wide,narrow}.webp`
    - 同步生成与 5 时段严格同源的实时光源参数表 `site/public/v17/lighting-v17.json`（让实时 Three.js 书本与静态 Cycles 底板色温/方向/阴影角度误差 `< 1.5%`，彻底杜绝贴片感！）
- **5 时段戏剧光影电影布光表（严禁平庸无影光）**：
  1. **`afternoon`（默认首屏王牌光影 · 15:30 午后窗棂斜阳）**：
     - 在桌外左上方架设实体木质格子窗遮光板（Window Mullion Gobo）+ 几片微透光树叶枝桠遮罩，使用低角度高方向性暖阳区域光（太阳方位角 `-42°`、仰角 `34°`、色温 `4400K`），在深暖胡桃木桌面与精装书页上投出**清晰柔和的斜向窗棂光斑与斑驳树影**！
     - 天光补光使用微冷的青灰漫射（`7800K`、低强度），制造经典电影冷暗部 × 暖受光面（Warm Key / Cool Fill）高级反差。
  2. **`dusk`（17:45 琥珀黄昏长影）**：
     - 太阳压低至仰角 `16°`、色温 `3100K` 熔金琥珀色，拉出极具叙事感的长条斜影，同时台灯微亮起 `30%` 暖橘底光，呈现「暮色将至、初掌灯火」的电影时刻。
  3. **`night`（22:00 深夜孤灯聚光锥 · 强 Chiaroscuro 王牌）**：
     - 关闭所有室外日光，仅保留极微弱窗外月青色边缘轮廓光（Rim Light，`9500K` 极低强度勾勒黄铜镇纸与木桌边缘）；
     - 点亮 `DeskLamp_V17` 内部暖钨丝聚光灯（`2650K` 琥珀暖黄 + IES/Spot 锥角约束 + 亚麻灯罩次表面透光），在手记本区域形成一圈**温暖明亮、焦糖色柔和衰减的台灯聚光池**，桌面外围则自然沉入深邃静谧的暗胡桃木阴影中（严格满足 `V-02` 明暗动态比 `≥ 4.5:1`）。
  4. **`dawn`（07:00 清晨薄雾淡金）**与 **`noon`（12:30 澄明高光影）**：各具鲜明角度与色温层次，彻底告别 5 时段长得差不多的问题。
- **建议 Codex 模型与强度**：**`gpt-6.2-astra` + `high`**。
- **验收标准**：全套 20 张 WebP 生成完毕，每张清晰无噪点、无色带断层，总计体积经高质量 WebP（`quality=86`）压控在合理区间（`< 2.4 MB`）；`afternoon` 与 `night` 经 `v17_visual_audit.py` 实测 `V-02` 明暗比全部达标且肉眼呈现杂志摄影封面级质感。

#### 完整执行提示词（11.4 · 发给本机 Codex）

> 请执行 **V17 自动批次 A · 小阶段 `11.4`：Blender Cycles + AgX 五时段电影戏剧光影全套重烘（窗棂斜阳 × 深夜孤灯聚光锥）**。
>
> 请编写 `tools/blender/bake_v17_plates.py` 并运行离线渲染，严格落实卷一 `11.4` 电影布光方案：
> 1. 在场景桌外左上方建立实体木格窗棂遮光 Gobo 与稀疏树影枝叶网格，为 `dawn / noon / afternoon / dusk / night` 五个时段分别配置高反差、有鲜明主副光冷暖对比的 Cycles 物理布光（AgX Color Management + `Medium High Contrast` Look + OpenImageDenoise）；
>    - **`afternoon`**：`34°` 仰角 `4400K` 暖阳穿过窗棂与树影斜射胡桃木桌面，搭配微冷 `7800K` 暗部天光补光；
>    - **`dusk`**：`16°` 熔金长影（`3100K`）+ 台灯初亮 `30%` 暖光；
>    - **`night`**：关闭日光，点亮 `DeskLamp_V17` `2650K` 暖黄聚光锥 + 亚麻灯罩透光次表面暖晕 + 极微弱 `9500K` 窗外月光金属边缘轮廓光，确保纸面高光与桌外暗角形成强烈电影级明暗比（`≥ 4.5:1`）；
> 2. 按 `layers-v17.json` 精确机位分别渲染 `wide`（高分辨率主画幅）与 `narrow` 的 `plate`（不含实时可动书本/仅留静物与桌面真实投影）与 `poster`（含完整静置书本，供首帧零闪烁与 WebGL 禁用降级展示），转为高质量 WebP 存入 `site/public/v17/plates/`；
> 3. 同步导出 `site/public/v17/lighting-v17.json`，记录每个时段实时 Three.js 需匹配的主光方向、颜色、强度、聚光锥参数与暗角曲线，保证实时书本与重烘底板无缝咬合、无接缝色差；
> 4. 将 5 时段 `wide` `poster` 拼成一张预览总览图保存至 `交付/V17_视觉验收/11_4_five_clocks_overview.png` 供审视。保存快照 `V17_11_4_五时段电影重烘`，提交推送至 `codex/v17-immersion`。
> 5. **⏸️ 模型切换自动停顿**：因下一阶段 `12.1` 需切换为 **`gpt-6.2-sol / high`**，请在此**立刻自动停止**，提醒作者手动切换模型，待作者回复「继续」后再进入 `12.1`。

---

## Phase 12 · 首页实时 3D 沉浸引擎、动态光影大气与纸雕触感交互

### 小阶段 12.1：首页实时渲染器全面接入 V17 资产 + 平滑阻尼 3D 指针微视差机位

- **阶段定位**：把 Phase 11 打造的 `desk-v17.glb`、`layers-v17.json` 与 5 时段电影底板正式接入 `site/src/desk/a24-hybrid-renderer.mjs` 与 `site/src/desk/home-scene.js`，并加入**立刻赋予画面“活空间纵深”的 3D 指针微视差机位（Damped Pointer Parallax）**——访客鼠标在桌面上轻轻扫过时，前景精装书本、立体纸雕卡片、黄铜镇纸与底层胡桃木桌面产生自然且克制的真实三维视差位移，瞬间打破“这是一张静态背景图”的错觉。
- **涉及文件**：
  - 修改：`site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/a24-media-b1.mjs`、`site/src/desk/a22-poster.mjs`、`site/src/desk/home-scene.js`、`site/src/desk/DeskHome.jsx`
- **关键图形与工程架构规格**：
  1. **V17 主通道 + V14 零损熔断回退**：
     - 默认优先加载 `v17/layers-v17.json`、`v17/desk-v17.glb` 与 `v17/plates/`（根据当前时钟 5 档无缝选择或平滑混色过渡，不再仅限日/夜 2 张底板！）；
     - 若任意 `v17/` 资源 404 或异常，自动无感降级回 `v14/` 旧通道，确保故障注入场景 100% 永不白屏。
  2. **混合底板 + 实时 3D 层的同步微视差算法（零穿帮防撕裂）**：
     - 桌面端（`fit === 'wide'` 且非 `prefers-reduced-motion`）监听容器指针坐标归一化为 `nx, ny ∈ [-1, 1]`；
     - 采用指数阻尼平滑（`lerp` 系数 `1 - Math.exp(-dt * 6.5)`）驱动相机围绕 `anchor.target` 做极克制的真实三维偏转（水平偏角 `±2.4°`、俯仰偏角 `±1.5°`、微平移 `±0.014m`）；
     - **核心防穿帮设计**：底板平面（Plate Backdrop）放置于真实桌深平面并同步微幅缩放 `1.045×` 随相机逆向补偿投影，使实时书本底影与底板桌面接触缝全程零滑移、零露黑边！
  3. **热区与射线拾取实时同步**：
     - 每次微视差更新 `view.matrixWorld` 后，DOM 锚点标签位置（如续读按钮、卡片提示）仅在阈值变动时通过 CSS `transform: translate3d(...)` 轻同步，射线拾取（Raycaster）直接使用实时相机矩阵，保证点击 100% 指哪打哪。
  4. **按需节能帧循环（Demand Frames）**：
     - 当鼠标静止且阻尼残差 `< 0.0002`、且无动画播映时，自动降频或休眠 WebGL 渲染，不空转烧电；移动鼠标/切换时段/悬停物件立即唤醒 60fps 丝滑响应。
- **建议 Codex 模型与强度**：`gpt-6.2-sol` + `high`。
- **验收标准**：在 1440 下通过 `v17_visual_audit.py --check-parallax` 证实鼠标左右移动产生清晰 3D 视差像素偏移且无任何黑边露出；`prefers-reduced-motion: reduce` 下视差严格归零；`npm run build` 0 告警、0 控制台报错。

#### 完整执行提示词（12.1 · 发给本机 Codex）

> 请执行 **V17 自动批次 A · 小阶段 `12.1`：接入 V17 电影书房资产、五时段底板同步与平滑阻尼 3D 指针微视差机位**。
>
> 请先通读 `site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/a24-media-b1.mjs`、`site/src/desk/a22-poster.mjs` 与 `site/src/desk/home-scene.js`，然后严格按卷一 `12.1` 规范升级：
> 1. 接入 `site/public/v17/` 资产通道（`layers-v17.json`、`desk-v17.glb`、5 时段 `plates/*.webp` 与 `lighting-v17.json`），支持 `dawn / noon / afternoon / dusk / night` 全 5 时段真实底板与实时光源自动对齐（保留任意异常时自动回退至 `v14/` 的安全熔断）；
> 2. 在桌面宽屏模式下实现平滑阻尼 3D 指针微视差机位（水平 `±2.4°`、俯仰 `±1.5°`，指数阻尼 `6.5`），并通过精确深度平面投影与 `1.045×` 安全边距消除一切露边或书本底影漂移穿帮；
> 3. 确保实时相机矩阵同步驱动 Raycaster 点击拾取与 DOM 锚点定位，且指针静止收稳后自动停帧节能；在 `prefers-reduced-motion: reduce` 或窄屏触控模式下自动关闭视差；
> 4. 运行 `npm run build` 与 `python3 tools/v17_visual_audit.py --stage 12.1 --check-parallax ...`，确认 V16 vs V17 视觉差异率 `V-01 ≥ 18%`、夜间明暗比 `V-02 ≥ 4.5:1`、视差位移实测有效、0 报错 0 外链。保存快照 `V17_12_1_实时接入与微视差`，提交推送至 `codex/v17-immersion`。
> 5. **⏸️ 模型切换自动停顿**：因下一阶段 `12.2`（GLSL 动态光影与浮尘）需切换为 **`gpt-6.2-astra / high`**，请在此**立刻自动停止**，提醒作者手动切换模型，待作者回复「继续」后再进入 `12.2`。

---

### 小阶段 12.2：自定义 GLSL 动态窗棂光斑（Window Gobo）、3D 光束浮尘粒子与夜灯聚光锥氛围

- **阶段定位**：有了电影级静态重烘底板和 3D 视差，如果画面上还有一层**活生生、会呼吸的自然光影微动态**——白天是微风拂过窗外树影带来的斜向斑驳光斑与光束中极细腻的金色尘埃缓慢漂浮，夜晚是温暖台灯投下的丝绒聚光晕与边缘沉静呼吸——整个书桌瞬间就会产生「电影长镜头」般的灵魂沉浸感。
- **涉及文件**：
  - 新增：`site/src/desk/v17-atmosphere.mjs`（独立模块，封装动态光影 Gobo Shader、3D 浮尘粒子与夜灯体积光锥，统一管理 `dispose()` 零泄漏）
  - 修改：`site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/desk-home.css`
- **关键 Shader 与粒子视觉规格（克制、真实、电影级）**：
  1. **动态窗棂与树影 Gobo 投影层（日间 `dawn / noon / afternoon / dusk`）**：
     - 在书本与桌面表层上方 `2mm` 叠加一层极轻量的自定义 `ShaderMaterial`（`AdditiveBlending` / `MultiplyBlending` 精细调和，深度写入 `depthWrite: false`），用多层 Simplex/正弦叠加模拟窗外微风吹动树叶在斜阳窗格光斑上的极其柔和的慢速摇曳（周期 `9s ~ 14s`，幅度克制，绝不晃眼干扰阅读文字！）。
  2. **光束 3D 微尘粒子（`THREE.Points` Dust Motes）**：
     - 仅在受光锥体积区域内散布 `42` 颗程序化软圆形散景粒子（桌面高配模式；低配 `low` 质量或 `390` 窄屏自动减至 `0` 或 `16` 颗，减动效模式完全隐藏）；
     - 粒子尺寸极细腻（`2.5px ~ 5.5px` 柔焦边缘）、低透明度（`0.12 ~ 0.28`）、带极缓慢的布朗飘移与进出光束时的平滑渐隐，形成令人屏息的午后书房静谧感。
  3. **夜晚台灯丝绒聚光锥与景深暗角（`night` 模式）**：
     - 从 `DeskLamp_V17` 灯罩口向手记中心投出一道极柔、带有微弱丁达尔空气散射感的暖琥珀体积光锥（定制菲涅耳软边缘锥体 Shader，无生硬几何边线），叠加 CSS 径向电影暗角（边缘深褐暖黑 `#140e0a`，而非死灰黑），让夜读感瞬间直逼顶级桌面游戏与电影场景。
  4. **性能与显存零妥协**：
     - 所有新增粒子、Shader、纹理全部纳入 `v17-atmosphere.mjs` 的 `dispose()` 清单，切换路由时 GPU 资源 100% 彻底释放；动态氛围刷新率限幅在稳定低开销 `30fps` 合成节拍（交互视差与翻卡时瞬时满血 `60fps`）。
- **建议 Codex 模型与强度**：**`gpt-6.2-astra` + `high`**。
- **验收标准**：1440 日光与夜间截屏呈现一眼可辨的温暖光束、斑驳窗影与电影暗角层次；无白雾糊屏、无喧宾夺主噪点；`prefers-reduced-motion: reduce` 下冻结为优美静态光影且零额外耗电。

#### 完整执行提示词（12.2 · 发给本机 Codex）

> 请执行 **V17 自动批次 A · 小阶段 `12.2`：实现自定义 GLSL 动态窗棂光斑（Window Gobo）、3D 光束微尘粒子与夜灯丝绒聚光锥**。
>
> 请严格按卷一 `12.2` 规范新建 `site/src/desk/v17-atmosphere.mjs` 并集成至 `site/src/desk/a24-hybrid-renderer.mjs`：
> 1. **日间窗影慢曳 Gobo Shader**：为 `dawn / noon / afternoon / dusk` 叠加贴合桌面与书页的斜向柔和树影摇曳光斑（周期 `9s~14s`，极其柔和细腻，保证手记文字对比度仍 ≥ WCAG AA 4.5:1）；
> 2. **光束 3D 浮尘粒子**：在斜阳或台灯光束路径中布置 `42` 颗极柔和散景微尘（自定义柔圆点片元 Shader、低透明度 `0.12~0.28`、慢速布朗漂浮），在低质量模式与 `prefers-reduced-motion: reduce` 下自动关闭；
> 3. **深夜台灯体积光锥 + 电影级暖暗角**：在 `night` 时段于 `DeskLamp_V17` 灯口下方渲染菲涅耳边缘柔化的琥珀暖光锥，并配合 `desk-home.css` 的深胡桃暖暗角，让手记页面成为暗夜里唯一温暖发光的舞台焦点；
> 4. 完整实现 `dispose()` 清理所有自定义几何与 Shader 材质，验证切出首页后无 WebGL 泄漏。运行 `npm run build` 与 `tools/v17_visual_audit.py --stage 12.2 ...`，保存快照 `V17_12_2_动态光影大气`，提交推送至 `codex/v17-immersion`。
> 5. **⏸️ 模型切换自动停顿**：因下一阶段 `12.3` 需切换为 **`gpt-6.2-sol / high`**，请在此**立刻自动停止**，提醒作者手动切换模型，待作者回复「继续」后再进入 `12.3`。

---

### 小阶段 12.3：实体手记悬停 Pop-up 折纸微翘预演 + 丝带书签物理微摆 + 静物高光交互

- **阶段定位**：光影立体了，手一碰上去必须立刻有**「摸到真实厚纸与布面书签」的物理回应**。本阶段在 `a24-hybrid-renderer.mjs` 与 `home-scene.js` 中打通立体纸艺微物理反馈：当指针悬停或键盘聚焦到手记卡片时，多层 Pop-up 折纸卡片优雅微翘抬起 `10°~14°`，底层纸艺切影同步拉长柔化，同时燕尾丝带书签微微轻晃，配合已有的（仅在用户主动开启声音后触发的）极轻纸页沙沙声。
- **涉及文件**：
  - 修改：`site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/home-scene.js`、`site/src/desk/DeskHome.jsx`
- **关键微物理交互规格**：
  1. **弹簧阻尼折纸微翘（Spring-Damped Pop-up Hover）**：
     - 取代生硬的线性补间，对 `P110_Card_Hinge` 采用临界阻尼二阶弹簧模型（`stiffness = 180, damping = 22`）：悬停或焦点落入开卡区时，卡片优雅掀起 `11°`，中层 Pop-up 切纸拱门随之立起展现立体层次，下方实时阴影向书沟方向拉开柔和的接触投影；离开时带极细腻的一丝纸张回弹落回纸面。
  2. **双丝带书签物理微摆**：
     - 对 `Ribbon_Bookmark_Primary` 与 `Ribbon_Bookmark_Secondary` 施加基于鼠标水平速度与正弦微风的温和尾端摆动（角度限制在 `±1.8°`，绝不鬼畜抖动），赋予实体手工书极其真实的生命感。
  3. **桌面黄铜镇纸/台灯微光响应**：
     - 指针掠过台灯开关区或时钟切换时，台灯暖度过渡采用真实钨丝灯丝预热曲线（先微红橙再亮暖黄，`320ms` 丝滑过渡），严守首访静音原则（未开声音前 `0` 音频请求）。
  4. **完整无障碍与触控兼容**：
     - 键盘 `Tab` 聚焦至「打开手记」按钮时，同步触发与鼠标悬停完全一致的 3D 卡片微翘预演，让键盘访客也能感受立体纸艺回应。
- **建议 Codex 模型与强度**：`gpt-6.2-sol` + `high`。
- **验收标准**：Playwright 模拟悬停与键盘聚焦手记按钮前后对比截图，肉眼清晰可见 Pop-up 卡片立体抬起与纸雕阴影变化；`P110` / `P105` 往返焦点与滚动回归 100% 通过。

#### 完整执行提示词（12.3 · 发给本机 Codex）

> 请执行 **V17 自动批次 A · 小阶段 `12.3`：实现实体手记悬停 Pop-up 折纸微翘弹簧物理、丝带书签微摆与灯丝暖光过渡**。
>
> 请按卷一 `12.3` 规范升级 `site/src/desk/a24-hybrid-renderer.mjs`、`site/src/desk/home-scene.js` 与 `site/src/desk/DeskHome.jsx`：
> 1. 为 `P110_Card_Hinge` 引入二阶弹簧阻尼物理模型（`stiffness=180, damping=22`）：无论鼠标悬停还是键盘聚焦至开卡入口，右页 3 层 Pop-up 立体卡片均柔和抬升至 `11°` 预演角度，实时刷新阴影贴图以呈现清晰的切纸抬升投影，失焦后自然柔缓回落；
> 2. 驱动 `Ribbon_Bookmark_Primary` / `Ribbon_Bookmark_Secondary` 随指针掠过与微风产生极克制（`±1.8°`）的丝带摆动；
> 3. 切换至深夜或黄昏时，为台灯光强赋予 `320ms` 钨丝渐暖曲线；在 `prefers-reduced-motion: reduce` 下所有弹簧与摆动直接静默锁定，零多余动画；
> 4. 严守首访静音（`firstVisitAudioRequests === 0`）。构建并通过 `tools/v17_visual_audit.py --stage 12.3` 抓取悬停前后对照帧保存至 `交付/V17_视觉验收/12_3_hover_popup_compare.png`。保存快照 `V17_12_3_纸艺微物理交互`，提交推送至 `codex/v17-immersion`。
> 5. **⏸️ 模型切换自动停顿**：因压轴阶段 `12.4` 需切换为 **`gpt-6.2-sol / medium`**，请在此**立刻自动停止**，提醒作者手动切换推理强度，待作者回复「继续」后再进入 `12.4`。

---

### 小阶段 12.4：首页入口「立体木牌与厚棉纸签」浮雕化 + 390/360 窄屏立面书案构图 + Gate A 视觉对照简报

- **阶段定位**：3D 书桌已臻电影级质感，此时首页周边的 DOM 导航、署名、入口卡片与窄屏布局绝不能还停留在旧的「扁平浅灰圆角框」，否则立刻把高级 3D 舞台拉低成普通网页。本阶段将首页所有 UI 控件升格为**「胡桃木牌 + 厚棉切纸书签 + 压凹黄铜细线」**立体器物语言，同步重塑 `390×844` 与 `360×740` 手机端的立面书案层次，并产出完整的 **《Gate A 视觉对照简报》** 交由作者与 Antigravity 联合拍板！
- **涉及文件**：
  - 修改：`site/src/desk/desk-home.css`、`site/src/desk/DeskHome.jsx`、`site/src/design-tokens.css`（新增 V17 深暖胡桃木与黄铜/朱砂立体纸艺扩展 Token，兼容全站既有 Token）
  - 新增简报：`交付/V17_GateA_首页电影级立体书桌_审核简报.md`
- **关键立体器物 UI 与 390 窄屏规格**：
  1. **V17 全站立体美学 Token 扩展（`design-tokens.css`）**：
     - 沉淀并命名 `--v17-walnut-deep: #1e1510`、`--v17-walnut-mid: #3a271b`、`--v17-walnut-warm: #583c2a`、`--v17-brass: #c8a258`、`--v17-brass-soft: rgba(200, 162, 88, 0.34)`、`--v17-cinnabar: #9e3b2e`、`--v17-deckle-paper: #faf4e8`、`--v17-paper-stack-shadow`（多层阶梯实纸叠影）、`--v17-card-lift-shadow`（立体悬停抬升投影）。
  2. **首页入口与顶部栏器物化（绝不遮挡书桌主角）**：
     - 顶部极简小署名与时钟/声音/搜索/场景设置按钮改为**半透暗胡桃磨砂木条 / 压凹黄铜边细牌**（白日温润半透暖棉纸、夜晚深琥珀暗木半透玻璃，对比度全检 ≥ 4.5:1）；
     - 首页三枚主入口（故事手记 / 六空间微缩屋 / 人物关系图板）与续读入口化身为**带有实体切角、多层纸边厚度阴影与微斜铜质别针/压纹图标的厚棉纸签**，悬停时沿 Z 轴轻抬 `3px` 并产生细腻高光边。
  3. **390×844 / 360×740 手机端「立面立体书案」重平衡**：
     - 上半屏以高质感 3D 书桌与精装手记特写占据视觉核心（无多余灰白留空），下半屏入口纸签叠落于深暖胡桃木渐变桌面延展区之上，形成「手机握在手里就是一方便携实木书案」的整体沉浸感；
     - 严格守住所有按钮触点 `≥ 44×44px`、`overflowX === 0`、零遮挡、零孤字换行。
  4. **Gate A 全景对照简报产出**：
     - 汇总 V16 vs V17 在 `1440`（午后/黄昏/深夜）与 `390`（午后/深夜）+ 悬停 Pop-up 预演共 **6 组并排原帧对比图**，列出 `V-01 ~ V-07` 七大否决铁律实测数据表、全部 8 个小阶段快照 SHA-256，以及全路线回归结果。
- **建议 Codex 模型与强度**：`gpt-6.2-sol` + `medium`。
- **验收标准**：全部 7 条视觉否决铁律 100% 绿灯；`V-01` 视觉变化幅度 ≥ 18%；`V-02` 夜间明暗动态比 ≥ 4.5:1；P110/P105/旧深链/无障碍/首访静音/0 报错 0 告警全绿；推送 `codex/v17-immersion` 并正式停在 **Gate A**！

#### 完整执行提示词（12.4 · 发给本机 Codex 收官批次 A 直达 Gate A）

> 请执行 **V17 自动批次 A 压轴阶段 · 小阶段 `12.4`：首页立体木牌与厚棉纸签 UI 升格、390/360 立面书案构图重塑与《Gate A 审核简报》产出**。
>
> 请严格按卷一 `12.4` 规范完成：
> 1. 在 `site/src/design-tokens.css` 扩充 V17 深暖胡桃木、拉丝黄铜、朱砂红漆与多层叠纸阴影 Token（保留既有变量完全兼容）；
> 2. 在 `site/src/desk/desk-home.css` 与 `site/src/desk/DeskHome.jsx` 中，将首页顶栏控件与三入口/续读按钮重构为实体切角厚棉纸签与温润木牌风格（随日/夜模式自动呼应书房光影，所有文字对比度 ≥ WCAG AA 4.5:1）；
> 3. 精雕 `390×844` 与 `360×740` 移动端书案构图：让 3D 精装手记与下方胡桃木延展纸签区无缝融为一体，彻底消灭生硬白底留空，确保所有交互控件 `≥ 44×44px` 且 `overflowX === 0`；
> 4. 运行 `npm run build`（验证 0 报错、0 条 `>500 kB` 告警），执行全量 `python3 tools/v17_visual_audit.py --stage 12.4 --strict-delta ...` 生成 6 组 V16 vs V17 同机位对比拼图（存入 `交付/V17_视觉验收/GateA/`）与全路线回归报告；
> 5. 编写《交付/V17_GateA_首页电影级立体书桌_审核简报.md》（含七大视觉否决铁律实测值、6 组对比图路径、Phase 11–12 全部快照 SHA-256），运行 `python3 tools/version.py save V17_GateA_电影立体首页`，提交并推送至 `origin/codex/v17-immersion`，**正式停在 Gate A**，把简报摘要与实测数字回报给作者，等待作者与 Antigravity 联合审定后再放行批次 B（卷二）。
