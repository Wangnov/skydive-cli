# Skydive CLI

[English](README.md) · [安装指南](INSTALL.md) · [下载版本](https://github.com/Wangnov/skydive-cli/releases) · [可选 Skill](skills/skydive/SKILL.md)

**一句话，让你的 Agent 调用 Skydive。**

把下面这句话发给 Codex、Claude Code、Antigravity 或其他能在本机执行命令的 Agent。

```text
为我安装 Wangnov/skydive-cli
```

**负责安装的 Agent 请先读 [INSTALL.md](INSTALL.md)**。识别系统、现有安装和当前宿主，安装对应 CLI 与 Skill，分别报告版本和就绪状态。安装期间不要派发桌面任务。

## 系统支持

| 系统 | CLI 与 Skill | 可选截图 |
|---|---|---|
| macOS 14 及以上 · Apple Silicon 和 Intel | [通用版](https://github.com/Wangnov/skydive-cli/releases/download/v0.3.1/skydive-macos-universal.tar.gz) | 应用窗口或主屏 |
| Windows 10 22H2 及以上 · x64 | [Windows 压缩包](https://github.com/Wangnov/skydive-cli/releases/download/v0.3.1/skydive-windows-x64.zip) | 仅文本回执 |

两个平台均可向 OpenAI Skydive 派发桌面任务，从本地 SQLite 读取匹配回复并返回 JSON。没有 Skill 的 Agent 也能直接调用 CLI。暂不支持 Linux、WSL 和原生 Windows ARM。

**Windows 版 0.3.1 尚未签名。** 如果智能应用控制阻止运行，请保持防护开启，关注 [Issue #3](https://github.com/Wangnov/skydive-cli/issues/3)。详见[代码签名政策](https://skydivecli.com/signing/)和[隐私政策](https://skydivecli.com/privacy/)。

## 手动安装

[核对发布包校验值](INSTALL.md)，或选择以下任一渠道。npm 和 PyPI 自带原生程序，Cargo 需要对应平台的构建工具，Homebrew 仅适用于 Mac。

```sh
npm install -g skydive-skill
uv tool install --refresh skydive-cli==0.3.1
cargo install skydive-cli --locked
brew install wangnov/tap/skydive-cli
```

## 使用 Skydive

先在 ChatGPT 桌面端打开 Skydive，自行完成首次设置并解锁桌面。CLI 通过 Mac 辅助功能或 Windows UI Automation 提交指令，读取文本无需录屏权限，可选截图可能需要录屏权限。**Skydive 本身可以查看和操作桌面。** 请收起敏感窗口，避免提交机密信息。

```sh
skydive --version
skydive status
skydive run '只返回 Il1i-LI0O-83，保留大小写，不打开或更改任何内容'
```

最后一条会派发真实任务，消耗账号额度。以下为省略部分字段的返回示例。

```json
{"id":"ZK123456","state":"result","text":"Il1i-LI0O-83","source":"skydive_task_title","request_matched":true}
```

## 命令

| 命令 | 作用 |
|---|---|
| `skydive status` | 查看 `ready` 是否可自动派发，`result_store` 是否可读取任务库。 |
| `skydive run [--url] '任务'` | 派发一次，最多等待约 90 秒。 |
| `skydive send [--url] '任务'` | 短暂等待，返回任务编号或已经完成的结果。 |
| `skydive prepare [--url] '任务'` | 仅生成完整的 `request` 和编号，由用户原样提交。 |
| `skydive wait ID` | 等待本次任务的完成记录。 |
| `skydive result ID` | 立即查询相同的任务记录。 |

一次派发一条单行任务，最多 800 个 UTF-16 单元，不含首尾空格。已有草稿时请先自行处理。Windows 可分别查看 `store` 和 `uia`。多个任务库并存时必须唯一确认官方客户端正在使用的库。若返回 `paused`，请先查看官方客户端提示，处理后用原编号继续等待。普通终端遇到 `controls_unavailable` 或 `access_denied` 且 `result_store=true` 时，可用以下方式操作。

```powershell
$t = skydive prepare '返回当前选中文档的标题' | ConvertFrom-Json
$t.request
# 将显示的完整指令原样提交给 Skydive 一次，保留末尾标记。
skydive wait $t.id
```

Windows 自动派发需要有权访问官方输入框的终端，部分机器需要同一账号下的管理员 PowerShell。请先检查源码。程序不会自动提权。macOS 自动派发需要给终端或 Agent 宿主辅助功能权限。两个平台的结果读取均不依赖界面权限。

在 Mac 上需要看图验收时，可用 `skydive frame com.apple.calculator '计算 246 加 137，保留结果画面'`。这会派发一次新任务。对应任务完成且客户端空闲后，若返回 `state=frame_ready`，请打开 `path` 指向的本机 PNG。它只记录截图时的桌面状态，文本回执可另用 `result ID` 查询。只有明确授权截取主屏时才用 `screen` 替代应用标识。找不到目标窗口会报错。图片保存在本机任务票据目录，直到手动删除。Windows 仅支持文本回执。

## 如何判断结果可信

CLI 记录提交前的最大任务编号、完整请求的 SHA-256 哈希值和随机尾标。它只读打开唯一活动的 schema 4 任务库，要求新任务的输入方式和请求全文匹配，核对任务编号、提交编号、完成状态及标题格式。无法确认就返回未确认状态。[任务标题回传思路](https://github.com/PallavAg/skydive-mac-cli/blob/main/docs/title-replies.md)依赖未公开的客户端数据结构，更新后可能失效。

`--url` 要求返回完整的 HTTP(S) 链接，保留原始大小写、转义与片段，不访问链接。**匹配成功说明返回值属于这条任务记录。** 模型仍可能写错答案或在尾标前省略内容。该记录没有官方签名，重要操作还应核对原始文件、服务接口或业务记录。

退出码 0 表示命令正常返回，只有 `state=result` 表示拿到了成功回复。1 表示参数或前置条件有误。2 表示失败、等待中或未确认。超时后客户端可能仍在执行，先查询同一编号，避免重复派发。需要中止时在客户端选择 Stop Skydive。

官方客户端可能保存任务原文和标题。CLI 保存用于匹配结果的任务票据，位置为 `~/Library/Application Support/SkydiveAXCLI/tickets-v1` 或 `%LOCALAPPDATA%\SkydiveAXCLI\tickets-v1`。CLI 不读取账户令牌或对话历史。票据遗失、任务被删除、任务库未打开或存在多个配置时，可能无法重取结果。

## 开发

Mac 执行 `make test`。Windows 执行 `.\windows\build.ps1 -Tests`。测试使用模拟数据，不派发真实任务。另见 [Windows 说明](windows/README.zh-CN.md) 和 [版本记录](CHANGELOG.md)。

独立项目，与 OpenAI 无隶属关系。[MIT 许可证](LICENSE)
