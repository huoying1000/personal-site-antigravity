# Phase 20.0 公开版过滤基础（任务卡，作者已批准）

对象：site/ 公开人物数据（155 份 people/人物NNN.json + index.json）
建议模型：实现用 Sonnet 5.5，复核用 Opus 5.5（不同 worker）
预计用时：实现 1.5 小时，复核 30 分钟；超过 1.5 倍停手汇报

## 要做什么
1. 构建时白名单过滤：公开产物每个人物只含 alias、display、label、kind、themes（仅主题名数组，无次数）、relation_line。其余字段（intro、total、span、levels、themes[].n、major_count、events）一律不进公开产物。
2. relation_line：≤20 字。生成输入只允许 label 和主题名，不得读取 events 任何内容。AI 起草并自检；脚本检查字数、违禁词、不含数字。
3. 自动扫描：构建时从私有字段（events 的 title/before/what/outcome、intro、span）自动提取长度≥6 字的原文片段做词表，扫描全部公开产物，命中即构建失败。词表不手写。必须带反例自检：植入一条私有片段，扫描必须失败，并把结果写进回执。
4. 关系线数据：每人连作者；同 label 且共享≥2 个主题名的人之间连粗略圈层线；不在任何圈里的人只连作者，外圈按 kind/label 分布。

## 禁止
- 不改 160 份受保护文件（INV-01 逐字节一致）；不动 main、antigravity/*；不推送、不合并，推送与合并等作者点头。
- 不新增公开字段；不读 events 来写 relation_line。
- 不做界面，本阶段只做数据与扫描。

## 验收（回执第一行放截图或终端输出，随后一张通过/不通过表）
- 公开 JSON 键集合 = 白名单，多一个键即失败
- 扫描命中 0；反例自检确实失败
- relation_line 全部 ≤20 字、无违禁词、无数字
- INV-01 字节一致
- 快速测试 C5/C6/C9 通过
回执末尾必填：提交号、额度起止、所用模型、四类用时（写代码/整理证据/返工/等待）。
