# Gate D · 人物 3D 软木悬链案板

[打开人物052](http://127.0.0.1:4362/#map/person/052) · [打开人物005](http://127.0.0.1:4362/#map/person/005) · [15.3 回退](http://127.0.0.1:4360/#map/person/052)

从 Gate C-2 审定提交 `b95165a` 开始，批次 D 完成实体胡桃木软木案板、车削图钉与 3.5 mm 棉纸卡，加入三色垂坠悬链、拨弦、人物和事件飞移，再以牛皮纸档案袋接入事件正文。日间可看见切角标签、压印日期与铜色回形针。较暗四时段使用暖暗纸和高对比墨色。三色编织图例对应案板上的红、麻、绿三根线。案板共用七时段照明和艺廊顶栏。

15.4 使用 `gpt-6.2-sol / medium`。候选停在 **Gate D，等待作者和 Antigravity 联合审定**。

## 本机 Edge 同内容对照

| 视口与时段 | 对照 |
| --- | --- |
| 人物052 1440×900，15:30 | [V16／Gate D 午后全景](V17_视觉验收/GateD/15.4-01-052-day.png) |
| 人物052 1440×900，21:30 | [V16／Gate D 夜间全景](V17_视觉验收/GateD/15.4-02-052-night.png) |
| 人物052 390×844，21:30 | [V16／Gate D 窄屏案板](V17_视觉验收/GateD/15.4-03-052-narrow.png) |
| 人物005 1440×900，21:30 | [V16／Gate D 同事件聚焦](V17_视觉验收/GateD/15.4-04-005-flight.png) |
| 人物005 1440×900，21:30 | [V16／Gate D 同纽带悬停](V17_视觉验收/GateD/15.4-05-005-yarn.png) |
| 人物005 档案袋 | [15.3／Gate D 1440 日间](V17_视觉验收/GateD/15.4-folder-1440.png) · [15.3／Gate D 390 夜间](V17_视觉验收/GateD/15.4-folder-390.png) |

V16 从原故事关联入口进入同一公开档案。各组固定本机视口、上海时区时钟及触发对象，候选和基线由各自正常视角渲染。相机、抬立角、原帧及对比度测点均有留存。

## 技术验收

| 否决项 | 结果 |
| --- | --- |
| V-01 主体差异 | 相对 V16，1440 公共主体区 1−SSIM 为午后 62.12%、夜间 80.87%，均超过 Gate D 的 25% 阈值。 |
| V-02 画面明暗 | 夜间 P95／P10 为 25.11∶1。此数值取自画面，界面文字采用单独的合成背景测点。 |
| V-03 舞台 | 桌面案板 576 px，占 64vh。 |
| V-04 几何 | TubeGeometry 真圆截面悬链、车削图钉与实体棉纸。静态管壁对弓曲纸留隙 2.88–3.52 mm，依据 15.2／15.3 的三角面采样。 |
| V-05 动效与释放 | 生产候选复测人物／事件飞移、减动效、桌面和触屏命中回焦、拖拽复位。连续五轮关闭 3D 后，场景纹理和缓冲逐轮归零，WebGL 上下文逐轮释放。 |
| V-06 阅读连贯 | 390×844 与 360×740 日夜实测，顶栏采样最低 11.31∶1，日间档案袋文字最低 8.24∶1，夜间最低 10.31∶1。顶部与筛选抽查最小触点 44 px，零横向溢出。抽查题名无孤字。键盘进入事件、回到原展签，再切文字列表阅读并回原行均通过。 |
| V-07 工程与数据 | 全站 18/18。P110 390 滚动 126→126 并回原卡，P105 回正文即时收起。155 个化名逐一检索，156 个公开档案文件与其余保护文件合计 160 个逐字节一致。旧深链、媒体／WebGL 回退、首访静音均通过。常规路径零报错、零警告、零外域请求。构建零条 >500 kB 告警，最大 JS 352,627 字节。 |

[档案袋与窄屏测量](V17_视觉验收/GateD/15.4-folder.json) · [飞移与五轮资源数据](V17_视觉验收/GateD/15.4-flight.json) · [全站审计](V17_视觉验收/GateD/15.4-v17_audit_report.json) · [素材来源与许可](V17_视觉验收/素材来源与许可.md)

环境为本机 Windows Edge 158.0.4370.45。390／360 使用浏览器模拟触屏。移动真机、Safari、实际读屏、扬声器听感和驱动级显存字节待测。

## 复跑与版本

候选文件集合摘要 `a46ab0dda59f4f494d3677f0e94c776c25ad41b985962cbbbabfae87babf035b`，共 789 个生产文件。[候选清单](V17_视觉验收/GateD/15.4-members.json) · [快照 SHA-256 校验单](V17_视觉验收/GateD/15.4-snapshot.json)

本机原始帧、测量与构建日志位于 `回退预览/15.4/final/`。15.3 回滚提交为 `b007854a6c6ae5fb22a5b7017caf304c7a19d5ef`。仅回环预览及工作分支推送，额外费用 0 元。

```powershell
New-Item -ItemType Directory -Force '回退预览/15.4/recheck'
npm.cmd --prefix site run build 2>&1 | Tee-Object '回退预览/15.4/recheck/build.log'
python -X utf8 tools/check_v17_gate_d.py --baseline-url http://127.0.0.1:4348/ --previous-url http://127.0.0.1:4360/ --candidate-url http://127.0.0.1:4362/ --out 回退预览/15.4/recheck/folder
python -X utf8 tools/check_v17_map_flight.py --candidate-url http://127.0.0.1:4362/ --out 回退预览/15.4/recheck/flight
python -X utf8 tools/v17_visual_audit.py --stage 15.4 --baseline-url http://127.0.0.1:4348/ --candidate-url http://127.0.0.1:4362/ --out 回退预览/15.4/recheck/audit --build-log 回退预览/15.4/recheck/build.log --routes --strict-delta
python -X utf8 tools/version.py verify V17_GateD_3D软木悬链案板
```
