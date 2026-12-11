# 书房 Blender 主视角 · 素材致谢（试做分支）

站内 `third-party-notices.txt` 由 `pack-sync` 生成；本清单随试做资产放在这里，合并时再并入正式清单。

| 素材 | 类型 | 作者 | 来源 | 许可 |
|---|---|---|---|---|
| wooden_table_02（书桌） | 模型 | Serhii Khromov | https://polyhaven.com/a/wooden_table_02 | CC0 1.0 |
| hanging_picture_frame_02（画框） | 模型 | James Ray Cock | https://polyhaven.com/a/hanging_picture_frame_02 | CC0 1.0 |
| book_encyclopedia_set_01（百科全书） | 模型 | John Malcolm | https://polyhaven.com/a/book_encyclopedia_set_01 | CC0 1.0 |
| magnifying_glass_01（放大镜） | 模型 | Nazar Borodavka | https://polyhaven.com/a/magnifying_glass_01 | CC0 1.0 |
| potted_plant_01（盆栽） | 模型 | Rico Cilliers | https://polyhaven.com/a/potted_plant_01 | CC0 1.0 |
| wooden_bookshelf_worn（书架） | 模型 | Ulan Cabanilla | https://polyhaven.com/a/wooden_bookshelf_worn | CC0 1.0 |
| painted_plaster_wall（墙面） | 材质 | Amal Kumar | https://polyhaven.com/a/painted_plaster_wall | CC0 1.0 |
| wood_floor_worn（地板） | 材质 | Dimitrios Savva | https://polyhaven.com/a/wood_floor_worn | CC0 1.0 |
| wood_cabinet_worn_long（护墙板，已调成青灰） | 材质 | Dimitrios Savva、Rico Cilliers | https://polyhaven.com/a/wood_cabinet_worn_long | CC0 1.0 |
| 星图版画（画框内） | 版画 | Johannes van Loon，1660/1708 | Rijksmuseum RP-P-AO-29-1-12 | 公有领域 |

台灯、摊开的书、茶杯、铅笔、窗帘、护墙压条为本项目自建；书页、票根、邮戳、藏书票、亚麻贴图取自站内已核素材（`v18/curated/`）。

r10 补记：护墙板与画框贴图换成 Poly Haven 2K 版本（同上链接，CC0 1.0，2026-12-11 下载）。桌、墙、护墙板、画框贴图在 GLB 内为 KTX2（Basis Universal），用 ktx2-encoder 0.6.0（MIT，https://github.com/gz65555/ktx2-encoder，内含 Basis Universal，Apache-2.0）在本机编码。`basis/basis_transcoder.js|wasm` 复制自 three 0.187.0（MIT，`examples/jsm/libs/basis/`，Basis Universal Apache-2.0）。

## r11 (study swap) notes
- Repacked `study-desktop.glb` (16.8 MB) from the r10 raw export with gltf-transform: meshopt geometry, KTX2 (ETC1S/UASTC) hero textures, WebP for the rest. Normal and roughness maps of room materials were dropped: the room has no lights or environment, so they never reached a pixel.
- Plant and bookshelf textures downsized to 512 px. Models are Poly Haven (CC0). Wall print: Rijksmuseum, public domain. No new third-party assets were added in r11.
- Tools: ktx2-encoder 0.6.0 (MIT), three.js Basis transcoder in `basis/` (MIT).
- Calendar, wall clock and tea steam are drawn at runtime from code (no external files).
- The .blend and Blender scripts stay on the D drive, outside the repo.
