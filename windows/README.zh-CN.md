# Skydive CLI · Windows x64

版本 `0.3.1`。下载预编译包或从源码构建，详见[安装指南](../INSTALL.md)。

## 先看可用状态

```powershell
skydive --version
skydive status
```

如果当前目录有未安装的程序，请使用 `.\skydive.exe`。同一个 Windows 账号下，普通 PowerShell 可以运行 `prepare`、`result` 和 `wait`。当 `result_store` 为 true 时，结果读取通道可用。`ready` 表示能否自动派发。

### 分开判断任务库与窗口

`status` 同时检查两条通道。只有 `ready=true` 且 `result_store=true` 时才自动派发。`ui_access` 是官方客户端的标志，不能证明调用方看得见输入框。

| 观察到的状态 | 含义与操作 |
|---|---|
| `store.method=restart_manager` 且 `store.matched=1` | 有多个库，已按官方客户端 PID 和启动时间确认唯一持有者。仍需检查 `result_store`，确保库能读且结构兼容。 |
| `store.reason=no_match`、`ambiguous`、`client_required` 或 `probe_failed` | 无法唯一确认活动库。请在打开 Skydive 的同一用户桌面重新检查。不要删除其他库或 WAL、SHM 文件。 |
| `controls_unavailable` 且 `uia.focus=input_site` | 焦点在 WinUI 容器，无法核实可写的任务输入框。先展开 Control computer，在同一桌面检查。若仍然不可见，使用下方的手动提交方式。 |
| `access_denied` | Windows 明确拒绝了控件访问。`uia.failed_step` 和 `uia.hresult` 标明失败位置与错误码。 |
| `paused` | 请用户检查官方客户端的暂停提示。已有编号时处理完提示后调用 `skydive wait ID`，不要再发一次。 |
| `draft=true` | 有草稿，请先自行处理。CLI 不会覆盖。 |

`store.candidates` 是候选库数，`wal_shm` 是同时有这两个配套文件的库数。旧库可能留下两种文件。单库沿用原检查，不需要 Restart Manager。多库只选择当前官方实例唯一持有且有配套文件的库。派发时在写入和回车前重新确认进程与任务库。CLI 只查询文件占用，不关闭应用、不切换账号。

`uia.foreground`、`windows`、`nodes` 和 `editors` 描述当前终端可见的界面。控件数量少本身不代表权限错误。输入框收起时，能安全展开的按钮也可能使 `ready=true`，提交前仍须核实编辑框、焦点和完整文本。没有可用控件时不能根据窗口位置盲打。

实测 Windows 11 26300.10251、OpenAI.Codex 26.1218.6710.0。普通 PowerShell 只看到前台输入容器时，仍能使用 `prepare`、`wait` 和 `result`。同一用户的管理员 PowerShell 能识别 `TaskText` 并完成自动派发。不同版本的控件和权限可能不同。CLI 不会提权，安装期间不要提高 Agent 的权限。

## 自动派发

```powershell
skydive run '只返回字符串 Il1i-LI0O，不要操作其他应用'
skydive run --url '返回指定页面的完整链接，保留大小写、查询串和片段'
```

`run` 最多等待约 90 秒。`send` 确认新增记录后返回编号，供 `wait` 和 `result` 查询。使用一条单行指令，最多 800 个 UTF-16 单元。程序只在空白且已聚焦的官方输入框提交一次，已有草稿时拒绝发送。任务涉及桌面共享和账号用量。不要把口令、密钥或敏感链接放入任务。

## 普通终端手动派发

```powershell
$t = skydive prepare '只返回字符串 Il1i-LI0O，不要操作其他应用' | ConvertFrom-Json
$t.request
```

将输出的完整请求原样提交到 Skydive 一次，保留附加的标题格式和尾标。随后运行以下命令。CLI 不读取剪贴板。

```powershell
skydive wait $t.id
skydive result $t.id
```

`prepare --url` 和 `send --url` 同样支持 HTTP(S) 链接。URL 校验不改写原始字符串，不打开链接，也不确认目的地是否安全。

## 如何核对结果

返回内容只取自当前账号的 Skydive 本机任务库。派发和状态检查使用 Windows UI Automation。结果读取不依赖界面、截图、OCR、屏幕数量或剪贴板。`frame` 已禁用。实现参考了[通过任务标题返回结果的思路](https://github.com/PallavAg/skydive-mac-cli/blob/main/docs/title-replies.md)。

1. 只读打开唯一活动的 `primary.sqlite3`，要求 schema 4。派发前记下最大任务 ID、数据库路径摘要、完整请求摘要和随机尾标。Windows 当前用户的数据保护 API 保护本地凭据，文件放在 `%LOCALAPPDATA%\SkydiveAXCLI\tickets-v1`。
2. 只匹配新增的 typed 任务，核对请求原文摘要和内外任务 ID。首次匹配后固定任务 ID 与提交 UUID。存在多个匹配、任务库更换或提交编号不一致时拒绝返回。
3. 要求完成状态和带完整随机尾标的 `OK` 或 `NO` 标题。命令按原样提取中间文本。仅 `state=result` 表示接受了结果。未匹配、格式错误、超时或失败时不会猜测结果，也不会自动重发。
4. `result` 和 `wait` 都重新读取任务库。只解析含本次随机标记的新增记录。若任务已被清除、库已关闭或格式变更，可能无法重取。

这条通道验证记录与本次请求的关联。任务标题由模型产生，可能写错、遗漏或缩写，尤其是长文本。结束标记能发现丢失结尾的截断，无法发现保留标记的错误内容。本地数据库是未公开的实现细节，缺少官方签名。同一账号下的恶意写入不在防护范围内。重要结果应再与原始文件、业务 API 或独立记录比对。

退出码 0 代表命令正常完成。1 代表前置条件或参数有误。2 代表结果未确认、任务失败或等待超时。超时不会终止正在运行的 Skydive。

## 编译和测试

Windows x64、.NET Framework 4.8 及其 SDK，需包含 TlbImp。系统提供 winsqlite3.dll。进入 windows 目录运行以下命令。

```powershell
.\build.ps1 -Tests
.\build.ps1
.\build.ps1 -Install
```

- 测试不会派发桌面任务。普通构建生成 `build\skydive.exe`。安装目标为 `%USERPROFILE%\.local\bin\skydive.exe`，如果已有同名命令则停止。
- 早期单库测试环境为 Windows 10 22H2，OpenAI.Codex 26.1215.5372.0。一次真实文本测试返回了完全相同的 `Il1i-LI0O-83`。URL 使用本地模拟数据测试，没有打开网页。
- 卸载时只需移除自己安装的命令文件。需要时可移除上述本地凭据目录。保留官方客户端及其任务库。
