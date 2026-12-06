# 18.4-r1b · 立体票证

[线描版与成品对照](ephemera-sheet.webp) · [逐张散列与用料](renders.json) · [OCR 实测](ocr.json) · [机器数据](metrics.json)

6 款藏书票、4 款信封邮戳、4 款票根。静态成品放在 `site/public/v18/curated/ephemera/`，运行时 SVG 仍提供 DOM 文字槽。纹样由本项目原创，渲染使用卷一已选的 Paper001 与 Paper002 三通道贴图。逐张许可见登记表。

藏书票从纸面下压 0.08 mm，票根齿孔贯穿 0.3 mm 卡纸。邮戳的断墨由种子决定，墨缘名义晕开半径为 0.15 mm。左上方 5200 K 面光给纸面和断面提供同一方向的光线。

本机用 Blender 4.5.17 LTS 独立运行两次 Cycles CPU 渲染，固定种子、采样及 CPU 降噪。以去除时间元数据的 RGBA PNG 计算 SHA-256，两次逐张一致。OCR 输入由最终 WebP 解码生成，输入散列与检测结果一同留档。

## 复跑

运行 PowerShell，使用本机已安装的 Blender 4.5.17 路径。为独立验证在 D 盘指定一份新的 `V18_BLENDER_TEMP`，从头生成该次掩模与两份原帧。断点续跑可通过 `bake --id <id>` 补齐单张。

```powershell
. ./tools/v18_env.ps1 -Resume
$env:BLENDER_USER_RESOURCES = Join-Path $env:V18_BLENDER_TEMP 'user'
$blender = 'D:/CodexSiteHandoff/storage-audit/relocated-verified/GameTools/Blender/blender-4.5.17-windows-x64/blender.exe'
python tools/blender/v18_ephemera_render.py masks
& $blender -b --factory-startup -t 4 --python-exit-code 1 --python tools/blender/v18_ephemera_render.py -- bake
& $blender -b --factory-startup -t 4 --python-exit-code 1 --python tools/blender/v18_ephemera_render.py -- bake --repeat
python tools/blender/v18_ephemera_render.py ocr-input
$frames = Join-Path $env:V18_BLENDER_TEMP 'r1b-independent'
powershell.exe -NoProfile -File tools/blender/v18_ephemera_ocr.ps1 "$frames/ocr-input" "$frames/ocr.json"
python tools/blender/v18_ephemera_render.py pack
python tools/aigc/contact_sheet.py --ephemera-preview
python -m unittest discover -s tools/aigc -v
python -m unittest discover -s tools/curate -v
```
