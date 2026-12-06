# 境宿主接入

入口初始化时调用一次 `getRealmHost(ports)`，传入全站复用的 canvas、renderer、scheduler、period、palette。路由适配器复用 `getRealmHost()`，React 入口只调用 `host.request(intent)`。独立的 Node 单元测试可以直接构造 `RealmHost`。

## 启动与导航

1. 在各就绪点依次调用 `transition('POSTER')`、`transition('SHELL')`、`transition('PROBE')`。探针调用 `selectTier('cinema' | 'light' | 'lite' | 'read')`。电影或轻盈档的第一个请求在 LOADING 中装载并绘制首帧。纯读档请求直接进 DOM。访客重试时调用 `selectTier` 选择 3D 档，再提交当前意图。
2. 意图包含 `realm`、`iface`，以及界面需要的 `route`、`pose`、`focusKey`、`via` 等字段。I-02 用规范目标 `study`。同境调用境的 `goto(pose, signal)` 后打开界面。非书房的 I-02 走 `openRead2D`，全局 I-11 走 `openGlobalLayer`。关闭全局层调用 `closeGlobal()`。页面 / 画布可见性用 `setHidden(hidden)` 驱动，活动原因的有无驱动 LIVE_ACTIVE / LIVE_IDLE。
3. 新请求立即增加 generation 并中止前一个信号。GPU 队列等旧操作实际结束、候选境完成清理后放行。下载只取字节，可在中止后丢弃迟到的结果。桌面 8000 ms、粗指针设备 10000 ms 超时，页面隐藏期间暂停。即使底层挂载迟迟未返回，超时也可打开 DOM 回退。
4. 中断后的恢复点由资源所有权决定。已驻留的境回到 LIVE_IDLE，已 RELEASE 的境回到 LOADING，保留可见覆盖层。若这时新意图是全局层或外境正文，先在覆盖层下恢复原境。失败进入 FAILED、释放资源、清理覆盖层并落到 READ_ONLY。实时态失去 WebGL 上下文时调用 `contextLost(intent)`。正常图以外的中断与错误恢复单独记原因，显式非法转移抛出 `IllegalTransition`。

## 境工厂与端口

`realmModules[id].mount(bytes, pose, signal, { ledger, shared, host })` 返回 Realm 或 Promise。Realm 提供 `id`、`root`、`draw(dt)`、`stop()`、`goto(pose, signal)`、`dispose()`、`focusKey` 和可选的 `approach(via, signal)`。使用 host 的 renderer。按资源分配顺序即时登记；异步工厂在每个等待点后检查信号。失败时清空自身账本再抛出。Realm.dispose 必须可重复调用，负责 `root.removeFromParent()` 和账本清理。宿主在挂载失败、候选作废和正常离境时也会 drain，覆盖工厂未返回 Realm 的情形。

```js
const geometry = ledger.track('geometry', makeGeometry());
const linen = shared.acquire('linen.normal', sharedResources =>
  sharedResources.track('texture', makeLinenTexture()), ledger);
```

| kind | 登记对象与释放动作 |
|---|---|
| geometry、material、renderTarget、instanced、pass | 对象的 dispose |
| texture | dispose，并关闭其独占 image 位图。同一位图的所有者只登记一次 |
| imageBitmap、objectURL | 独占位图的 close，或撤销 URL 字符串 |
| listener | 保存 target、type、fn、opts，按原参数移除 |
| still | 独占的定格 2D canvas，宽高归零并移除 |
| shared | acquire 自动登记的一份引用；释放后减计数，到下一次 REVEAL 才回收。退出到纯读档也清理零引用项 |
| raf-reason、abort、mixer、audio-node、dom | 调度原因、AbortController、动画混合器、音频节点、DOM 元素，按类型解除或移除 |

共享工厂是同步工厂，上传前所需字节应提前读好。每个键拥有独立账本。相同键在 REVEAL 前重新获取会复用原资源。独占账本逆序释放，收集析构异常并在清理后报告。

| 宿主端口 | 约定 |
|---|---|
| assetBytes.read、realmModules、compileAndDrawFirstFrame | 分别读取字节、挂载、编译并绘制首帧。GPU 异步回调接受 signal，取消后尽快返回 |
| captureStill、cover.show / fadeOut / clear | 19.1b 实现。captureStill 同一任务内绘制并拷贝至长边 ≤1024 的 2D canvas；show 接管定格资源，覆盖层可见后完成；取消时已有可见定格留给后继意图；fadeOut / clear 清理所拥有的定格。初次装载时 fadeOut 针对 Poster。reducedMotion 可令时长归零 |
| openDomRoute、openInterface、openRead2D、openGlobalLayer、closeGlobalLayer | 由 DOM 路由提供幂等开关。异步操作读取 signal 并在提交界面前复核。HIDDEN 时调度器停帧 |
| restoreFocus(intent, signal) | 交付后在下一帧按 §1.7 先恢复滚动、再 preventScroll 回焦并校正滚动。明确打开的读层接管焦点；路由保留原 history.state 并传递 v18Origin |

境不得新建 WebGLRenderer、WebGL canvas 或自行切境；离境时禁止调用 renderer.dispose、forceContextLoss 和双场景实时混合。部署入口将在后续阶段接入真实适配器。本段可在 site 目录运行 `npm run test:realms`。接入后使用 `?debug=1` 并读取 `window.__v18Debug.realmHost()`，可查看当前状态、generation、账本和最近 128 条转移记录。
