# Skydive CLI

[简体中文](README.zh-CN.md) · [Install](INSTALL.md) · [Releases](https://github.com/Wangnov/skydive-cli/releases) · [Optional skill](skills/skydive/SKILL.md)

**Any agent. One prompt. Skydive.**

Send this to Codex, Claude Code, Antigravity or another agent with local shell access.

```text
Install Wangnov/skydive-cli for me
```

**Installing agent:** [Read INSTALL.md first](INSTALL.md). Check the local OS and existing installation, install the correct CLI and matching skill, then report version and readiness. Do not run a desktop task during setup.

## Platforms

| Platform | CLI and Skill | Optional frame |
|---|---|---|
| macOS 14+ · Apple Silicon and Intel | [Universal download](https://github.com/Wangnov/skydive-cli/releases/download/v0.3.1/skydive-macos-universal.tar.gz) | Window or main screen |
| Windows 10 22H2+ · x64 | [Windows ZIP](https://github.com/Wangnov/skydive-cli/releases/download/v0.3.1/skydive-windows-x64.zip) | Text replies only |

Both platforms submit desktop tasks to OpenAI Skydive and return matched SQLite replies as JSON. Agents can call the CLI without a skill. Linux, WSL and native Windows ARM are unsupported.

**Windows v0.3.1 is unsigned.** If Smart App Control blocks it, keep protection enabled and follow [issue #3](https://github.com/Wangnov/skydive-cli/issues/3). See the [Code signing policy](https://skydivecli.com/en/signing/) and [Privacy policy](https://skydivecli.com/en/privacy/).

## Manual installation

[Verify the release checksums](INSTALL.md) or choose one channel. npm and PyPI ship native programs. Cargo needs platform build tools. Homebrew is for Mac.

```sh
npm install -g skydive-skill
uv tool install --refresh skydive-cli==0.3.1
cargo install skydive-cli --locked
brew install wangnov/tap/skydive-cli
```

## Using Skydive

Open Skydive in the ChatGPT desktop app. Complete setup yourself and keep the desktop unlocked. The CLI uses macOS Accessibility or Windows UI Automation to submit tasks. Text replies require no Screen Recording permission. Optional macOS snapshots may need it. **Skydive itself can see and control the desktop.** Hide sensitive windows and avoid confidential task text.

```sh
skydive --version
skydive status
skydive run 'Return exactly Il1i-LI0O-83. Do not open or change anything.'
```

The last command submits a real task and uses your account quota. An example reply with shortened metadata follows.

```json
{"id":"ZK123456","state":"result","text":"Il1i-LI0O-83","source":"skydive_task_title","request_matched":true}
```

## Commands

| Command | Behavior |
|---|---|
| `skydive status` | Check `ready` for automatic submission and `result_store` for database access. |
| `skydive run [--url] 'task'` | Submit once and wait up to about 90 seconds for a matched reply. |
| `skydive send [--url] 'task'` | Submit once and wait briefly for a task ID or an immediate result. |
| `skydive prepare [--url] 'task'` | Produce a tagged `request` and an ID without touching the desktop. Submit that exact request once in Skydive. |
| `skydive wait ID` | Wait for the matching completed record. |
| `skydive result ID` | Check the same record immediately. |

For a visual check on macOS, use `skydive frame com.apple.calculator 'Calculate 246 + 137 and leave the result visible'`. This submits a new task. After the matching task finishes and Skydive is idle, open the local PNG at `path` when `state=frame_ready`. This is a desktop snapshot, independent of the text reply. Use `result ID` for the reply. Only use `screen` instead of a bundle ID with explicit permission to capture the main display. Missing windows never trigger a full-screen fallback. PNGs stay in the local ticket directory until deleted. Windows supports text replies only.

Use one single-line task at a time, up to 800 UTF-16 units, without leading or trailing whitespace. Preserve existing drafts. On Windows, check `store` and `uia` separately. Multiple profiles require exactly one task database held by the official client. If `state` is `controls_unavailable` or `access_denied` but `result_store` is true, use a standard PowerShell session as follows.

```powershell
$t = skydive prepare 'Return the selected document title' | ConvertFrom-Json
$t.request
# Submit the entire displayed request in Skydive once, including its marker.
skydive wait $t.id
```

For automatic dispatch, the Windows terminal must be able to access the official app's controls. This can require an administrator terminal under the same account. Review the source before elevating. The CLI never elevates itself. On macOS, grant Accessibility to your terminal or agent host for automatic submission. The read-only commands do not need UI access.

## What a result proves

The CLI records the high-water task ID, a digest of the complete request, and a random end marker. It opens a single active Skydive schema 4 database read-only. A reply must match a new typed request, its task and submission IDs, the completed state, and a title in the expected format. If a reply cannot be matched, it fails closed. The [task-title approach](https://github.com/PallavAg/skydive-mac-cli/blob/main/docs/title-replies.md) relies on an undocumented client format that may change.

`--url` accepts an absolute HTTP(S) URL and returns the original characters, including case, escapes and fragments. It never visits the address. **Matching identifies the recorded reply.** The model can still supply an incorrect value or shorten the answer before writing the marker. Verify consequential results against the source file, service or business record. This is not a signed attestation.

Exit 0 indicates a normal command return. Only `state=result` contains a successful answer. Exit 1 means invalid arguments or an unmet prerequisite. Exit 2 means a failed, pending or unconfirmed outcome. Recheck the ID before doing anything else. If Windows reports `paused`, check the prompt in Skydive and reuse the same ID with `wait`. A timeout does not stop a task. Choose Stop Skydive in the official app to cancel.

Task text and titles can remain in the official app. The CLI saves local matching metadata under `~/Library/Application Support/SkydiveAXCLI/tickets-v1` or `%LOCALAPPDATA%\SkydiveAXCLI\tickets-v1`. It does not read credentials or conversation history. A missing receipt, deleted record, inaccessible database or ambiguous profile can prevent retrieval.

## Development

On a Mac, use `make test`. On Windows, use `.\windows\build.ps1 -Tests`. Tests use synthetic records without submitting tasks. See [Windows details](windows/README.zh-CN.md) and [the release notes](CHANGELOG.md).

Independent project, unaffiliated with OpenAI. [MIT License](LICENSE)
