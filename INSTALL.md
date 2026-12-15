# Install Skydive CLI for your user

[English reference](README.md) · [中文安装说明](README.zh-CN.md)

Use this guide when the user asks you to install Wangnov/skydive-cli. It works with any agent that can run commands on the user's Mac.

1. **Check first.** Confirm macOS with `uname -s`, then check `xcrun --find swift` and `type -a skydive`. If a command exists, verify its origin before running it. Reuse a working installation of this project. Preserve unrelated executables and existing skills. Do not install multiple copies.
2. **Choose one channel.** Prefer `brew install wangnov/tap/skydive-cli` if Homebrew is available. Otherwise use `npm install -g skydive-skill`, `uv tool install skydive-cli`, or the source instructions in the README. The npm package `skydive-cli` is unrelated. No elevated privileges are needed for a user-local source install.
3. **Optional skill.** For a supported host, use the matching command in the README. With Homebrew the script lives at `$(brew --prefix skydive-cli)/share/skydive-cli/install-skill.sh`. Otherwise use the script from the [repository](https://github.com/Wangnov/skydive-cli) root. Only configure the current host. For other hosts, use their documented skill location if known, or run the CLI directly. Do not guess a directory.
4. **Verify from the agent's shell.** Run `skydive --version` and `skydive status`. Report the installed path, version, whether the skill was added, and whether Skydive is ready. If the app is closed or permissions are missing, distinguish installation success from desktop readiness. Ask the user to open Skydive in ChatGPT and handle macOS permissions. Do not change privacy settings or issue desktop tasks as part of installation.

## 中文速查

确认是本机 macOS 环境，先检查 Swift 和已有命令来源。只选一个安装渠道，已有可用版本就复用。仅为当前宿主按需添加 Skill，其他 Agent 可直接调用 CLI。安装完成后检查路径、版本、客户端状态和权限。安装成功与桌面就绪分开报告。系统授权请用户本人处理，安装时无需派发桌面任务。
