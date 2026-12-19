# Install Skydive CLI 0.2.1

[English](README.md) · [简体中文](README.zh-CN.md) · [GitHub Release](https://github.com/Wangnov/skydive-cli/releases/tag/v0.2.1)

## For an installing agent

Confirm the platform and check for an existing command with `type -a skydive` on Mac or `Get-Command skydive -All` in PowerShell. Verify its origin. Preserve unrelated executables and existing skill edits. Choose one installation method. Never change UAC, grant privacy permissions or submit a desktop task during installation.

Use an unlocked desktop with access to [Skydive](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows). Let the user complete setup in the ChatGPT app. Skydive can see and operate other apps. The CLI uses the local database for replies. Text replies need no Screen Recording permission. Only optional macOS `frame` snapshots may need it. Do not request capture access during installation.

## GitHub release

Download the archive for your platform and `SHA256SUMS` from the [release](https://github.com/Wangnov/skydive-cli/releases/tag/v0.2.1). Compare the exact archive name and checksum before unpacking. These builds have no publisher signature. If your OS blocks an unverified binary, review and build the source locally.

### Windows x64

Windows 10 22H2 or later with .NET Framework 4.8 and the system SQLite library. In PowerShell from your download folder, use a fresh destination.

```powershell
Get-FileHash .\skydive-windows-x64.zip -Algorithm SHA256
# Compare against SHA256SUMS before continuing.
Expand-Archive .\skydive-windows-x64.zip .\skydive-0.2.1
$bin = Join-Path $HOME '.local\bin'
New-Item -ItemType Directory -Path $bin -Force | Out-Null
[IO.File]::Copy((Resolve-Path .\skydive-0.2.1\skydive.exe).Path, (Join-Path $bin 'skydive.exe'), $false)
$env:Path = "$bin;$env:Path"
skydive --version
skydive status
```

The PATH change applies to this shell. Add the folder to your user PATH if needed. The app may run at a higher integrity level. Use `prepare` with manual submission and `wait` for a standard-user workflow. Automatic dispatch may need the same user's administrator terminal. Review the program before using elevated privileges.

### macOS

The universal binary supports Apple Silicon and Intel. Check that the official app supports your Mac. The executable is ad-hoc signed for local use, without notarization.

```sh
shasum -a 256 skydive-macos-universal.tar.gz
# Compare against SHA256SUMS before continuing.
mkdir skydive-0.2.1 && tar xzf skydive-macos-universal.tar.gz -C skydive-0.2.1
mkdir -p "$HOME/.local/bin"
test ! -e "$HOME/.local/bin/skydive" && test ! -L "$HOME/.local/bin/skydive" && install -m 755 skydive-0.2.1/skydive "$HOME/.local/bin/skydive"
export PATH="$HOME/.local/bin:$PATH"
skydive --version
skydive status
```

For automatic submission the terminal or agent host needs Accessibility. Restart that host after granting permission. Use `prepare`, `wait` and `result` without UI automation privileges.

## Build from source

```sh
git clone --branch v0.2.1 --depth 1 https://github.com/Wangnov/skydive-cli.git
cd skydive-cli
```

On macOS with Xcode Command Line Tools, run `make test` and `make install`. On Windows with the .NET Framework 4.8 SDK, run `.\windows\build.ps1 -Tests` and `.\windows\build.ps1 -Install`. Neither installer overwrites an existing executable.

### Mac package channels

The npm, Python and Cargo wrappers still use system Swift. The Homebrew formula builds from source. Package registries can lag GitHub Releases. Verify that the channel offers 0.2.1 before installing, then pick one.

```sh
brew install wangnov/tap/skydive-cli
npm install -g skydive-skill
uv tool install skydive-cli
cargo install skydive-cli --locked
```

The npm name `skydive-cli` belongs to an unrelated project. To pin the exact Mac wrapper from GitHub, install the downloaded `.tgz` via `npm install -g ./skydive-skill-0.2.1.tgz` or the wheel via `uv tool install ./skydive_cli-0.2.1-py3-none-any.whl`.

## Verify, upgrade or remove

Run `skydive --version` and `skydive status` from the actual agent shell. Report path, version, skill installation, `ready`, and `result_store` separately. If several Skydive profiles exist, do not delete any to force a match.

For the optional skill, use `bash install-skill.sh codex` from the Mac archive or source root. Replace `codex` with `claude`, `antigravity` or `agy` as appropriate. Windows users can copy `skills\skydive` from the archive into the host's supported skill directory. For Codex that is `$HOME\.agents\skills\skydive`. Compare existing copies first. Restart the agent session.

When upgrading, identify the old command, preserve it or uninstall through the original channel, then install one version. For removal, uninstall via the package manager or remove the exact executable you installed. Optional skill and local tickets can be removed separately. Leave the official database intact.

## 中文速查

先核对已有命令，按平台下载 GitHub 发布包及 SHA256SUMS。Windows 用 Get-FileHash，Mac 用 shasum。核对后解压，避免覆盖同名命令。Mac 的包管理器版本可能滞后，请确认版本为 0.2.1。Windows 请用 x64 压缩包或源码构建。系统权限由用户决定，安装时不要发送真实桌面任务。

先看 `result_store` 能否读取结果，再看 `ready` 能否自动提交。Windows 普通终端可以使用 `prepare` 生成请求，手动提交一次后用 `wait` 取回结果。详见[中文说明](README.zh-CN.md)。
