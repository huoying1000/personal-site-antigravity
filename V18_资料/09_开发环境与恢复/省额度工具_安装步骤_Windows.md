---
name: 省额度工具安装步骤（Windows）
description: kris 自己电脑装 ccusage / rtk / caveman 的步骤、验证和卸载
---

# 省额度工具安装步骤（Windows 版）

kris 的电脑是 **Windows 64 位**（2026-12-08 查到），所以下面都按 Windows 写。
在 **PowerShell** 或 **Windows Terminal** 里一行一行粘贴执行即可（开始菜单搜 "PowerShell"）。
建议按 1 → 2 → 3 的顺序，每步验证通过再做下一步。

> 核对来源：三个项目的 GitHub 官方页（Claude 读取到的是 2026 年 10–12 月的页面快照）。
> 页面上没显示最近更新日期，但三个都有上千次提交、仍在维护。

| 工具 | 干什么用 | 星数 | 许可证 |
|---|---|---|---|
| ccusage (ryoppippi/ccusage) | **只看账**：看哪个会话最费额度 | 约 1.95 万 | MIT |
| rtk (rtk-ai/rtk) | **压缩命令输出**：让 Claude 读到的终端输出变短 | 约 8.5 万 | Apache-2.0（CLI 部分） |
| caveman (JuliusBrussee/caveman) | **让 Claude 说话变短**：回复更精简 | 约 11.4 万 | Apache-2.0 / MIT |

---

## 第 1 步：ccusage（看账，不改任何东西，最安全）

**前提**：电脑要有 Node.js（检查：`node -v` 能出版本号就行）。

**用法**（不用安装，每次直接跑）：
```
npx ccusage@latest            # 按天看总用量
npx ccusage@latest session    # 按会话看，找出最烧的那个
npx ccusage@latest blocks     # 看 5 小时额度窗口用了多少
```
第一次会问 "Ok to proceed? (y)"，按 `y` 回车。

**怎么看最烧的会话**：跑 `session`，看表格里 Cost / Tokens 最大的那几行，记下项目名。

**验证**：能出表格就成功。
**卸载**：它没装进系统，不用卸。想清缓存可以不管。

---

## 第 2 步：rtk（压缩命令输出）

⚠️ 别用 `brew`（那是苹果电脑用的），也别用 `cargo install rtk`（crates.io 上有个**同名但不是这个**的包）。

**安装**（用 Windows 自带的 winget）：
```
winget install rtk-ai.rtk
```
装完**关掉 PowerShell 再重新打开**一个，然后：
```
rtk init -g
```
这一步会在 `C:\Users\你的用户名\.claude\settings.json` 里登记一个钩子，所有项目都生效。
（可选）再装一个它会用到的小工具，避免黄色警告：
```
winget install BurntSushi.ripgrep.MSVC
```
最后**重启 Claude Code**。

**验证**：
```
rtk --version     # 出版本号
rtk gain          # 出"省了多少"的面板，而不是"找不到命令"
```
用几天后再跑 `rtk gain`，能看到累计省了多少。

**统计/隐私**：默认**不上传**任何东西（除非你自己执行 `rtk telemetry enable`）。

**卸载**（两步）：
```
rtk init -g --uninstall     # 先拆钩子
winget uninstall rtk-ai.rtk # 再删程序
```

---

## 第 3 步：caveman（让回复变短）

**先关统计**（它的命令行工具默认会上传用量统计）。在 PowerShell 里执行一次，永久生效：
```
setx DO_NOT_TRACK 1
```
执行后**关掉再重开** PowerShell 才生效。

**安装**（在 PowerShell 里）：
```
claude plugin marketplace add JuliusBrussee/caveman
claude plugin install caveman@caveman
```
（也可以在 Claude Code 里面输入 `/plugin marketplace add JuliusBrussee/caveman`，再输入 `/plugin install caveman@caveman`。）

装完重启 Claude Code，它会**自动在每个会话开启**。

**验证**：在 Claude Code 里输入 `/caveman status`，能显示当前模式就成功；回复明显变短。

**临时关掉**：输入 `/caveman off`，或直接说 `stop caveman`。
**注意**：它的 `/caveman-compress` 会把你选的文件发给模型去压缩，项目里的私密文件别用这个。

**卸载**：
```
claude plugin uninstall caveman@caveman
claude plugin marketplace remove caveman
```

---

## 小提醒
- 写代码/审美定稿这类需要细致说明的会话，caveman 可能让回复太简略，觉得不对就 `/caveman off`。
- 最省额度的其实是习惯：**一个任务一个新会话**，聊长了就开新的（长会话每一轮都要把前面全部内容重新读一遍）。
