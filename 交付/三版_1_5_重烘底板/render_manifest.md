# 小阶段 1.5 · Blender 离线重烘渲染清单与素材来源登记

- **分支**：`antigravity/redesign`（未触碰 `main`，零公网部署，零额外付费 `additionalCostCny: 0`）
- **首页默认版式**：已按 Gate 1 审定意见于 `site/src/desk/DeskHome.jsx` 定版为 `editorial`（编辑式手记），保留 `?style=unified|physical` 及「场景设置」对照项至 `10.2` 终审前清理。

## 一、离线渲染环境与核心参数

| 项目 | 参数 |
| --- | --- |
| 渲染软件 | Blender `4.0.2`（Ubuntu 24.04 官方源 `apt` 免费安装，纯本机 CPU 离线渲染） |
| 渲染引擎 | `CYCLES`（CPU） |
| 色彩管理 | `AgX`（`look = None`, `exposure = 0.0`） |
| 采样设置 | 宽屏 2×（`2480×1334`）`40 spp`；窄屏 3×（`1086×960`）`48 spp`；`adaptive_threshold = 0.03`，`max_bounces = 4`（diffuse 3 / glossy 2），`sample_clamp_indirect = 3.0` |
| 去噪方案 | Blender 内置合成器 `CompositorNodeBilateralblur`（`iterations=2, sigma_color=0.14, sigma_space=2.4`，由 `DiffCol` + `Normal` 通道联合引导，82% 去噪 + 18% 原图混合以保留微木纹与文字锐度） |
| 缩放与压缩 | Pillow `Image.Resampling.LANCZOS` 下采样 + WebP `method=6`（`wide-2x / narrow-3x` `quality=88`，其余 `quality=90`） |

## 二、几何与双机位严丝合缝校验

- 源工程：`V14-C2-blender-source.zip` 内 `V14-C2_开卡桌面.blend`（解压于外部临时目录 `scratch/blender_1_5/source.blend`，未修改原压缩包，未向 `site/public/` 写入任何 `.blend` 或中间 PNG）。
- 零位移承诺：未移动 `A / wide`、`A / narrow` 相机、`Book_Pivot`、`P110_Card_Hinge`、`Work surface` 及任何静态遮挡网格；实测 `canvas.d2Inspect.anchors()` 误差：
  - `hinge`：`< 0.0001 px`
  - `board`：`< 0.0001 px`
  - `deskContact`：`< 0.0001 px`
  （远优于 `< 1px` 验收阈值）。

## 三、材质升级与双时段光影参数

1. **浅橡木木桌（`Work surface`）**：复用仓库已核资产 `site/public/v13/oak-face-base.png`、`oak-face-normal.png`、`oak-face-orm.png` 与 `oak-end-base.png`，Box 投影配以暖浅橡木色调微调（`HSV Value=1.24, Sat=0.88`，`rough_bias=0.14`，`bump=0.14`）。
2. **温暖灰泥墙面与地面（`Back wall` / `Studio floor`）**：程序化细粒灰泥噪波（`scale=28, detail=6, bump=0.04`），根治原底板左上墙角发灰死黑。
3. **软木线索板与静物**：橡木边框（`oak-face`）、细颗粒软木底板（`rough=0.92, bump=0.16`）、3 张米白便签纸、黄铜图钉（`metallic=0.65, rough=0.38`）、象牙白窗框与柔光玻璃。
4. **午后 15:30 光影**：`C1 15:30 left window`（`energy=32.0, color=(1.0, 0.93, 0.80), size=0.15`）+ `Low front bounce`（`energy=4.6`）+ 仅投射阴影的窗外枝叶/窗棂 Gobo（`visible_shadow=True`，其余光线不可见）+ 环境光（`strength=0.44`）。
5. **夜灯 22:00 光影**：`C1 22:00 lampshade`（`energy=44.0, color=(1.0, 0.72, 0.44)`，与 `setup.lamps` 落点严格一致）+ `C1 22:00 cold window`（`energy=4.0, color=(0.50, 0.66, 0.96)`）+ `Low front bounce`（`energy=1.8`）+ 窗口冷夜微光。
6. **18:30 黄昏时段**：在 `site/src/desk/a24-hybrid-renderer.mjs` 中保留 `duskMix` 专属落日暖辉，同时大幅下调原用于补偿旧灰底板的 `darkLift`、`dayWarmth`、`nightWarmth`，防止叠加上色过曝。

## 四、28 张 WebP 文件体积与尺寸对照表

| 文件路径 | 像素尺寸 | 原体积 (B) | 新体积 (B) | 体积比 |
| --- | --- | ---: | ---: | ---: |
| `site/public/v15-b1/plate-day-narrow-1x.webp` | 362×320 | 5,894 | 4,804 | 0.82× |
| `site/public/v15-b1/plate-day-narrow-2x.webp` | 724×640 | 13,762 | 12,232 | 0.89× |
| `site/public/v15-b1/plate-day-narrow-3x.webp` | 1086×960 | 23,732 | 18,686 | 0.79× |
| `site/public/v15-b1/plate-day-wide-1x.webp` | 1240×667 | 21,650 | 20,698 | 0.96× |
| `site/public/v15-b1/plate-day-wide-2x.webp` | 2480×1334 | 53,926 | 50,226 | 0.93× |
| `site/public/v15-b1/plate-night-narrow-1x.webp` | 362×320 | 5,874 | 4,550 | 0.77× |
| `site/public/v15-b1/plate-night-narrow-2x.webp` | 724×640 | 14,116 | 10,728 | 0.76× |
| `site/public/v15-b1/plate-night-narrow-3x.webp` | 1086×960 | 24,482 | 16,112 | 0.66× |
| `site/public/v15-b1/plate-night-wide-1x.webp` | 1240×667 | 21,708 | 17,434 | 0.80× |
| `site/public/v15-b1/plate-night-wide-2x.webp` | 2480×1334 | 54,032 | 38,066 | 0.70× |
| `site/public/v15-b1/poster-day-narrow-1x.webp` | 362×320 | 8,790 | 6,942 | 0.79× |
| `site/public/v15-b1/poster-day-narrow-2x.webp` | 724×640 | 19,926 | 16,958 | 0.85× |
| `site/public/v15-b1/poster-day-narrow-3x.webp` | 1086×960 | 33,682 | 25,806 | 0.77× |
| `site/public/v15-b1/poster-day-wide-1x.webp` | 1240×667 | 34,450 | 28,942 | 0.84× |
| `site/public/v15-b1/poster-day-wide-2x.webp` | 2480×1334 | 79,540 | 67,318 | 0.85× |
| `site/public/v15-b1/poster-night-narrow-1x.webp` | 362×320 | 9,032 | 6,786 | 0.75× |
| `site/public/v15-b1/poster-night-narrow-2x.webp` | 724×640 | 20,716 | 15,404 | 0.74× |
| `site/public/v15-b1/poster-night-narrow-3x.webp` | 1086×960 | 35,696 | 23,222 | 0.65× |
| `site/public/v15-b1/poster-night-wide-1x.webp` | 1240×667 | 35,610 | 25,154 | 0.71× |
| `site/public/v15-b1/poster-night-wide-2x.webp` | 2480×1334 | 83,460 | 53,380 | 0.64× |
| `site/public/v14/plate-day-narrow.webp` | 362×320 | 5,646 | 4,804 | 0.85× |
| `site/public/v14/plate-day-wide.webp` | 1240×667 | 20,824 | 20,698 | 0.99× |
| `site/public/v14/plate-night-narrow.webp` | 362×320 | 5,586 | 4,550 | 0.81× |
| `site/public/v14/plate-night-wide.webp` | 1240×667 | 20,742 | 17,434 | 0.84× |
| `site/public/v14/poster-day-narrow.webp` | 362×320 | 8,256 | 6,942 | 0.84× |
| `site/public/v14/poster-day-wide.webp` | 1240×667 | 31,044 | 28,942 | 0.93× |
| `site/public/v14/poster-night-narrow.webp` | 362×320 | 8,206 | 6,786 | 0.83× |
| `site/public/v14/poster-night-wide.webp` | 1240×667 | 33,330 | 25,154 | 0.75× |
| **合计（28 张）** | — | **733,712 (716.5 KB)** | **578,758 (565.2 KB)** | **0.79×** |

## 五、素材来源与许可登记

- `V14-C2-blender-source.zip`：项目持有人自供源工程包（原始副本完整保留，未改动）。
- `site/public/v13/oak-face-base.png`、`oak-face-normal.png`、`oak-face-orm.png`、`oak-end-base.png`：仓库既有已核公开站点材质资产。
- 其余灰泥墙面、软木颗粒、便签纸与枝叶 Gobo 均为 Blender 内置程序化节点/几何生成，零新增第三方版权素材。
