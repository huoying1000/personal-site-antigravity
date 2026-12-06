# 18.4-r1a · 已选版画和材质验收

**版画色差 FAIL。材质贴图 PASS。** [八幅挂墙预览](wall-review.webp) · [15° / 45° 材质证据](material-review.webp) · [全量实测](selected-review.json)

## 版画整幅对照

按卷一从官方原图重取并核对 SHA-256，按长边 1200 / 600 两档处理，超体积时按卷一降质量或回退尺寸。八幅均保留整幅，`crop: null`。表中为 WebP 解码后回采到原尺寸的全图平均 CIE76 ΔE，阈值 3。挂墙图是本机审阅件。六幅超限，整组八幅保留在审阅状态。

| ID | 长边高档 ΔE | 长边低档 ΔE | 判定 |
|---|---:|---:|---|
| `print-rijks-rpp1953185` | 7.016 | 8.013 | FAIL |
| `print-rijks-rpp19133589` | 1.607 | 2.120 | PASS |
| `print-rijks-rpp2004508a2` | 2.202 | 2.627 | PASS |
| `print-cma-1955144` | 3.049 | 3.993 | FAIL |
| `print-rijks-rppob83136` | 6.359 | 7.454 | FAIL |
| `print-rijks-rppao29112` | 7.004 | 7.657 | FAIL |
| `print-rijks-rppob39617` | 4.270 | 4.776 | FAIL |
| `print-rijks-rppob50830` | 3.909 | 5.684 | FAIL |

对三件细线版画，用无损 PNG 保存仅缩放的图，回采原尺寸复测。结果显示尺寸变化本身已造成超限。

- `print-rijks-rpp1953185`：1200 长边 6.490，600 长边 7.635。
- `print-rijks-rppao29112`：1200 长边 6.497，600 长边 7.217。
- `print-rijks-rppob83136`：1200 长边 5.585，600 长边 6.972。

## 材质与构建

四款 2K 官方素材制作 Color / OpenGL Normal / Roughness，分别出 1024 / 512，共 24 张 WebP。每张大小、源文件及产物散列、处理参数见实测。保留指定质量，使用预滤与边缘过渡满足体积和接缝，最大接缝比 1.424。ambientCG 的 Paper001、Paper004、Paper002 标注为 Approximation。Blender 4.5.17 实际渲染了两角度材质及午后挂墙。

材质已入本地生产构建，连同原 AIGC 素材共 2,042,652 B / 3,500,000 B。候选库和样张在交付目录，尚无版画成品写入站点。旧程序化法线留待本段整体通过后停用。受保护文件 160/160，Edge 回归 14/14。费用 ¥0。

复跑用 `python tools/curate/record_review.py --prepare`，再用 Blender 后台运行 `tools/blender/v18_curated_review.py`，传入 D 盘临时目录下的 `r1a/encoded`、`r1a/renders` 以及 `wall` 或 `materials`。最后运行 `python tools/curate/record_review.py` 和 `python tools/aigc/contact_sheet.py --curated-preview`。
