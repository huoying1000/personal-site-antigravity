# V18 Orca 设置清单

2026-12-06 · 本机 Windows · Orca 1.4.291

通过 Windows UI Automation 读取当前设置页，并用只读 SQLite 核对 D 盘活动配置的 settings 域。Orca 自带的 Windows computer-use 脚本被主机安全防护阻止，故改用系统辅助功能读取。界面只导航到设置分类。未改设置、建 Run、开工作者或登录。表中账户、令牌、机器标识、私有地址与个人路径只记状态。缓存、运行记录和迁移标记在末尾交代。

## A2 §6.13.3 对照

| 设置项 | 当前值 | 建议值 | 理由 | 是否需作者手动改 |
| --- | --- | --- | --- | --- |
| 项目文件夹 | 同项目已登记两个检出：旧 liti-shouji 与 D 盘 v17-immersion。项目页首选旧检出，活动工作区记录为 D 盘 v17-immersion | D:\CodexSiteHandoff\v17-immersion（Codex 现用工作副本） | 让工作者和协调者共享唯一施工路径 | 是，确认 D 盘为首选，并按需将旧检出从 Orca 作业入口解绑 |
| 工作区文件夹 | D:\CodexSiteHandoff\website-cache\orca\workspaces | D:\CodexSiteHandoff\website-cache\orca\workspaces | 工作区生成目录落 D 盘 | 否 |
| 工作树策略 | CLI 接受 current，也开放新建工作树的路径；没有读到项目强制 current 开关 | 一律 --worktree current，不新建工作树 | 保持同一检出和依赖目录 | 否，由协调者执行并在开工前核对当前路径 |
| 嵌套工作进程深度 | 1 | 1 | 工人不能再派生工人 | 否 |
| 允许协调者批准工作者的权限提示 | 关 | 关 | 权限只由作者批准 | 否 |
| 默认代理 | Codex | Codex | 保持施工默认代理 | 否 |
| 同时运行的施工工人 | 未发现全局最大并发设置，本轮无派发 | 最多 1 个 | 深度限制控制派生层数，并发要单独串行控制 | 否，由协调者核对前一 Dispatch 收束后才派发 |

## 命令与 Claude Code 分项核查

先用版本匹配的应用内 CLI 路径；本会话 PowerShell 的 PATH 找不到裸命令。以下均以帮助、技能正文或只读发现命令核对。

| A2 命令 | 本机核查 |
| --- | --- |
| `orca --version` | 应用安装目录内 resources\bin\orca.cmd 回报 1.4.291 |
| orca skills get orchestration --full | 可用，返回已安装编排技能的完整定义 |
| orca orchestration run-create --objective "<目标>" | 存在。显式 Run 适合 Task 图，命令可接 --environment local。Run 本身不会调度工作者 |
| orca orchestration task-create --spec "<任务说明>" | 存在。需已绑定 Run 或传 --run。可用 --spec-file 处理多行规格 |
| orca orchestration worker-start --task <id> --worktree current --agent codex --model <id> --effort <级别> | 全部参数存在。current 指协调者当前工作树，--effort 必须和 --model 同用。避免 --on 和新建工作树选项 |
| orca orchestration check --wait --types "worker_done,escalation,question" | 参数和三种消息名均存在。PowerShell 中逗号串要引号。--types 是唤醒条件，送达仍是完整 FIFO 批次。普通 check 会标记已处理，旁观用 --peek --wait |
| orca orchestration send --type worker_done ... | 技能和 CLI 支持，完成 Task 应由执行工人发送 |
| claude --version | 裸命令未进当前 PATH。Orca 托管程序 D:\Orca\appdata-roaming\agent-runtimes\claude\2.1.337\claude.exe 返回 2.1.337 (Claude Code) |
| orca agent installed --environment local --json | 本机发现列表含 claude 与 codex，worker-start 帮助列 claude 为可选代理。本轮未验证实际启动、认证或模型可用性 |

A2 建议补三处命令细节。独立 PowerShell 调用固定本机用 --environment local，并明确 Run/当前工作区上下文；先创建 Task 的流程需已有 Run 或显式传 --run；给 --types 列表加引号。已核对参数适用范围，命令未执行派发。

## 磁盘与权限

活动 Roaming Orca、Local Orca、用户 .orca 都是指向 D:\Orca 对应目录的 Junction。实测桌面程序从 C 盘安装入口运行，活动数据和 CLI 托管的 Claude 二进制能在 D 盘读回。只读检查未测运行期 C 盘写入增量。尤其应在正式试跑前单独核对临时目录、语音模型目录、更新器路径和新工人的缓存范围。


## 设置页重点

| 设置项 | 当前值 | 建议值 | 理由 | 是否需作者手动改 |
| --- | --- | --- | --- | --- |
| 通用 · 项目运行时 | Windows | 保持 Windows | 使用本机 D 盘检出，避免另建 WSL 副本 | 否 |
| 通用 · 外部工具的工作树 | 全部隐藏 | 保持隐藏 | 减少选到其他工具建立的副本 | 否 |
| 通用 · 其他终端使用 orca | 开，当前 PowerShell 裸命令不可解析 | 待作者定 | CLI 可用绝对路径定位，PATH 安装状态需作者决定 | 待作者定 |
| 通用 · 自动更新 | Check，延迟无 | 待作者定 | 在后台检查版本，实际安装可能写 C 盘 | 待作者定 |
| 通用 · WSL shell 命令 | 关 | 保持关 | 不启动另一个施工运行时 | 否 |
| 工作区清理 · 删除已结束的 Bot 工作区 | 开 | 关 | 避免整理时误删唯一施工副本或证据 | 是 |
| 工作区清理 · 已合并、无修改、不活跃工作区清理 | 均关 | 保持关 | 由作者在清理授权后逐项执行 | 否 |
| 工作区清理 · 保留含被忽略文件的工作区 | 开 | 保持开 | 保留依赖和本机证据防止误删 | 否 |
| 编排 · 自动关闭已完成的工作者 | 开 | 保持开 | 进入收尾约 2 分钟后释放界面资源 | 否 |
| 编排 · 编排技能覆盖 | 已检测的 3 个代理就绪 | 保持 | 加载当前版本编排指引 | 否 |
| 计算机控制 · Windows UI 开关及权限 | 技能入口可见，Windows provider 脚本被安全防护阻止 | 待作者定 | 按需授权 GUI，现阶段可读本机界面和配置 | 待作者定 |
| 任务来源 · 默认来源与可见提供商 | GitHub；GitHub、GitLab、Linear、Jira 可见，仅 GitHub 就绪 | 仅 GitHub | 沿用本项目 GitHub 工作流 | 是 |
| Orca 账户 · Orca Relay 会话 | 界面提供登录按钮 | 不登录 | 当前工作均在本机 | 否 |
| AI 提供商账户 · Windows 与 WSL | 当前查 Windows；账号显示状态见本机 | 保持本机，待作者决定登录 | 防止启动其他环境或新增账户资料 | 待作者定 |
| 移动端 · 配对连接方式 | 局域网 | 保持未配对 | 本项目本机执行，避免新增远程入口 | 否 |
| 手机模拟器 · Android SDK | 未找到 | 待作者定 | SDK 与镜像会占盘，实测用现有浏览器视口或真机 | 待作者定 |
| SSH 主机 · 配置主机 | 0 | 0 | 防止指向额外工作副本 | 否 |
| 远程 Orca 服务器 · 此电脑共享与远程服务器 | 未共享，0 个 | 保持 | 仅使用本机运行时 | 否 |
| 自动化 · 计划 | 0 | 0 | 串行施工由作者指定起点 | 否 |
| 产物 · 允许发布公开产物链接 | 开 | 关 | 避免未经批准的原型外发 | 是 |
| 分享技能 · 允许代理和 CLI 发布技能链接 | 关 | 保持关 | 技能与项目材料留在本机 | 否 |
| 高级 · HTTP 代理 | 空，使用系统或继承环境 | 待作者定 | 改变应用网络路由 | 待作者定 |
| 隐私与遥测 · 共享匿名使用数据 | 开 | 待作者定 | 决定是否上传匿名使用计数 | 待作者定 |
| 项目 liti-shouji · 默认工作树基础 | origin/antigravity/redesign | 工作阶段使用已在 D 盘检出的指定分支 | 不依赖旧项目默认分支创建派生副本 | 否，由协调者核对 |
| 项目 liti-shouji · 工作树位置 | D:\CodexSiteHandoff\website-cache\orca\workspaces | 保持 D 盘 | 统一工作区根 | 否 |
| 项目 liti-shouji · 项目文件夹信任 | 信任仓库 | 待作者定 | 影响项目钩子读取和提示 | 待作者定 |
| 项目 liti-shouji · 创建与归档钩子 | 界面有输入槽，未运行核验 | 不触发；自定义内容待作者定 | 钩子可能写缓存、拉依赖或运行命令 | 待作者定 |
| 项目 liti-shouji · 工作树共享路径及稀疏预设 | 均未设置 | 保持空 | 当前副本直接施工 | 否 |
| 浏览器 · 浏览器扩展 | 开 | 待作者定 | 允许浏览器扩展运行，负担由具体扩展决定 | 待作者定 |
| 语音 · 模型目录 | 空，使用应用默认路径 | 移至 D 盘后再启用 | 避免下载或缓存模型落入 C 盘 | 是 |
| 快捷键 · 绑定总计 | 146，已修改 0，未分配 68，冲突 0 | 保持现有，工作树新建与删除快捷键待作者定 | 避免误创、误删施工工作区 | 待作者定 |

| 代理 · 打开方式 | 聊天 | 保持现值 | 决定新会话用原生聊天还是 CLI。 | 否 |
| 代理 · 已发现的 3 个代理 | Claude、Codex、Antigravity，均为启用 | 默认 Codex；Claude 按作者批准的复核范围使用 | 配置本机代理可用性。 | 否 |
| 代理 · 可安装代理 | 列表显示 42 项；允许发现，未纳入本项目选用清单 | 保持现有安装范围 | 代理目录包含可选代理及启动模式，安装可能增加磁盘写入。 | 否 |
| 代理 · 默认权限 | 完全访问；三项已发现代理均显示跳过确认的启动选项 | 作者选定需人工审批的权限模式 | 此开关和“允许协调者批准工作者的权限提示”相互独立。关掉协调者批准仍不能阻止完全访问模式自动放行。 | 是 |
| 代理 · Codex 跨账户共享历史 | 开 | 待作者定 | 控制不同账户是否能继续其他账户创建的会话。 | 待作者定 |
| 代理 · 删除工作区时同步清除聊天 | Orca 聊天开，Claude Code 和 Codex 历史关 | Orca 聊天也设关 | 避免误删施工和复核记录。 | 是 |
| 代理 · CLI 更新检查 | 开 | 待作者定 | 周期检查已安装的代理版本，安装目标需盘点。 | 待作者定 |
| 代理 · 状态钩子与 Claude 子代理导航 | 均开 | 待作者定 | 状态钩子供 Orca 读进度，导航会修改 Claude 快捷键。 | 待作者定 |
| MCP 服务器 · 代理来源 | Codex 中发现 1 个；Orca 自有服务器列表未列出条目 | 保持，新增或迁移前由作者审批 | 控制新会话可用的 MCP 工具。 | 否 |
| 移动端 · 已配对设备 | 0 | 保持 | 决定哪些移动设备可以连接此电脑。 | 否 |
| 移动端 · 离开手机应用程序 | 保持手机尺寸（默认） | 保持 | 决定移动客户端离开时恢复桌面尺寸还是保留手机尺寸。 | 否 |
| 语音 · 麦克风与静音超时 | 系统默认；1 分钟 | 待作者定 | 选择输入设备并决定空闲停止时间。 | 待作者定 |
| 语音 · 保持模型加载 | 15 分钟 | 待作者定 | 决定语音模型空闲多久释放。 | 待作者定 |
| 外观 · 应用语言与主题 | 语言随系统，深浅随系统 | 保持 | 决定当前使用的语言和应用主题。 | 否 |
| 聊天界面 · 代理空闲停止 | 30 分钟 | 待作者定 | 决定空闲工作进程保留时长。 | 待作者定 |

## 设置页逐控件读数

| 设置项 | 当前值 | 建议值 | 理由 | 是否需作者手动改 |
| --- | --- | --- | --- | --- |
| AI 提供商账户 · 选择要检查的本地环境以及添加新的托管 Claude 和 Codex 账户的位置 · Windows | 选中 | 保持现值 | 选择对应提供商账户或用量行为。 | 否 |
| AI 提供商账户 · Claude 用量轮询 | 开 | 保持现值 | 选择对应提供商账户或用量行为。 | 否 |
| 编排 · 自动关闭已完成的工作者 | 开 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 编排 · 允许协调者批准工作者的权限提示 | 关 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 语音 · 听写 | 开 | 待作者定 | 本机语音模型应先配置 D 盘目录 | 待作者定 |
| 语音 · 轻按 Ctrl+E 开始和停止，或说话时按住 · 自动 | 选中 | 保持现值 | 调节语音识别或听写工作流。 | 否 |
| 语音 · 移除语气词 | 开 | 保持现值 | 调节语音识别或听写工作流。 | 否 |
| 语音 · 在所有仓库中使用 · 个人 · 0 | 选中 | 保持现值 | 调节语音识别或听写工作流。 | 否 |
| 语音 · 将仓库名用作提示 | 开 | 保持现值 | 调节语音识别或听写工作流。 | 否 |
| 语音 · AI 整理 | 开 | 保持现值 | 调节语音识别或听写工作流。 | 否 |
| 语音 · 使用 GPU | 开 | 保持现值 | 调节语音识别或听写工作流。 | 否 |
| 通用 · 预览标签页 | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 除非项目覆盖，否则项目继承 Windows · Windows | 选中 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 关闭固定的标签页 | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 关闭运行中的聊天或终端 | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 删除工作区 | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 删除自动化 | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 删除聊天 | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 删除产物 | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 自动保存 | 关 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 在其他终端中使用 orca | 开 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · WSL shell 命令 | 关 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 通用 · 自动更新 · Check | 选中 | 保持现值 | 控制工作区行为或应用默认交互。 | 否 |
| 工作区清理 · 删除已合并的工作区 | 关 | 保持关 | 由作者审批后回收磁盘 | 否 |
| 工作区清理 · 删除无改动的工作区 | 关 | 保持关 | 保存运行和验收现场 | 否 |
| 工作区清理 · 删除不活跃的工作区 | 关 | 保持关 | 避免超时误清理 | 否 |
| 工作区清理 · 保留含有被忽略文件的工作区 | 开 | 保持现值 | 决定自动清理及保留范围。 | 否 |
| 移动端 · 显示 Orca 手机端按钮 | 关 | 保持现值 | 配置移动连接及其桌面入口。 | 否 |
| 移动端 · 连接方式 · 局域网 手机必须连接此 Wi‑Fi 或通过 Tailscale，无需账号 | 选中 | 待作者定 | 影响账户选择或连接状态 | 待作者定 |
| Bots · 启用 bots | 开 | 保持现值 | 配置 Bot 入口及生命周期。 | 否 |
| Bots · 开始新的主聊天前询问 | 开 | 保持现值 | 配置 Bot 入口及生命周期。 | 否 |
| Bots · Delete finished bot workspaces | 开 | 保持现值 | 配置 Bot 入口及生命周期。 | 否 |
| 自动化 · 显示自动化按钮 | 开 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 产物 测试版 · 允许发布公开产物链接 | 开 | 关 | 公开分享需要作者批准 | 是 |
| 产物 测试版 · 显示工件按钮 | 关 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 分享技能 测试版 · 允许代理和 Orca CLI 发布技能链接 | 关 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 分享技能 测试版 · 显示“技能”按钮 | 关 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 代理会话搜索 · 在 本地 Windows 上搜索会话 | 关 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| Git 和源代码控制 · Orca 为新的 Jira 关联工作区建议的工作区和分支名称中 Jira 议题键的大小写，例如使用 PROJ-123-fix-login 而非 proj-123-fix-login，现有工作区和你输入的名称绝不会更改 · 小写 | 选中 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 保持本地 main 最新 | 关 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 选择在源代码管理中优先显示“已暂存更改”还是“更改” · 更改优先 | 选中 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 选择源代码管理比较已提交更改时的默认基准，没有上游时回退到仓库默认分支，仍可在各工作树的 Git 面板中单独更改 · 仓库默认 | 选中 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 自动重命名分支和工作树 | 开 | 关 | 保持指定 codex/v18-realms 分支原名 | 是 |
| Git 和源代码控制 · 显示源代码控制 AI 操作 | 开 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 默认草稿 除非在编辑器中更改，否则将托管评审创建为草稿 | 关 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 可用时使用评审模板 当未设置描述时，首选存储库 PR 模板 | 关 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 打开“创建 PR”时生成详细信息 编辑器打开时运行一次托管评审详情生成 | 关 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 创建后打开托管评审 提交后在浏览器中打开创建的托管评论 | 关 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| Git 和源代码控制 · 让拉取请求和检查保持最新 · 自动 | 选中 | 保持现值 | 控制 Git 展示、分支或托管评审行为。 | 否 |
| 终端 · 打开新的终端窗口时使用的 Shell，对新的终端生效 · PowerShell | 选中 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 自动模式会尝试使用 WebGL，并针对不受支持或有风险的渲染器使用 DOM 回退 · 自动 | 选中 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 兼顾可读性与终端主题，推荐使用 · 自动 | 选中 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 以亮色绘制粗体文本 | 开 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 内嵌图像 | 开 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 粘贴和拖放的图片预览 | 开 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 普通 | 1.149999976158142 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 快速 | 5 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · TUI | 1 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 输入时滚动到底部 | 开 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 右键单击粘贴 | 开 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 焦点跟随鼠标 | 关 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 选择时复制 | 关 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 修剪副本上的装订线 | 开 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 允许 TUI 剪贴板写入 (OSC 52) | 开 | 关 | 终端输出可写入剪贴板，避免工作者间接覆盖作者内容 | 是 |
| 终端 · 为新窗格和已打开窗格保留的桌面终端行数 · 5000 行 | 选中 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 终端 · 为新的终端窗格选择 Windows PowerShell 和 PowerShell 7+ · 自动 | 选中 | 保持现值 | 调节终端显示、输入、滚动或权限。 | 否 |
| 浏览器 · 启用智能体浏览器使用 | 开 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 内存节省 | 开 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 为此电脑显示的所有页面选择用户代理，包括 SSH 页面和设为“此设备”的远程页面。更改在重新启动后生效 · 原生模式 | 选中 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 链路路由 | 关 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 按住 Shift 在 Orca 中打开 | 关 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 在后台打开链接 | 关 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 选择左键单击时显示操作、打开网址，还是交由终端处理，Cmd/Ctrl+单击始终会直接打开 · 操作 | 选中 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 选择鼠标滚轮单击检测到的终端网址时执行的操作 · 打开网址 | 选中 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · localhost 工作树标签 | 关 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 在所有位置共享默认配置文件，或为每个仓库或工作区分配独立的 Cookie 和存储空间，避免本地开发服务器共用登录状态 · 共享 | 选中 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 设置页面的渲染位置，流量始终通过远程服务器，仅适用于新页面 · 此设备 | 选中 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 设置浏览器流量的出口位置，页面始终在此设备上渲染 · SSH 主机 | 选中 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 提示保存密码 | 开 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 填充前要求 Touch ID 验证 | 关 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 浏览器 · 启用或停用浏览器扩展程序 | 开 | 保持现值 | 控制内置浏览器连接、渲染或导航。 | 否 |
| 手机模拟器 · 启用手机模拟器 | 开 | 待作者定 | 模拟器镜像会占用磁盘 | 待作者定 |
| 外观 · 主题 · 系统 | 选中 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 主题模式 · 浅色 | 选中 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 匹配深色模式 | 关 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 在预览中显示窗格分隔线 | 关 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · Claude Code 跟随终端主题 | 关 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 保持左侧边栏默认或为其着色。要跟随终端，请将浅色或深色主题设为“匹配终端” · 默认 | 选中 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 选择侧边栏中工作区卡片的样式 · PR focused | 选中 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 选择以已用或剩余百分比显示提供商限额 · 已用 | 选中 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · Claude 使用情况 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · Codex 使用情况 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · OpenCode Go 使用情况 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · MiniMax 使用情况 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · Antigravity 用量 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · Cursor 用量 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · GitHub Copilot 用量 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · DeepSeek 余额 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 远程主机 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 资源管理器 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · 端口 | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 外观 · Git blame | 开 | 保持现值 | 控制界面主题及状态显示。 | 否 |
| 聊天界面 · Claude · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Codex · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 未安装 · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · MiMo Code · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · DeepSeek Harness · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Pi · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Antigravity · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Goose · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Kilocode · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Kiro · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Auggie · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Cline · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Droid · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Qwen Code · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Hermes · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Devin · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · CodeBuddy · 聊天 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 匹配终端外观 | 关 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 对比度 | 100 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 消息和输入框在宽窗格中可以扩展到的最大宽度 · 舒适 | 选中 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 每轮更改 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 已创建的拉取请求 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · CI 结果提示 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 切换内嵌可视化 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 切换重启后自动重新连接 | 开 | 待作者定 | 重启后恢复既有代理活动 | 待作者定 |
| 聊天界面 · 切换使用额度重置后自动继续聊天 | 开 | 关 | 控制跨阶段恢复及预算 | 是 |
| 聊天界面 · 将后续消息加入队列 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 发送时滚动到最新消息 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 返回聊天时标记新消息 | 关 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 切换链接预览 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 拼写检查和自动更正 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · Display folder and branch details | 关 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 建议的提示词 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 切换使用 shell 环境 | 开 | 待作者定 | 影响启动时继承的缓存、凭据及工具路径 | 待作者定 |
| 聊天界面 · 自动为聊天命名 | 开 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 聊天界面 · 用 Antigravity 生成聊天标题 | 关 | 保持现值 | 控制代理启动界面、聊天呈现或生命周期。 | 否 |
| 输入与编辑 · 单击鼠标中键从所选内容粘贴 | 关 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 通知 · 启用通知 | 开 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 通知 · 智能体任务完成 | 开 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 通知 · 智能体需要输入 | 开 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 通知 · 终端响铃 | 关 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 通知 · 通知已隐藏的工作区 | 关 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 通知 · 专注时抑制 | 开 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 通知 · 磁盘空间即将用尽 | 开 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 通知 · 隐藏的浏览器标签页 | 开 | 保持现值 | 控制桌面提醒的触发和呈现。 | 否 |
| 隐私与遥测 · 共享匿名使用数据 | 开 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 高级 · HTTP/1.1 兼容性 | 关 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| 实验性 · Account order and auto-switching | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 实验性 · 宠物 | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 实验性 · 切换代理睡眠 | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 实验性 · 切换共享 Codex 服务器 | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 实验性 · 切换应用栏 | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 实验性 · 切换活动中心 | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 实验性 · 切换云虚拟机 | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 实验性 · 切换“WSL 发行版作为主机” | 关 | 保持现值 | 启用对应试验功能。 | 否 |
| 插件 ALPHA 版 · Y · 全部 | 选中 | 保持现值 | 控制此项在应用中的可用状态。 | 否 |
| liti-shouji · v17-immersion D:/CodexSiteHandoff/v17-immersion | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 自动颜色（与其他项目区分开） | 开 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 使用 #ef4444 仓库颜色 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 使用 #f97316 仓库颜色 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 使用 #eab308 仓库颜色 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 使用 #22c55e 仓库颜色 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 使用 #14b8a6 仓库颜色 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 使用 #8b5cf6 仓库颜色 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 使用 #ec4899 仓库颜色 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 颜色 · 头像 | 选中 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · Orca 在此仓库的工作树中启动的智能体是否跳过“Do you trust this folder?”提示，并立即加载项目的智能体设置和钩子 · 信任仓库 | 选中 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 无项目覆盖，通用设置选择 Windows · 默认 (Windows) | 选中 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 等待设置完成后再启动代理 | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |
| liti-shouji · 在侧边栏中隐藏 liti-shouji | 关 | 保持现值 | 控制该项目在 Orca 的检出、信任或展示。 | 否 |

## 快捷键逐项

设置页显示 146 项。以下从可访问控件读取按键；已逐项登记 146 个操作，其中 68 项未分配，2 项已分配但可访问层未暴露按键。

| 设置项 | 当前值 | 建议值 | 理由 | 是否需作者手动改 |
| --- | --- | --- | --- | --- |
| 转到文件 | Ctrl + P | 保持现值 | 触发“转到文件”。 | 否 |
| 打开设置 | 未分配 | 保持现值 | 触发“打开设置”。 | 否 |
| 强制重新加载 | Ctrl + ⇧ + R | 保持现值 | 触发“强制重新加载”。 | 否 |
| 全局搜索 | Ctrl + K | 保持现值 | 触发“全局搜索”。 | 否 |
| 上一个工作树 | Ctrl + ⇧ + ↑ | 保持现值 | 触发“上一个工作树”。 | 否 |
| 下一个工作树 | Ctrl + ⇧ + ↓ | 保持现值 | 触发“下一个工作树”。 | 否 |
| 创建工作树 | Ctrl + N / Ctrl + ⇧ + N | 保持现值 | 触发“创建工作树”。 | 否 |
| 重命名工作树 | 未分配 | 保持现值 | 触发“重命名工作树”。 | 否 |
| 删除工作区 | Ctrl + ⇧ + Backspace | 保持现值 | 触发“删除工作区”。 | 否 |
| 切换工作区看板 | 未分配 | 保持现值 | 触发“切换工作区看板”。 | 否 |
| 选择工作区 1–9 | Ctrl + | 保持现值 | 触发“选择工作区 1–9”。 | 否 |
| 听写 | Ctrl + E | 保持现值 | 触发“听写”。 | 否 |
| 打开任务 | 未分配 | 保持现值 | 触发“打开任务”。 | 否 |
| 打开插件 | Ctrl + ⇧ + Y | 保持现值 | 触发“打开插件”。 | 否 |
| 切换侧边栏 | Ctrl + B | 保持现值 | 触发“切换侧边栏”。 | 否 |
| 切换右侧边栏 | Ctrl + L | 保持现值 | 触发“切换右侧边栏”。 | 否 |
| 显示资源管理器 | Ctrl + ⇧ + E | 保持现值 | 触发“显示资源管理器”。 | 否 |
| 显示搜索 | Ctrl + ⇧ + F | 保持现值 | 触发“显示搜索”。 | 否 |
| 显示源代码控制 | Ctrl + ⇧ + G | 保持现值 | 触发“显示源代码控制”。 | 否 |
| 显示检查项 | 未分配 | 保持现值 | 触发“显示检查项”。 | 否 |
| 显示端口 | 未分配 | 保持现值 | 触发“显示端口”。 | 否 |
| 切换休眠工作区 | 未分配 | 保持现值 | 触发“切换休眠工作区”。 | 否 |
| 聚焦工作树列表 | Ctrl + ⇧ + 0 | 保持现值 | 触发“聚焦工作树列表”。 | 否 |
| 放大 | Ctrl + / Ctrl + ⇧ + + / Ctrl + | 保持现值 | 触发“放大”。 | 否 |
| 缩小 | Ctrl + - / Ctrl + Numpad - | 保持现值 | 触发“缩小”。 | 否 |
| 重置缩放 | Ctrl + 0 | 保持现值 | 触发“重置缩放”。 | 否 |
| 工作树历史后退 | Ctrl + Alt + ← | 保持现值 | 触发“工作树历史后退”。 | 否 |
| 工作树历史前进 | Ctrl + Alt + → | 保持现值 | 触发“工作树历史前进”。 | 否 |
| 将评审笔记发送给智能体 | 未分配 | 保持现值 | 触发“将评审笔记发送给智能体”。 | 否 |
| 在此页面中搜索 | Ctrl + F | 保持现值 | 触发“在此页面中搜索”。 | 否 |
| 折叠/展开所有项目 | Ctrl + ⇧ + H | 保持现值 | 触发“折叠/展开所有项目”。 | 否 |
| 切换子工作区 | 未分配 | 保持现值 | 触发“切换子工作区”。 | 否 |
| 新建终端标签页 | Ctrl + T | 保持现值 | 触发“新建终端标签页”。 | 否 |
| 新建智能体标签页（默认智能体） | 未分配 | 保持现值 | 触发“新建智能体标签页（默认智能体）”。 | 否 |
| 新建浏览器标签页 | Ctrl + ⇧ + B | 保持现值 | 触发“新建浏览器标签页”。 | 否 |
| 在右侧拆分窗格中新建浏览器标签页 | 未分配 | 保持现值 | 触发“在右侧拆分窗格中新建浏览器标签页”。 | 否 |
| 新建手机模拟器标签页 | 未分配 | 保持现值 | 触发“新建手机模拟器标签页”。 | 否 |
| 新建 Markdown 标签页 | Ctrl + ⇧ + M | 保持现值 | 触发“新建 Markdown 标签页”。 | 否 |
| 打开 Markdown 标签页 | Ctrl + ⇧ + O | 保持现值 | 触发“打开 Markdown 标签页”。 | 否 |
| 关闭当前标签页 | Ctrl + W | 保持现值 | 触发“关闭当前标签页”。 | 否 |
| 关闭所有编辑器标签页 | Ctrl + Alt + W | 保持现值 | 触发“关闭所有编辑器标签页”。 | 否 |
| 重命名当前标签页 | 未分配 | 保持现值 | 触发“重命名当前标签页”。 | 否 |
| 重新打开已关闭的标签页 | Ctrl + ⇧ + T | 保持现值 | 触发“重新打开已关闭的标签页”。 | 否 |
| 将活动标签页左移 | 未分配 | 保持现值 | 触发“将活动标签页左移”。 | 否 |
| 将活动标签页右移 | 未分配 | 保持现值 | 触发“将活动标签页右移”。 | 否 |
| 下一个标签页（同类型） | Ctrl + Alt + ] | 保持现值 | 触发“下一个标签页（同类型）”。 | 否 |
| 上一个标签页（同类型） | Ctrl + Alt + [ | 保持现值 | 触发“上一个标签页（同类型）”。 | 否 |
| 下一个标签页（所有类型） | Ctrl + ⇧ + ] | 保持现值 | 触发“下一个标签页（所有类型）”。 | 否 |
| 上一个标签页（所有类型） | Ctrl + ⇧ + [ | 保持现值 | 触发“上一个标签页（所有类型）”。 | 否 |
| 上一个最近使用的标签页 | Ctrl + Tab | 保持现值 | 触发“上一个最近使用的标签页”。 | 否 |
| 下一个终端标签页 | Ctrl + PageDown | 保持现值 | 触发“下一个终端标签页”。 | 否 |
| 上一个终端标签页 | Ctrl + PageUp | 保持现值 | 触发“上一个终端标签页”。 | 否 |
| 选择标签页 1–9 | Alt + | 保持现值 | 触发“选择标签页 1–9”。 | 否 |
| 切换快捷命令菜单 | 未分配 | 保持现值 | 触发“切换快捷命令菜单”。 | 否 |
| 在浏览器中查找 | Ctrl + F | 保持现值 | 触发“在浏览器中查找”。 | 否 |
| 浏览器后退 | Alt + ← | 保持现值 | 触发“浏览器后退”。 | 否 |
| 浏览器前进 | Alt + → | 保持现值 | 触发“浏览器前进”。 | 否 |
| 显示浏览器历史记录 | Ctrl + H | 保持现值 | 触发“显示浏览器历史记录”。 | 否 |
| 重新加载浏览器页面 | Ctrl + R | 保持现值 | 触发“重新加载浏览器页面”。 | 否 |
| 硬刷新浏览器页面 | Ctrl + ⇧ + R | 保持现值 | 触发“硬刷新浏览器页面”。 | 否 |
| 聚焦浏览器地址栏 | Ctrl + L | 保持现值 | 触发“聚焦浏览器地址栏”。 | 否 |
| 抓取页面元素 | Ctrl + C | 保持现值 | 触发“抓取页面元素”。 | 否 |
| 批注页面元素 | Alt + ⇧ + N | 保持现值 | 触发“批注页面元素”。 | 否 |
| 在编辑器中查找 | Ctrl + F | 保持现值 | 触发“在编辑器中查找”。 | 否 |
| 在编辑器中替换 | Ctrl + H | 保持现值 | 触发“在编辑器中替换”。 | 否 |
| 保存文件 | Ctrl + S | 保持现值 | 触发“保存文件”。 | 否 |
| 显示 Markdown 预览 | Ctrl + ⇧ + V | 保持现值 | 触发“显示 Markdown 预览”。 | 否 |
| 切换自动换行 | Alt + Z | 保持现值 | 触发“切换自动换行”。 | 否 |
| 切换更改视图 | 未分配 | 保持现值 | 触发“切换更改视图”。 | 否 |
| 复制上下文 | Ctrl + Alt + C | 保持现值 | 触发“复制上下文”。 | 否 |
| 转到上一个更改 | ⇧ + F7 | 保持现值 | 触发“转到上一个更改”。 | 否 |
| 转到下一个更改 | 按键未回读 | 保持现值 | 触发“转到下一个更改”。 | 否 |
| 添加评审笔记 | Ctrl + ⇧ + A | 保持现值 | 触发“添加评审笔记”。 | 否 |
| 撤销文件操作 | Ctrl + Z | 保持现值 | 触发“撤销文件操作”。 | 否 |
| 重做文件操作 | Ctrl + ⇧ + Z / Ctrl + Y | 保持现值 | 触发“重做文件操作”。 | 否 |
| 复制文件路径 | Alt + ⇧ + C | 保持现值 | 触发“复制文件路径”。 | 否 |
| 复制文件相对路径 | Ctrl + Alt + ⇧ + C | 保持现值 | 触发“复制文件相对路径”。 | 否 |
| 删除文件 | 按键未回读 | 保持现值 | 触发“删除文件”。 | 否 |
| 显示/隐藏点文件 | Ctrl + ⇧ + . | 保持现值 | 触发“显示/隐藏点文件”。 | 否 |
| 搜索设置 | Ctrl + F | 保持现值 | 触发“搜索设置”。 | 否 |
| 复制终端选中内容 | Ctrl + ⇧ + C / Ctrl + C | 保持现值 | 触发“复制终端选中内容”。 | 否 |
| 全选终端文本 | Ctrl + ⇧ + A | 保持现值 | 触发“全选终端文本”。 | 否 |
| 粘贴到终端 | Ctrl + V / Ctrl + ⇧ + V / ⇧ + Insert | 保持现值 | 触发“粘贴到终端”。 | 否 |
| 搜索当前窗格 | Ctrl + F | 保持现值 | 触发“搜索当前窗格”。 | 否 |
| 清除当前窗格 | 未分配 | 保持现值 | 触发“清除当前窗格”。 | 否 |
| 聚焦下一个窗格 | Ctrl + ] | 保持现值 | 触发“聚焦下一个窗格”。 | 否 |
| 聚焦上一个窗格 | Ctrl + [ | 保持现值 | 触发“聚焦上一个窗格”。 | 否 |
| 均分窗格大小 | 未分配 | 保持现值 | 触发“均分窗格大小”。 | 否 |
| 展开/折叠窗格 | Ctrl + ⇧ + Enter | 保持现值 | 触发“展开/折叠窗格”。 | 否 |
| 设置标题… | 未分配 | 保持现值 | 触发“设置标题…”。 | 否 |
| 清除窗格标题 | 未分配 | 保持现值 | 触发“清除窗格标题”。 | 否 |
| 复制会话 ID | 未分配 | 保持现值 | 触发“复制会话 ID”。 | 否 |
| 关闭当前窗格 | Ctrl + W | 保持现值 | 触发“关闭当前窗格”。 | 否 |
| 向右拆分终端 | Ctrl + ⇧ + D | 保持现值 | 触发“向右拆分终端”。 | 否 |
| 向下拆分终端 | Alt + ⇧ + D | 保持现值 | 触发“向下拆分终端”。 | 否 |
| 切换输入法/语言（原生） | 未分配 | 保持现值 | 触发“切换输入法/语言（原生）”。 | 否 |
| 在聊天中查找 | Ctrl + F | 保持现值 | 触发“在聊天中查找”。 | 否 |
| 在聊天界面和终端之间切换 | Ctrl + ⇧ + F11 / Ctrl + ⇧ + J Bots | 保持现值 | 触发“在聊天界面和终端之间切换”。 | 否 |
| 返回事项列表 | Alt + ← | 保持现值 | 触发“返回事项列表”。 | 否 |
| 上一个事项 | Ctrl + Alt + ↑ | 保持现值 | 触发“上一个事项”。 | 否 |
| 下一个事项 | Ctrl + Alt + ↓ | 保持现值 | 触发“下一个事项”。 | 否 |
| 新建 Claude 标签页 | 未分配 | 保持现值 | 触发“新建 Claude 标签页”。 | 否 |
| 新建 Claude Agent Teams 标签页 | 未分配 | 保持现值 | 触发“新建 Claude Agent Teams 标签页”。 | 否 |
| 新建 CodeBuddy 标签页 | 未分配 | 保持现值 | 触发“新建 CodeBuddy 标签页”。 | 否 |
| 新建 OpenClaude 标签页 | 未分配 | 保持现值 | 触发“新建 OpenClaude 标签页”。 | 否 |
| 新建 Codex 标签页 | 未分配 | 保持现值 | 触发“新建 Codex 标签页”。 | 否 |
| 新建 Devin 标签页 | 未分配 | 保持现值 | 触发“新建 Devin 标签页”。 | 否 |
| 新建 Ante 标签页 | 未分配 | 保持现值 | 触发“新建 Ante 标签页”。 | 否 |
| 新建 Trae 标签页 | 未分配 | 保持现值 | 触发“新建 Trae 标签页”。 | 否 |
| 新建 Muse 标签页 | 未分配 | 保持现值 | 触发“新建 Muse 标签页”。 | 否 |
| 新建 DeepSeek Harness 标签页 | 未分配 | 保持现值 | 触发“新建 DeepSeek Harness 标签页”。 | 否 |
| 新建 Reasonix 标签页 | 未分配 | 保持现值 | 触发“新建 Reasonix 标签页”。 | 否 |
| 新建 ZCode 标签页 | 未分配 | 保持现值 | 触发“新建 ZCode 标签页”。 | 否 |
| 新建 Autohand Code 标签页 | 未分配 | 保持现值 | 触发“新建 Autohand Code 标签页”。 | 否 |
| 新建 OpenCode 标签页 | 未分配 | 保持现值 | 触发“新建 OpenCode 标签页”。 | 否 |
| 新建 OpenCode 2 标签页 | 未分配 | 保持现值 | 触发“新建 OpenCode 2 标签页”。 | 否 |
| 新建 MiMo Code 标签页 | 未分配 | 保持现值 | 触发“新建 MiMo Code 标签页”。 | 否 |
| 新建 Pi 标签页 | 未分配 | 保持现值 | 触发“新建 Pi 标签页”。 | 否 |
| 新建 OMP 标签页 | 未分配 | 保持现值 | 触发“新建 OMP 标签页”。 | 否 |
| 新建 Prime Agent 标签页 | 未分配 | 保持现值 | 触发“新建 Prime Agent 标签页”。 | 否 |
| 新建 Qoder CLI 标签页 | 未分配 | 保持现值 | 触发“新建 Qoder CLI 标签页”。 | 否 |
| 新建 Qoder CLI China 标签页 | 未分配 | 保持现值 | 触发“新建 Qoder CLI China 标签页”。 | 否 |
| 新建 Antigravity 标签页 | 未分配 | 保持现值 | 触发“新建 Antigravity 标签页”。 | 否 |
| 新建 Aider 标签页 | 未分配 | 保持现值 | 触发“新建 Aider 标签页”。 | 否 |
| 新建 Goose 标签页 | 未分配 | 保持现值 | 触发“新建 Goose 标签页”。 | 否 |
| 新建 Amp 标签页 | 未分配 | 保持现值 | 触发“新建 Amp 标签页”。 | 否 |
| 新建 Kilocode 标签页 | 未分配 | 保持现值 | 触发“新建 Kilocode 标签页”。 | 否 |
| 新建 Kiro 标签页 | 未分配 | 保持现值 | 触发“新建 Kiro 标签页”。 | 否 |
| 新建 Charm 标签页 | 未分配 | 保持现值 | 触发“新建 Charm 标签页”。 | 否 |
| 新建 Auggie 标签页 | 未分配 | 保持现值 | 触发“新建 Auggie 标签页”。 | 否 |
| 新建 Cline 标签页 | 未分配 | 保持现值 | 触发“新建 Cline 标签页”。 | 否 |
| 新建 Codebuff 标签页 | 未分配 | 保持现值 | 触发“新建 Codebuff 标签页”。 | 否 |
| 新建 Freebuff 标签页 | 未分配 | 保持现值 | 触发“新建 Freebuff 标签页”。 | 否 |
| 新建 Command Code 标签页 | 未分配 | 保持现值 | 触发“新建 Command Code 标签页”。 | 否 |
| 新建 Continue 标签页 | 未分配 | 保持现值 | 触发“新建 Continue 标签页”。 | 否 |
| 新建 Cursor 标签页 | 未分配 | 保持现值 | 触发“新建 Cursor 标签页”。 | 否 |
| 新建 Droid 标签页 | 未分配 | 保持现值 | 触发“新建 Droid 标签页”。 | 否 |
| 新建 Kimi 标签页 | 未分配 | 保持现值 | 触发“新建 Kimi 标签页”。 | 否 |
| 新建 Mistral Vibe 标签页 | 未分配 | 保持现值 | 触发“新建 Mistral Vibe 标签页”。 | 否 |
| 新建 Qwen Code 标签页 | 未分配 | 保持现值 | 触发“新建 Qwen Code 标签页”。 | 否 |
| 新建 Rovo Dev 标签页 | 未分配 | 保持现值 | 触发“新建 Rovo Dev 标签页”。 | 否 |
| 新建 Hermes 标签页 | 未分配 | 保持现值 | 触发“新建 Hermes 标签页”。 | 否 |
| 新建 OpenClaw 标签页 | 未分配 | 保持现值 | 触发“新建 OpenClaw 标签页”。 | 否 |
| 新建 GitHub Copilot 标签页 | 未分配 | 保持现值 | 触发“新建 GitHub Copilot 标签页”。 | 否 |
| 新建 Grok 标签页 | 未分配 | 保持现值 | 触发“新建 Grok 标签页”。 | 否 |
| 新建 Jcode 标签页 | 未分配 | 保持现值 | 触发“新建 Jcode 标签页”。 | 否 |

## D 盘活动配置逐项

读取 `D:\Orca\appdata-roaming\profiles\local-default\profile-state.db` 的 settings 域。复合配置逐字段显示。内部状态字段的建议值为保持，应用自行维护。

| 设置项 | 当前值 | 建议值 | 理由 | 是否需作者手动改 |
| --- | --- | --- | --- | --- |
| `workspaceDir` | D:\CodexSiteHandoff\website-cache\orca\workspaces | D:\CodexSiteHandoff\website-cache\orca\workspaces | 指定生成工作区根目录。 | 否 |
| `worktreeVisibilityDefaults.external` | hide | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.botWorkspaces.enabled` | 开 | 关 | 自动删除已结束 Bot 的工作区。 | 是 |
| `workspaceCleanupPolicy.merged.enabled` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.unchanged.enabled` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.unchanged.afterDays` | 1 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.inactive.enabled` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.inactive.afterDays` | 30 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.inactive.action` | archive | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.automationRuns.enabled` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.orchestrationWorkers.enabled` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `workspaceCleanupPolicy.keepWhen` | any-local-files | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `nestWorkspaces` | 开 | 保持现值 | 在工作区根下按项目分目录。 | 否 |
| `workspaceDirHistory` | 已配置（值省略） | 待作者定 | 控制项目、工作区与工作树操作。 | 待作者定 |
| `refreshLocalBaseRefOnWorktreeCreate` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `localBaseRefSuggestionDismissed` | 关 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `autoRenameBranchFromWork` | 开 | 关 | 根据工作内容自动重命名分支。 | 是 |
| `autoRenameBranchFromWorkDefaultedOn` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `branchPrefix` | git-username | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `branchPrefixCustom` | 空 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `jiraIssueKeyCasing` | lowercase | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `theme` | system | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `pluginAppTheme` | 未设 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `pluginAppThemeLight` | 未设 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `pluginAppThemeDark` | 未设 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `editorThemeLight` | 未设 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorThemeDark` | 未设 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `pluginIconTheme` | 未设 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `leftSidebarAppearanceMode` | default | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `leftSidebarTintColor` | #18181b | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `leftSidebarTintOpacity` | 0.08 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `uiLanguage` | system | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `uiLanguagePortugueseMigrationApplied` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `appIcon` | classic | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `appFontFamily` | Geist | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `editorAutoSave` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorFormatOnSave` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorInsertFinalNewline` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorEndOfLine` | auto | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorAutoSaveDelayMs` | 1000 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorMinimapEnabled` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorInlineBlame` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorFontFamily` | 空 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `editorWordWrap` | 开 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `richMarkdownSpellcheckEnabled` | 开 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `markdownDefaultViewMode` | rich | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `markdownReviewToolsEnabled` | 开 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `primarySelectionMiddleClickPaste` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `primarySelectionMiddleClickPasteDefaultedForLinux` | 关 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `primarySelectionMiddleClickPasteDefaultedForTerminalDefaults` | 关 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `terminalFontSize` | 14 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalFontFamily` | Cascadia Mono | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalFontWeight` | 400 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalFontWeightWindowsRegular` | done | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalFontWeightBold` | 700 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalLineHeight` | 1 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalScrollSensitivity` | 1.15 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalFastScrollSensitivity` | 5 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalTuiScrollSensitivity` | 1 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalTuiScrollSensitivityDefaultedToOne` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `terminalGpuAcceleration` | auto | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalLigatures` | auto | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalInlineImages` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalDroppedImagesPreview` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalCursorStyle` | block | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalCursorStyleDefaultedToBlock` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `terminalCursorBlink` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalThemeDark` | Ghostty Default Style Dark | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalDividerColorDark` | #3f3f46 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalUseSeparateLightTheme` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalColorOverridesSplit` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalThemeLight` | Builtin Tango Light | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `claudeCodeThemeSync` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `terminalCustomThemes` | [] | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalDividerColorLight` | #d4d4d8 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalInactivePaneOpacity` | 0.9 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalActivePaneOpacity` | 1 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalPaneOpacityTransitionMs` | 140 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalDividerThicknessPx` | 3 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalRightClickToPaste` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalRightClickToPasteDefaultedForPlatform` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `terminalWindowsShell` | powershell.exe | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalDefaultShell` | 空 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalWindowsWslDistro` | 未设 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `localAccountRuntime` | auto | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `localAccountRuntimeDefaultedToAutoForAllUsers` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `localAccountWslDistro` | 未设 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `localWindowsRuntimeDefault.kind` | windows-host | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `terminalWindowsPowerShellImplementation` | auto | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalMouseHideWhileTyping` | 关 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalQuickCommands` | [] | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalFocusFollowsMouse` | 关 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalScrollOnUserInput` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `windowBackgroundBlur` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `reduceVisualEffects` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `minimizeToTrayOnClose` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `showMenuBarIcon` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `terminalClipboardOnSelect` | 关 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalCopyTrimsGutter` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalAllowOsc52Clipboard` | 开 | 关 | 允许终端程序通过 OSC 52 修改剪贴板。 | 是 |
| `terminalAllowOsc52ClipboardDefaultedOnForAllUsers` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `claudeAgentTeamsMode` | off | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `terminalScrollbackRows` | 5000 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `httpProxyUrl` | 空 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `httpProxyBypassRules` | 空 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `nodeDistMirrorUrl` | 空 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `electronHttp1CompatibilityMode` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `openLinksInApp` | 关 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `localhostWorktreeLabelsEnabled` | 关 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `openLinksInAppPreferencePrompted` | 关 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `openLinksInAppModifierInverts` | 关 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `openLinksInAppInBackground` | 关 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `terminalLinkActionPopoverEnabled` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalLinkClickBehavior` | actions | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalUrlMiddleClickBehavior` | open | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `browserExtensionsEnabled` | 开 | 待作者定 | 控制浏览器扩展运行。 | 待作者定 |
| `agentDefaultSurface` | chat | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatResumeWorkOnRestart` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatQueueFollowUps` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatAutoContinueAfterUsageLimit` | 开 | 关 | 额度回补后自动继续执行。 | 是 |
| `nativeChatAutoContinueAfterUsageLimitDefaultedOn` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `nativeChatIdleStopMinutes` | 30 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatInlineVisuals` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatLinkPreviews` | 开 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `nativeChatOpenedPullRequests` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatScrollToLatestOnSend` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatTurnDiffSummary` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatInheritShellEnvironment` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatShellEnvironmentVariables` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatSessionOptions.codex.model` | gpt-6.2-sol | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatSessionOptions.codex.valuesByModel` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatPermissionMode` | full-access | 交由作者审批的模式，具体枚举待作者定 | 控制原生聊天的默认权限，当前为 full-access。 | 是 |
| `openInApplications` | [{"id": "vscode", "label": "VS Code", "command": "code"}] | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `rightSidebarOpenByDefault` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `showGitIgnoredFiles` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `followSymlinkedDirectories` | 关 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `sourceControlViewMode` | list | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `sourceControlGroupOrder` | changes-first | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `sourceControlCompareAgainstUpstream` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `prAutoRefresh` | default | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `showTitlebarAppName` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `linuxTilingWindowMode` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `showTasksButton` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `showAutomationsButton` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `artifactsEnabled` | 开 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `artifactSharingEnabled` | 开 | 关 | 允许公开分享产物链接。 | 是 |
| `agentSkillSharingEnabled` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nestedWorkerMaxDepth` | 1 | 1 | 限制工作者派生深度。 | 否 |
| `nestedWorkerMaxDepthDefaultedToFour` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `orchestrationWorkerAutoReleaseEnabled` | 开 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `orchestrationCoordinatorApprovalsEnabled` | 关 | 关 | 控制协调者能否替本机工作者答复权限提示。 | 否 |
| `showArtifactsButton` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `showSkillsButton` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `showPluginsButton` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `showMobileButton` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `showPinnedWorktreesInGroups` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `ctrlTabOrderMode` | mru | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `terminalShortcutPolicy` | orca-first | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `floatingTerminalEnabled` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `browserClientHostedRemoteEnabled` | 开 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `antigravityServerAutoUpdateEnabled` | 开 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `floatingTerminalDefaultedForAllUsers` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `floatingTerminalCwd` | ~ | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `floatingTerminalTrustedCwds` | 空 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `floatingTerminalCwdMigratedToAppWorkspace` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `floatingTerminalTriggerLocation` | floating-button | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `notifications.enabled` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.agentTaskComplete` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.agentNeedsInput` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.terminalBell` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.suppressWhenFocused` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.customSoundId` | system | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.customSoundPath` | 空 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.customSoundVolume` | 100 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.mutedNotificationSourceIds` | 空 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.notifyHiddenWorkspaces` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `notifications.dockUnreadBadge` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `diffDefaultView` | inline | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `diffGuessFileEncoding` | 开 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `diffFileEncoding` | utf8 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `diffWordWrap` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `diffShowWhitespace` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `diffCollapseUnchangedRegions` | 关 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `combinedDiffFileTreeVisibleByDefault` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `prBotAuthorOverrides` | [] | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `promptCacheTimerEnabled` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `promptCacheTtlMs` | 300000 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `codexManagedAccounts` | [] | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `activeCodexManagedAccountId` | 空 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `activeCodexManagedAccountIdsByRuntime` | 已配置（值省略） | 待作者定 | 控制服务连接、代理账户或运行时位置。 | 待作者定 |
| `claudeManagedAccounts` | [] | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `providerAccountOrder` | {} | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `activeClaudeManagedAccountId` | 空 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `terminalScopeHistoryByWorktree` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalHiddenViewParking` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalSshViewParking` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalHiddenWorktreeRetentionBudget` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `browserGuestWorktreeRetentionBudget` | 开 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `browserMemorySaverHours` | 4 | 保持现值 | 控制内置浏览器及链接行为。 | 否 |
| `agentBrowserUseEnabled` | 开 | 待作者定 | 允许代理操作 Orca 内置浏览器。 | 待作者定 |
| `giteaApiBaseUrl` | 未设 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `terminalMainSideEffectAuthority` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalHiddenDeliveryGate` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalModelQueryAuthority` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalHiddenOutputTailReplay` | 开 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `defaultTuiAgent` | codex | Codex | 设置默认代理。 | 否 |
| `disabledTuiAgents` | [] | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `pluginSystemEnabled` | 开 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `pluginSystemDefaultedOn` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `disabledPlugins` | [] | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `pluginConsents` | 已配置（值省略） | 待作者定 | 控制对应功能入口、集成或兼容设置。 | 待作者定 |
| `devPluginPaths` | 空 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `claudeAgentTeamsDefaultDisabledMigrated` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `sshRemoteCliControlExistingHostsMigrated` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `skipDeleteWorktreeConfirm` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `alwaysForceDeleteWorktrees` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `alwaysForceDeletePreservedBranches` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `skipCloseTerminalWithRunningProcessConfirm` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `skipDeleteAutomationConfirm` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `skipDeleteArtifactConfirm` | 关 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `skipDeleteChatConfirm` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `skipCodexRateLimitResetConfirm` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `defaultTaskViewPreset` | all | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `defaultTaskSource` | github | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `visibleTaskProviders` | ["github", "gitlab", "linear", "jira"] | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `visibleTaskProvidersDefaultedForJira` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `defaultRepoSelection` | 未设 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `defaultLinearTeamSelection` | 未设 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `opencodeSessionCookie` | 空 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `opencodeWorkspaceId` | 空 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `minimaxGroupId` | 空 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `minimaxUsageModels` | general | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `minimaxEndpoint` | overseas | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `zcodePlanSite` | zai | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `claudeOAuthUsageEnabled` | 开 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `agentCmdOverrides` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.claude` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.codebuddy` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.claude-agent-teams` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.openclaude` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.codex` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.qoder` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.qoder-cn` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.antigravity` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.aider` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.amp` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.kiro` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.crush` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.autohand` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.cline` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.command-code` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.continue` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.cursor` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.kimi` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.muse` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.zcode` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.mistral-vibe` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.qwen-code` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.rovo` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.hermes` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.copilot` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.grok` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.devin` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.ante` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.trae` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultArgs.droid` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentLaunchChoices` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentDefaultEnv` | 已配置（值省略） | 待作者定 | 控制代理启动、会话、模型或 AI 命令行为。 | 待作者定 |
| `agentYoloDefaultsMigrated` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `agentPermissionDefault` | full-access | 交由作者审批的模式，具体枚举待作者定 | 控制代理默认权限，当前为 full-access。 | 是 |
| `agentPermissionOverrides` | {} | 保持空 | 保存按代理指定的权限例外。 | 否 |
| `agentStatusHooksEnabled` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `claudeSubagentNavigationEnabled` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentWorkspaceTrustEnabled` | 开 | 待作者定 | 控制项目代理配置和钩子的信任提示。 | 待作者定 |
| `agentWorkspaceTrustExistingReposMigrated` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `codexTerminalServerIsolation` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `codexSharedServerWarning` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `tabAutoGenerateTitle` | 关 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `confirmClosePinnedTab` | 开 | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `editorPreviewTabsEnabled` | 开 | 保持现值 | 控制编辑器、Markdown 或差异阅读行为。 | 否 |
| `keepComputerAwakeWhileAgentsRun` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `terminalMacOptionAsAlt` | auto | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `terminalMacOptionAsAltMigrated` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `terminalJISYenToBackslash` | 关 | 保持现值 | 控制终端显示、行为或资源保留。 | 否 |
| `experimentalMobile` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `mobileEmulatorEnabled` | 开 | 待作者定 | 允许创建移动模拟器及代理访问。 | 待作者定 |
| `botsEnabled` | 开 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `mobileEmulatorDefaultDeviceUdid` | 未设 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `androidSdkPath` | 未设 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `mobileAutoRestoreFitMs` | 未设 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `mobilePairingConnectionMode` | automatic | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `mobilePairingCustomAddress` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `mobilePairingCustomAddresses` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `machineName` | 空 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `experimentalPet` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `experimentalActivity` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `experimentalActivityDefaultedOffForAllUsers` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `experimentalTerminalAttention` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `experimentalAgentHibernation` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `experimentalSharedCodexServers` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `agentHibernationIdleMs` | 1800000 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `experimentalNewWorktreeCardStyle` | 开 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `experimentalWorktreeCardV2` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `experimentalAppRail` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `experimentalAccountSwitching` | 关 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `experimentalActivityCenter` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `experimentalEphemeralVms` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `experimentalWslHosts` | 关 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `experimentalOrchestrationPanel` | 关 | 保持现值 | 控制对应功能入口、集成或兼容设置。 | 否 |
| `compactWorktreeCards` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `activeRuntimeEnvironmentId` | 未设 | 保持现值 | 控制服务连接、代理账户或运行时位置。 | 否 |
| `githubProjects.pinned` | [] | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `githubProjects.recent` | [] | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `githubProjects.lastViewByProject` | {} | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `githubProjects.activeProject` | 未设 | 保持现值 | 保存此项的应用偏好或本机功能状态。 | 否 |
| `commitMessageAi.enabled` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.agentId` | 未设 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.selectedModelByAgent` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.selectedModelByAgentByHost` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.discoveredModelsByAgent.codex` | 8 项（应用维护的列表） | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.discoveredModelsByAgentByHost.local.codex` | 8 项（应用维护的列表） | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.selectedThinkingByModel` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.customPrompt` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `commitMessageAi.customAgentCommand` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.enabled` | 开 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.commitMessage.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.pullRequest.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.branchName.commandInputTemplate` | {basePrompt} | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `sourceControlAi.actions.conversationName.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.dictationCleanup.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.fixCommitFailure.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.fixPushFailure.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.fixChecks.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.resolveConflicts.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.actions.resolveComments.commandInputTemplate` | {basePrompt} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.agentId` | 未设 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.selectedModelByAgent` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.selectedModelByAgentByHost` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.discoveredModelsByAgent.codex` | 8 项（应用维护的列表） | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.discoveredModelsByAgentByHost.local.codex` | 8 项（应用维护的列表） | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.selectedThinkingByModel` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.customAgentCommand` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.instructionsByOperation.commitMessage` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.instructionsByOperation.pullRequest` | 空 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.instructionsByOperation.branchName` | 空 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `sourceControlAi.prCreationDefaults.draft` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.prCreationDefaults.useTemplate` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.prCreationDefaults.generateDetailsOnOpen` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.prCreationDefaults.openAfterCreate` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.launchActionDefaults` | {} | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.modelOverridesByOperation.dictationCleanup.selectedModelByAgent.codex` | gpt-6.1-terra | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `sourceControlAi.discoveredAtByAgentByHost.local.codex` | 1796548954733 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `voice.enabled` | 开 | 待 D 盘模型目录确认后决定 | 控制本机听写。 | 待作者定 |
| `voice.sttModel` | sense-voice-zh-en-ja-ko-yue | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `voice.modelsDir` | 空 | D 盘指定目录 | 指定语音模型缓存落点。 | 是 |
| `voice.dictationLanguage` | auto | 保持现值 | 控制语音模型与听写输入。 | 否 |
| `voice.dictationMode` | toggle | 保持现值 | 控制语音模型与听写输入。 | 否 |
| `voice.dictationHoldToRecord` | 开 | 保持现值 | 控制语音模型与听写输入。 | 否 |
| `voice.removeFillerWords` | 开 | 保持现值 | 控制语音模型与听写输入。 | 否 |
| `voice.terminalConfirmBeforeInsert` | 关 | 保持现值 | 控制语音模型与听写输入。 | 否 |
| `voice.openAiApiKeyConfigured` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `voice.microphoneDeviceId` | 空 | 保持现值 | 控制语音模型与听写输入。 | 否 |
| `voice.microphoneDeviceLabel` | 空 | 保持现值 | 控制语音模型与听写输入。 | 否 |
| `voice.unloadModelAfterMinutes` | 15 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `voice.aiCleanup` | 开 | 待作者定 | 启用模型整理听写，可能消耗额度。 | 待作者定 |
| `voice.aiCleanupConsentAgent` | codex | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `voiceDictationModeDefaultedToAuto` | 开 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `tabSwitchKeybindingSeed` | done | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `searchKeybindingSeed` | done | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `nonMacSearchKeybindingSeed` | done | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `floatingWorkspaceInSettings` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `nativeChatMarkNewMessages` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `nativeChatComposerDetails` | 关 | 保持现值 | 控制代理启动、会话、模型或 AI 命令行为。 | 否 |
| `claudeCodeThemeSyncOffer` | settled | 保持现值 | 控制应用界面、标签页或通知呈现。 | 否 |
| `telemetry.existedBeforeTelemetryRelease` | 关 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `telemetry.optedIn` | 开 | 待作者定 | 控制是否发匿名遥测。 | 待作者定 |
| `telemetry.installId` | 已配置（值省略） | 待作者定 | 记录遥测偏好或安装状态。 | 待作者定 |
| `telemetry.onboardingAgentSurfaceCohort` | control | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `telemetry.protectedMilestones.installCohort` | fresh | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `telemetry.protectedMilestones.meaningfulActivityDay` | 20793 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `telemetry.sharingWasOff` | 关 | 保持现值 | 记录遥测偏好或安装状态。 | 否 |
| `telemetry.sharingResumedDay` | 2026-12-03 | 保持现值 | 记录遥测偏好或安装状态。 | 否 |
| `deleteOrcaChatsWithWorkspace` | 开 | 关 | 删除工作区时联动清除 Orca 聊天。 | 是 |
| `deleteAgentTranscriptsWithWorkspace` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `deleteChatHistoryWithWorkspace` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `agentsSidebarMigratedFromExperimental` | 关 | 保持现值 | 记录默认值或版本迁移是否已应用，由 Orca 维护。 | 否 |
| `worktreeCardStyleInSettings` | 开 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |
| `activeClaudeManagedAccountIdsByRuntime` | 已配置（值省略） | 待作者定 | 控制服务连接、代理账户或运行时位置。 | 待作者定 |
| `newWorkspaceSetupOnly` | 关 | 保持现值 | 控制项目、工作区与工作树操作。 | 否 |

## D 盘独立配置及数据位置

| 设置项 | 当前值 | 建议值 | 理由 | 是否需作者手动改 |
| --- | --- | --- | --- | --- |
| agent-browser-config.json | {} | 保持空 | 代理浏览器独立覆盖项为空。 | 否 |
| http1-compatibility.json | schemeVersion=2；enabled=false；profileId=local-default | 保持关闭 | 记录 HTTP/1.1 兼容开关与所属配置。 | 否 |
| rollout-flags.json · mac-menu-bar-helper | on；100%；minVersion=1.4.284 | 保持 | 应用维护的 Mac 菜单栏发布标记。 | 否 |
| rollout-flags.json · legacy-journal-delete | on；10% | 保持 | 应用维护的旧 journal 迁移比例。 | 否 |
| orca-profile-index.json | 活动配置 local-default | 保持 | 索引活动 profile，实例标识省略。 | 否 |
| orca-runtime.json | 运行时存在，端点和令牌省略 | 保持由应用管理 | 包含进程、传输及运行时鉴权状态。 | 否 |
| Preferences | Electron 媒体、分区缩放、拼写字典 | 保持 | Chromium 保存界面缩放和本机编辑偏好。 | 否 |
| Local State | 系统加密信息、安装日期；密钥省略 | 保持由应用管理 | Electron 保存本机加密和安装元数据。 | 否 |
| D:/Orca/appdata-local | 活动守护进程资料在此 | 保持 D 盘 | 接收 Local Orca Junction 的本机运行数据。 | 否 |
| D:/Orca/dot-orca | agent-hooks | 保持 D 盘 | 接收用户 .orca Junction 的代理钩子。 | 否 |
| D:/Orca/OrcaWork | 有历史工作副本 | 仅用 D:/CodexSiteHandoff/v17-immersion 施工 | 历史检出保持原样，避免选为工人目录。 | 否，由协调者核对 |
| D:/Orca/updater | 有待处理的更新器资料 | 待作者定 | 未来安装目标及 C 盘写入未验证。 | 待作者定 |

仓库与主机配置记录中，当前仅本地主机参与本项目。日志、锁、账号数据、统计、聊天、运行记录、SQLite 备份和 Chromium 缓存未作为作者可设置项。界面中无法读取取值的自定义控件应以本机设置面板为准。
