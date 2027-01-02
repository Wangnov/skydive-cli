# Install Skydive CLI 0.3.1

[English](README.md) · [简体中文](README.zh-CN.md) · [Latest stable release](https://github.com/Wangnov/skydive-cli/releases/latest)

[Privacy policy](https://skydivecli.com/en/privacy/) · [Code signing policy](https://skydivecli.com/en/signing/) · [隐私政策](https://skydivecli.com/privacy/) · [代码签名政策](https://skydivecli.com/signing/)

**Windows v0.3.1 is unsigned.** If Smart App Control blocks execution, stop and refer to [issue #3](https://github.com/Wangnov/skydive-cli/issues/3). Keep security settings intact. The GitHub archive, npm package and PyPI wheel contain the same Windows executable.

## For the installing agent

1. Work on the user's local desktop OS. Identify the OS, CPU and your host. Use macOS 14+ (Apple Silicon or Intel) or native Windows x64 (Windows 10 22H2 or later, .NET Framework 4.8). On Linux, WSL, Windows ARM, a container or a remote shell without access to the target desktop, explain the limitation. Do not install a random same-name package.
2. Inspect `type -a skydive` or `Get-Command skydive -All` and verify ownership before running an existing command. Upgrade an existing managed install through its original manager. For Homebrew use `brew update` then `brew upgrade wangnov/tap/skydive-cli` if needed. Never overwrite an unrelated executable or a modified skill. For a direct install, prefer the release archive below. Do not install a second copy.
3. Select the agent identifier for the current host. Codex uses `codex`, Claude Code uses `claude`, Antigravity uses `antigravity`, Antigravity CLI uses `agy`. For other hosts use `none` and copy the bundled `skills/skydive` only to a known supported skill directory. A shell-capable agent can always call the CLI directly.
4. Install once. Use the matching skill from the same release. If upgrading through a package manager, run the archive installer in skill-only mode. If a manager lags, report the installed and available versions instead of silently mixing them.
5. Resolve the final path, run `skydive --version` and `skydive status` only. Report version, path, skill location and readiness separately. If needed reopen the terminal or agent session to pick up PATH and skill changes. **Never submit a test task, capture a screen, log in, raise privileges or change security settings during installation.**

## Verified release archive

Use the [latest release API](https://api.github.com/repos/Wangnov/skydive-cli/releases/latest) to resolve a single stable tag. The examples below pin [v0.3.1](https://github.com/Wangnov/skydive-cli/releases/tag/v0.3.1). Replace `codex` with your host ID. No Node, Python, Rust or compiler is required. Inspect scripts before executing. Checksums detect corrupted downloads. These binaries do not have publisher signatures. Respect local execution policy.

### macOS

```bash
(
  set -eu
  dir=$(mktemp -d)
  cd "$dir"
  base=https://github.com/Wangnov/skydive-cli/releases/download/v0.3.1
  file=skydive-macos-universal.tar.gz
  curl -fLSs "$base/$file" -o "$file"
  curl -fLSs "$base/SHA256SUMS" -o SHA256SUMS
  grep -F "  $file" SHA256SUMS | shasum -a 256 -c -
  tar -xzf "$file"
  bash install.sh codex
)
```

For a managed CLI, substitute `bash install.sh codex --skill-only`. Direct installs use `$HOME/.local/bin/skydive`. If needed the installer adds the directory to the user's zsh or bash login profile. Use the absolute path in the current session.

### Windows x64

```powershell
$ErrorActionPreference = 'Stop'
$dir = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -Type Directory -Path $dir | Out-Null
$base = 'https://github.com/Wangnov/skydive-cli/releases/download/v0.3.1'
$file = 'skydive-windows-x64.zip'
$zip = Join-Path $dir $file
Invoke-WebRequest "$base/$file" -OutFile $zip -UseBasicParsing
Invoke-WebRequest "$base/SHA256SUMS" -OutFile "$dir\SHA256SUMS" -UseBasicParsing
$hash = (Get-FileHash -LiteralPath $zip).Hash
if ((Get-Content "$dir\SHA256SUMS") -notcontains "$hash  $file") { throw 'Checksum mismatch' }
Expand-Archive -LiteralPath $zip -DestinationPath "$dir\release"
& "$dir\release\install.ps1" -Agent codex
```

For a managed CLI add `-SkillOnly`. The installer adds `$HOME\.local\bin` to the user PATH. It recognizes official 0.2.0 and 0.2.1 Windows archives by SHA-256. If execution policy blocks a script, use a supported package manager or copy the verified executable and skill manually without overwriting custom files.

## Other channels

Choose one. npm and PyPI include the native programs. Cargo builds from source and needs Xcode Command Line Tools on Mac or Visual Studio Build Tools with the .NET Framework 4.8 SDK on Windows. Homebrew is Mac only.

```sh
npm install -g skydive-skill
uv tool install --refresh skydive-cli==0.3.1
cargo install skydive-cli --locked
brew install wangnov/tap/skydive-cli
```

For multiple Windows profiles, require 0.3.1 or later. If your mirror only offers earlier versions, use the verified GitHub archive. Python releases before 0.3.0 may install on Windows but only run on Mac.

The npm name `skydive-cli` is unrelated. For a local source build use `make` on macOS or `.\windows\build.ps1` on Windows.

## Uninstall

Use the original package manager for a managed installation. For a direct install, remove only the installed binary (`$HOME/.local/bin/skydive` on macOS or `$HOME\.local\bin\skydive.exe` on Windows) and its adjacent `.sha256` file. Remove the matching `skydive/SKILL.md` only if it is still the copy you installed. Keep custom skills and official client data intact.

If the installer added a PATH entry solely for this CLI, remove that entry from the Windows user PATH or remove the line `export PATH="$HOME/.local/bin:$PATH"` from the relevant macOS login profile (`.zprofile`, `.bash_profile`, `.bash_login` or `.profile`). Keep shared entries. See the [privacy policy](https://skydivecli.com/en/privacy/#delete) for optional removal of local tickets and screenshots.

## Readiness

An installed CLI can report `ready=false`. Let the user open Skydive in the ChatGPT desktop app, complete setup and keep the desktop unlocked. Automatic submission needs Mac Accessibility or compatible Windows UI privileges. If only `result_store` is true, manual submission with `prepare` and retrieval with `wait` are possible. Screen Recording may be needed for optional Mac snapshots only.

## 中文速查

Windows 版 0.3.1 尚未签名。若智能应用控制阻止运行，请停止安装并报告具体提示，保持安全设置不变。

让 Agent 在本机识别系统、处理器和宿主，优先使用同一稳定版的压缩包和 SHA256SUMS。已有包管理器安装时沿用原渠道，只更新对应 Skill。Mac 运行 `bash install.sh codex`，Windows x64 运行 `.\install.ps1 -Agent codex`。将 codex 换成 claude、antigravity 或 agy 即可适配其他宿主。保留自定义文件。安装后只检查路径、版本、Skill 和状态，不派发任务，不自动授权。安装成功与客户端可派发是两件事。
