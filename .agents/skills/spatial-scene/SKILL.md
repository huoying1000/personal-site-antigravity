---
name: spatial-scene
description: Improve camera, believable physical materials, lighting, occlusion and performance for the desk, six rooms and relationship board.
---

# 场景、取景与光影

从 [页面源码索引](../../../任务/02_页面与代码索引.md) 找当前场景。V15 已用 Three.js、固定环境底板和可活动物件；照明状态接在真实浏览器时钟上。保留已核 GLB、材质、折轴和等价 DOM 入口，按本轮需要修改。

1. 先定相机和三个深度层，再调主灯、间接反射与暗部。同设备、机位、时段比较 15:30 和 22:00。把台灯的光域放在阅读区域，重点看纸边、抽屉侧板、扣脚等接触点。
2. 将材质源像素、静帧／底板源像素和实时绘制缓冲分开测，保留 CSS 命中坐标。窄屏约 1× 的房间和图谱从单变量对照做起。
3. 记录静帧接替、色差、绘制缓冲、裁切和失败回退。活动折轴、遮挡与影子同步更新。默认保留按需绘制、后台暂停和低动态路径。
4. 以实际 Canvas 帧说明深度变化。参考图和离线渲染用于定目标。改纹理、模型或光照时登记来源、尺寸、色彩、许可和传输差异。
