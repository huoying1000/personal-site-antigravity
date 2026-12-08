# Phase 20.0 第四轮 · 作者逐句放行与误报排除（脱敏版）

候选提交见 worker_done。构建 SHA-256 为 `46d05d282f32af2b7abe6c17a07775f04839b35b75dd8eb752f578f682ba34c4`（1014 个文件，`tools/v18_gate19_checks.py` 的 dist_digest 口径），即 `site/dist`，是真实全站构建失败后留下的同一份 dist。

第四轮终端摘要：全站真实构建 exit 1（预期若有命中），旧规则 han 155，12 字母 0，12 单词 0，合计 155（上轮 254），放行的作者原句窗口 86；pack:sync 完整通过；INV-01 160/160；夹具 17/17；C5/C6/C9 快检 PASS（针对失败构建留下的同份 dist 与 4291 回环预览，不是生产构建通过）。

| 项 | 结果 | 说明 |
|---|---|---|
| 精确句子豁免表 | 已落地 | `site/scripts/public-people/exempt.mjs`：7 句（C2-THOUGHT-05、C2-INTEREST-05 标题、C2-NOW-03、P001「港科大 ECE 大一」、P001 自我介绍整句、C2-MAKE-02 作品说明、C2-INTEREST-02 电脑句，按作者 2026-12-08 裁定放行），完整字面值，构建时对照所引作者内容核对，对不上则构建失败 |
| 放行范围 | 仅句内窗口 | 只跳过落在该句内、且句前 600 字符内有对应故事 ID/字段名的窗口；people/ 永不放行；不删词表窗口；句外窗口、别处同句、人物事件上下文照样拦截 |
| 误报排除 | 已落地 | 仅 YYYY-MM（月份 01–12，数字加连字符）与 12 字母 gram presentation；含汉字、范围串、年月日、更长英文串都不排除 |
| 回归 | 通过 | 单元 `test:packs` 33/33（2 跳过）、`test:realms` 40/40；夹具真实构建 17/17，含批准句放行、无锚点同句、人物事件上下文同句、YYYY-MM、presentation、汉字上下文、旧中英文反例 |
| 全站真实构建 | 不通过（命中 155） | exit 1；han 155，en-letters 0，en-words 0；上轮 254 中：纯日期 17、presentation 1、各批准句共 86 个窗口已放行，a34-lookup/first-visit/SpacesLayer 全部清零 |
| 剩余命中 | 155 | ContentLayer 包 83，search-index 50，ask/index.json 10，content-site 包 10，stories.html 2；都在未批准的作者故事文字里（按句前最近 ID 粗分，窗口数）：C2-THOUGHT-05 24，C2-INTEREST-02 18，C2-THOUGHT-04 15，C2-TRAVEL-05 15，C2-TRAVEL-04 13，C2-NOW-03 12，C2-MAKE-01 9，C2-INTEREST-05 8，C2-TRAVEL-06 8，其余 12 个故事 1–6 各；P112、P103 各 1（stories.html）。C2-THOUGHT-05、C2-INTEREST-02、C2-NOW-03、C2-INTEREST-05、C2-MAKE-02 的剩余窗口是这些故事其它字段（正文等）里的文字，不在已批准那一句内，没有扩大放行 |
| INV-01 | 通过 | 160/160（两个守卫） |
| 保护源 | 未改 | 160 份保护文件未动 |
