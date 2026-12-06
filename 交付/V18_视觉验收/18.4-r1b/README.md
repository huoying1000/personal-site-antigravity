# 18.4-r1b 返工 · 直纹纸与立体票证

[胡桃木桌面、14 件同源对照与 200% 局部](ephemera-sheet.webp) · [两槽 15° / 45° 实帧](material-review.webp) · [机器数据](metrics.json)

**等待作者看样，Gate 18 暂缓送审。** 卷一 SHA-256 为 `e45a2e80378d47eb3704809e0d19930abeb971e3e3a388533a577cb3de972e9a`。

| 项目 | 本轮实测 |
|---|---|
| 两槽材质 | `paper-laid` 用 Paper002。512 和 1024 两档 Color 可由官方 RGB 仅缩放并编码逐字节复得。Normal / Roughness 登记为 CC0 源 + `procedural laid-line overlay`，每 100 mm 平铺 100 道 1 mm 横纹和 4 道 25 mm 链线。纹深 0.018 / 0.035 mm，种子 1841202。两角度均可见横纹，两槽全部贴图最大接缝比 1.4244。 |
| 真实纸面 | 藏书票保留 0.4 mm 卡纸和 0.08 mm 压痕，近拍可见毛边、纸厚及接触阴影。票根使用棕色 Paper004，六孔穿过 0.3 mm 卡纸。桌面与三张局部均为 Blender 原帧，主灯 5200 K、35°。 |
| 墨色与变化 | 藏书票以群青和黛青交替，邮戳用胭脂（朱砂系）。按种子取 70–100% 墨载，邮戳断墨与注销线分别变化为 5、3、6、4 条。票根四式采用不同的尺寸、齿边和缺口数。 |
| 左右核对 | 14 对使用同一份 SVG 与同编号成品，逐对测散列。正式 WebP 的 10 件蓝／红墨样中，最低笔画核心对比 10.10:1，左侧线描为 8.47:1。右侧取不透明区域内缩 7 px 后的墨色核心亮度 P25 与纸色中位数。 |
| 文件预算 | 最终 14 件共 208,168 B。本卷上站合计 3,491,561 B / 3,500,000 B。长边保留 800 px，票证 WebP 从 85 调为 75。编入纹理的 Paper002 源微纹做了预滤及法线、粗糙度量化，帘纹间距与起伏参数保留。 |
| 可复现与回归 | 两次独立 Cycles 渲染的透明 RGBA 像素逐件一致，正式 WebP 解码后 OCR 检出 0 字符。素材测试 11/11，内容包 16/16，Edge 路由 14/14。160 份保护文件逐字节一致，构建告警、运行时控制台报错、外域请求均为 0。 |

色谱库正式文件在卷二落地。本轮按卷一已定色名采用局部渲染用 sRGB 取值，逐件可查 [墨色与用料](renders.json)。[材质参数及散列](material-review.json) · [14 对及三张局部的源帧散列](pairing.json) · [OCR 回执](ocr.json)

## 复跑

运行 PowerShell，使用本机已安装的 Blender 4.5.17 路径。为独立验证在 D 盘指定一份新的 `V18_BLENDER_TEMP`，从头生成该次掩模与两份原帧。断点续跑可通过 `bake --id <id>` 补齐单张。

```powershell
. ./tools/v18_env.ps1 -Resume
$env:BLENDER_USER_RESOURCES = Join-Path $env:V18_BLENDER_TEMP 'user'
$blender = 'D:/CodexSiteHandoff/storage-audit/relocated-verified/GameTools/Blender/blender-4.5.17-windows-x64/blender.exe'
python tools/curate/process_textures.py
$maps = (Resolve-Path site/public/v18/curated/textures).Path
$materials = Join-Path $env:V18_BLENDER_TEMP 'r1b-rework-materials-final'
& $blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/blender/v18_curated_review.py -- $maps $materials materials
python tools/aigc/contact_sheet.py --material-rework
python tools/aigc/gen_postmarks.py
python tools/blender/v18_ephemera_render.py masks
& $blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/blender/v18_ephemera_render.py -- bake
& $blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/blender/v18_ephemera_render.py -- bake --repeat
& $blender -b --factory-startup -t 7 --python-exit-code 1 --python tools/blender/v18_ephemera_render.py -- proofs
python tools/blender/v18_ephemera_render.py ocr-input
$frames = Join-Path $env:V18_BLENDER_TEMP 'r1b-author-final'
powershell.exe -NoProfile -File tools/blender/v18_ephemera_ocr.ps1 "$frames/ocr-input" "$frames/ocr.json"
python tools/blender/v18_ephemera_render.py pack
python tools/aigc/contact_sheet.py --ephemera-preview
python -m unittest discover -s tools/aigc -v
python -m unittest discover -s tools/curate -v
```
