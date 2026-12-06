# 内容包怎么放

先写进 `_drafts/`。机器会跳过这个目录。看过原稿并明确批准后，再把内容移到正式位置。正式内容需要的 `approved: true` 必须由作者确认，缺少或写成 `false` 会停在校验。图片、视频与字幕放在 JSON 旁边，文件名字母要和 JSON 写法完全一致。

| 内容 | 放在哪里 | 最小结构示意 |
|---|---|---|
| 卷册 | `volumes/vol-demo/volume.json` | `id: vol-demo`、`spine`、`shelf`、含标题的 `pages` |
| 器物 | `artifacts/art-demo/artifact.json` | `id: art-demo`、`kind`、`status`、`role`、至少一图 |
| 看片台 | `lighttable/lt-demo/set.json` | `id: lt-demo`、`programNote`、含图的 `items` |
| 剪报 | `ephemera/eph-demo.json` | `id: eph-demo`、`kind`、`medium`、`date`、`text` |
| 明信片 | `postcards/approved.json` | `updated`、`items`（纸色、邮戳、火漆、正文、署名、日期） |
| 此刻 | `now.json` | `updated`、`items: [{"label":"在读","text":"一段短句"}]` |
| 审定答案 | `answers.json` | `updated`、`items`（问题、短答、公开引用、批准标记） |
| 留笺配置 | `postbox.config.json` | 现有默认静态配置，不填实际端点或邮箱 |
| 英文题注／空态 | `captions.en.json`／`empty-states.json` | 例如 `{"realm.study":"The Reading Room"}` 或 `{"study":"下一张纸还在路上"}` |

示例只标出主要字段。类型、全部必填字段及 `schema` 值以 `tools/pack-schemas/` 为准，媒体需填写 `license`。内容包编号要与对应文件名或目录名相同。

在 `site/` 运行 `npm run pack:sync` 同步，`npm run pack:sync -- --check` 只做检查。若看到「`volume.json:/spine` — 缺少必填字段」，打开对应文件按 Schema 补上书脊。`site/public/packs/` 由机器生成，别手改。
