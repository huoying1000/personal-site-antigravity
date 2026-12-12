---
name: context-checkpoint
description: 在阶段收尾、换人、暂停或恢复项目时接续工作。普通小改不触发。
---

从 CONTINUE_HERE.json 的 currentCheckpoint 取得当前目标和本机版本。工作区与记录不一致时先保留已有修改，指出差异。

交接只留目标、成果位置、阻塞和下一步。大阶段交付保留一个新命名的可回退版本，确认取自实际候选。沿用 tools/version.py，避免误收旧 site/dist。
