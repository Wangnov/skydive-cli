# Skydive CLI · Windows x64

版本 `0.2.1`。下载预编译包或从源码构建，详见[安装指南](../INSTALL.md)。

## 先看可用状态

```powershell
skydive --version
skydive status
```

如果当前目录有未安装的程序，请使用 `.\skydive.exe`。同一个 Windows 账号下，普通 PowerShell 可以运行 `prepare`、`result` 和 `wait`。当 `result_store` 为 true 时，结果读取通道可用。`ready` 表示能否自动派发。

Skydive 桌面端拥有 UIAccess，部分机器的普通终端无法访问输入框。若返回 `access_denied`，可用下方的手动派发方式。自动派发需要在同一用户可以访问 Skydive 控件的终端中运行。本机验证使用了管理员 PowerShell，CLI 自身不会提权。请先检查源码，仅在信任该程序时以管理员身份运行。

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
- 实测环境为 Windows 10 22H2，OpenAI.Codex 26.1215.5372.0。一次真实文本测试返回了完全相同的 `Il1i-LI0O-83`。URL 使用本地模拟数据测试，没有打开网页。
- 卸载时只需移除自己安装的命令文件。需要时可移除上述本地凭据目录。保留官方客户端及其任务库。
