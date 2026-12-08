# 19.4b 真实网络核对（协调者执行，按 P-9 固定协议）

协议：同一 Playwright Chromium，about:blank 预热，每次新 context，5 次取中位；真 GPU（`--enable-gpu`）；输出 UTF-8。

| # | 场景 | 做法 | 通过标准 |
|---|---|---|---|
| 1 | 杂志页图片预算 | `?v18=1#/magazine` 1440 与 390 各一次，累加 webp/jpg/png/svg 的 encodedBodySize | 每个宽度 ≤ 1.0 MB |
| 2 | 只读不建 GL | `?v18=1&grade=read#/magazine`，注入 getContext 计数 | WebGL 上下文 = 0 |
| 3 | 无 WebGL | `--disable-gpu --disable-webgl` 打开首页 | 出现「这台设备暂时看不了立体的房间…」，焦点在这句上 |
| 4 | 上下文丢失 | 加载完后 `WEBGL_lose_context.loseContext()` | 出现「画面刚刚停了一下…」；点「重试 3D」回到 LOADING 再进房间 |
| 5 | 房间资源 404 | 路由拦截 `v18/study/**` 返回 404 | 出现「这个房间的东西没有送到…」，两个按钮可用 |
| 6 | 目录 404 | 拦截内容目录请求返回 404 | 出现「目录没有加载出来…」和三篇固定文章 |
| 7 | 声音 404 | 拦截 `audio/**` | 无整页；声音开关灰掉，悬停「声音暂时不可用」 |
| 8 | 横向溢出 | 390 与 360 各测杂志页和四种出错页 | `scrollWidth - innerWidth = 0` |
| 9 | 触控 | 同上页面所有 a / button | 宽高都 ≥ 44px |
| 10 | 对比度 | 同上，正文与按钮 | AA（≥ 4.5:1） |
| 11 | 慢网 | Fast 3G 节流打开 `#/magazine` | 先见到字，后见到图；不出现空白页 |

结果写回本目录 `realnet-result.md`，收据带「现成方案检索」一行。
