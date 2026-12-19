# Skydive CLI

**你指挥 Agent，它指挥 Skydive。**

简体中文 · [English](https://github.com/Wangnov/skydive-cli/blob/main/README.md) · [官网](https://skydivecli.com/) · [命令速查](https://skydivecli.com/#commands)

任何能在 Mac 上执行本地命令的 Agent 都可以调用 OpenAI Skydive。能读图的 Agent 还可以检查窗口截图，再决定下一步。无需绑定特定模型或安装 Skill。

## 让 Agent 安装

复制这句话，发给你的 Agent。

```text
为我安装 Wangnov/skydive-cli
```

**给执行安装的 Agent** 请先读 [INSTALL.md](https://github.com/Wangnov/skydive-cli/blob/main/INSTALL.md)，检查已有命令，选择一种安装方式，按需安装当前宿主的 Skill，再运行 `skydive --version` 和 `skydive status`。请用户本人完成 macOS 授权。

## 看图验收

```sh
skydive frame com.apple.calculator '打开系统计算器，清零后计算 246 加 137，保留算式'
```

CLI 向标准输出写一条 JSON。下方是示意，实际 path 为本机绝对路径。

```json
{"id":"ZK123456","state":"frame_ready","target":"com.apple.calculator","path":"…/ZK123456.png","source":"macos_snapshot"}
```

让 Agent 打开 path 核对结果。如果画面显示 383，就可以继续执行 `skydive frame com.apple.calculator '用当前结果乘以 7'`，再核对是否显示 2681。

## 手动安装

需要可用的官方 Skydive、已登录且解锁的 macOS 图形会话以及 Xcode 命令行工具。首次安装开发工具可运行 `xcode-select --install`。本项目是独立的第三方工具，与 OpenAI 无隶属关系。已在 Apple Silicon Mac 上验证。

推荐使用 Homebrew 安装。下方第二行可选，按需将 codex 换为 claude、antigravity 或 agy。

```sh
brew install wangnov/tap/skydive-cli
bash "$(brew --prefix skydive-cli)/share/skydive-cli/install-skill.sh" codex
```

也可以选择以下一种方式安装。每个包都提供 `skydive` 命令，使用系统 Swift 运行相同源码，启动时会有短暂编译开销。

| 渠道 | 安装命令 |
|---|---|
| [npm](https://www.npmjs.com/package/skydive-skill) | `npm install -g skydive-skill` |
| [PyPI](https://pypi.org/project/skydive-cli/) | `uv tool install skydive-cli` 或在虚拟环境中运行 `python -m pip install skydive-cli` |
| [crates.io](https://crates.io/crates/skydive-cli) | `cargo install skydive-cli --locked` |

安装后运行 `skydive --version` 和 `skydive status`。注意 npm 上的 `skydive-cli` 属于其他项目。

### 从源码安装

```sh
git clone https://github.com/Wangnov/skydive-cli.git
cd skydive-cli
make test
make install
export PATH="$HOME/.local/bin:$PATH"
skydive --version
skydive status
```

默认安装到 ~/.local/bin，遇到同名文件会停止。也可直接用 ./skydive。先在 ChatGPT 中打开 Skydive 并完成设置。在 macOS 的「隐私与安全性」里按系统提示为实际运行命令的终端或宿主授权「辅助功能」和「屏幕录制」，必要时重启宿主。成功时 status 显示 idle 和 screen_access 为 true。

## 安装 Skill（可选）

[Skill](https://github.com/Wangnov/skydive-cli/blob/main/skills/skydive/SKILL.md) 会按步骤选择工具。比如整理下载目录时，Skydive 负责访达操作和视觉检查，当前 Agent 用本地工具批量移动、查重并核对清单。升级 CLI 后，已有的 Skill 副本需要另行更新，请先比对本地修改。

在仓库根目录选择对应的一行。脚本只复制同一份 SKILL.md，已有目录不会覆盖。安装后重新启动对应 Agent 会话，并确保它能运行 skydive。

| Agent | 命令 | 安装目录 |
|---|---|---|
| Codex | `bash install-skill.sh codex` | ~/.agents/skills/skydive |
| Antigravity | `bash install-skill.sh antigravity` | ~/.gemini/antigravity/skills/skydive |
| Antigravity CLI | `bash install-skill.sh agy` | ~/.gemini/antigravity-cli/skills/skydive |
| Claude Code | `bash install-skill.sh claude` | ~/.claude/skills/skydive |

其他 Agent 可以将 [skills/skydive](https://github.com/Wangnov/skydive-cli/tree/main/skills/skydive) 复制到宿主支持的技能目录，或直接运行 CLI。试着告诉 Agent「用 Skydive 打开计算器算 87 乘 9，看图核对结果」。

## 命令

| 调用 | 返回 |
|---|---|
| `skydive status` | 整个客户端的 idle、working、active 或 unknown 状态 |
| `skydive frame BUNDLE_ID '任务'` | 等待任务结束，截取指定应用最前面的可见普通窗口 |
| `skydive frame screen '任务'` | 显式截取整个主屏幕，可能包含其他应用 |
| `skydive run '任务'` | 尝试识别带编号的单行标注，返回 text |
| `skydive send '任务'` | 异步派发文字任务并返回本地编号 |
| `skydive wait ID` | 等待文字结果或取回已缓存的结果 |
| `skydive result ID` | 立即检查缓存或可见文字标注 |

## 使用边界与隐私

* 工具通过辅助功能和定向键盘事件操作官方客户端，不读取账户令牌。Skydive 本身会使用当前账户、查看屏幕并控制桌面。Bundle ID 仅限制 CLI 的截图范围。请先收起敏感窗口，任务参数可能进入 shell 历史。
* 浮窗已显示但读不到输入框时，CLI 会通过辅助功能查询 Skydive 浮窗中心的控件，在客户端空闲时重试，不点击桌面。已有草稿会保留。若仍未识别，请点开 `Control computer`，用 `skydive status` 核对后再试。
* 一次派发一条单行指令，最长 800 个 UTF-16 单元。运行时避免操作电脑。CLI 依赖英文菜单和控件名称，官方更新可能导致失效。截图是客户端回到空闲状态时的本机画面，无法保证任务成功。标注 OCR 可能遗漏或误读，异步派发后请及时 wait。
* 退出码 0 表示命令正常返回，1 表示错误，2 表示没有确认结果。等待约 90 秒后超时，客户端可能仍在执行。先检查状态和实际操作结果，切勿自动重复提交。如需中止，请使用官方客户端的 Stop Skydive。
* 截图和短文本存于 `~/Library/Application Support/SkydiveAXCLI/`，保留至手动删除。卸载时删除自己安装的可执行文件和对应的 Skill 目录，按需清理缓存。反馈问题前请移除私人路径、截图及任务数据。

## 开发

`make test` 在本机编译 Swift，检查输入框恢复逻辑、参数边界和临时目录中的 Skill 安装行为，不会派发真实任务。桌面验收请使用上面的计算器例子。

[MIT 许可证](https://github.com/Wangnov/skydive-cli/blob/main/LICENSE)
