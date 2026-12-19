# Skydive CLI

**You direct your agent. It directs Skydive.**

English · [简体中文](https://github.com/Wangnov/skydive-cli/blob/main/README.zh-CN.md) · [Website](https://skydivecli.com/en/) · [Commands](https://skydivecli.com/en/#commands)

Any agent with shell access to your Mac can use OpenAI Skydive to operate desktop apps. Agents that can view images can inspect a window snapshot before taking the next step. The CLI works independently of any particular model or skill framework.

## Ask your agent to install it

Copy this into your agent's chat.

```text
Install Wangnov/skydive-cli for me
```

**For the installing agent** Read [INSTALL.md](https://github.com/Wangnov/skydive-cli/blob/main/INSTALL.md) first. Check existing commands, install via one channel, add the optional skill for your host when appropriate, then run `skydive --version` and `skydive status`. Leave macOS permission prompts to the user.

## Verify a task visually

```sh
skydive frame com.apple.calculator 'Open Calculator, clear it, then add 246 and 137. Leave the expression visible.'
```

The CLI prints one JSON object. This example shortens the absolute path.

```json
{"id":"ZK123456","state":"frame_ready","target":"com.apple.calculator","path":"…/ZK123456.png","source":"macos_snapshot"}
```

Have your agent open the image at `path`. If the display shows 383, run `skydive frame com.apple.calculator 'Multiply the current result by 7'` and check for 2,681.

## Manual installation

You need a Mac with Xcode Command Line Tools (`xcode-select --install`), an unlocked desktop and access to [Skydive](https://openai.com/index/meet-skydive/) in ChatGPT. This independent project is unaffiliated with OpenAI. Tested on Apple Silicon.

Homebrew is the recommended manual option. The second command optionally installs the skill. Replace `codex` with `claude`, `antigravity` or `agy` as appropriate.

```sh
brew install wangnov/tap/skydive-cli
bash "$(brew --prefix skydive-cli)/share/skydive-cli/install-skill.sh" codex
```

Alternatively, choose one of these packages. They run the same source via system Swift and may take a moment to start.

| Channel | Command |
|---|---|
| [npm](https://www.npmjs.com/package/skydive-skill) | `npm install -g skydive-skill` |
| [PyPI](https://pypi.org/project/skydive-cli/) | `uv tool install skydive-cli` or `python -m pip install skydive-cli` in a virtual environment |
| [crates.io](https://crates.io/crates/skydive-cli) | `cargo install skydive-cli --locked` |

The npm package named `skydive-cli` belongs to a different project. Check your installation with `skydive --version` and `skydive status`.

### Build from source

```sh
git clone https://github.com/Wangnov/skydive-cli.git
cd skydive-cli
make test
make install
export PATH="$HOME/.local/bin:$PATH"
skydive --version
skydive status
```

The default install location is `~/.local/bin`. Installation stops if the command already exists there. You may also run `./skydive`. Open Skydive in ChatGPT and complete setup. In macOS Privacy & Security, grant Accessibility and Screen Recording to the terminal or agent host running the command. Restart that host if needed. Look for `idle` and `screen_access: true` before sending work.

## Optional skill

[The skill](https://github.com/Wangnov/skydive-cli/blob/main/skills/skydive/SKILL.md) helps your agent choose a tool for each step. For example, Skydive can set up and inspect a Finder view while your agent moves files in bulk, checks for duplicates, and verifies the manifest. Upgrading the CLI leaves installed skill copies unchanged. Compare any local edits before updating them.

From the repository root, run the command for your host. The installer copies [SKILL.md](https://github.com/Wangnov/skydive-cli/blob/main/skills/skydive/SKILL.md) and preserves existing directories. Restart your agent session and check that it can find `skydive`.

| Agent | Command | Directory |
|---|---|---|
| Codex | `bash install-skill.sh codex` | ~/.agents/skills/skydive |
| Antigravity | `bash install-skill.sh antigravity` | ~/.gemini/antigravity/skills/skydive |
| Antigravity CLI | `bash install-skill.sh agy` | ~/.gemini/antigravity-cli/skills/skydive |
| Claude Code | `bash install-skill.sh claude` | ~/.claude/skills/skydive |

For another host, copy [skills/skydive](https://github.com/Wangnov/skydive-cli/tree/main/skills/skydive) to its supported skills directory or use the CLI directly. Try asking your agent to use Skydive to multiply 87 by 9 in Calculator and verify the screenshot.

## Commands

| Invocation | Result |
|---|---|
| `skydive status` | App-wide state, one of idle, working, active or unknown |
| `skydive frame BUNDLE_ID 'task'` | Snapshot of the specified app's frontmost visible standard window after idle |
| `skydive frame screen 'task'` | Main display snapshot, potentially including other apps |
| `skydive run 'task'` | Short annotation read with OCR |
| `skydive send 'task'` | Asynchronous submission with a local ID |
| `skydive wait ID` | Wait for a matching reply or load the cache |
| `skydive result ID` | Check the cache or visible label immediately |

## Privacy and limitations

* The CLI operates the official app via Accessibility and targeted keyboard events without reading account tokens. Skydive itself uses your account and can see and control the desktop. The bundle ID limits only the snapshot. Hide sensitive windows and keep secrets out of shell history.
* If the launcher is visible but the input field is missing, the CLI queries the controls at the center of the Skydive launcher through Accessibility and retries while the client is idle. It does not click the desktop. It preserves existing drafts. If detection still fails, click `Control computer` and check `skydive status` before retrying.
* Send one single-line task at a time, up to 800 UTF-16 units. Avoid using the desktop concurrently. The CLI relies on English UI labels that may change. A snapshot confirms capture only. Check the actual outcome. OCR can miss or misread labels, so use `wait` promptly after `send`.
* Exit codes are 0 for normal return, 1 for error and 2 for unconfirmed results. The CLI waits about 90 seconds. Skydive can continue after timeout. Check the app before retrying and use Stop Skydive to cancel.
* Images and text persist in `~/Library/Application Support/SkydiveAXCLI/` until manually deleted. To uninstall, remove the installed command using your package manager or remove the source-built binary. Remove your installed skill and cache as needed. Redact paths, snapshots and tasks before sharing reports.

## Development

`make test` compiles Swift and checks composer recovery, argument validation, and skill installation in a temporary home without sending desktop tasks. Use the Calculator example for a live check.

[MIT License](https://github.com/Wangnov/skydive-cli/blob/main/LICENSE)
