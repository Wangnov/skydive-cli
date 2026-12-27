# Changelog

## 0.3.1

- Windows now identifies the active task database by the official process and its start time when multiple profiles exist. Ambiguous selections stop before submission.
- Windows reports database and UI Automation diagnostics separately. A focused input container alone does not count as an editor or proof of access denial.
- A paused task keeps its original ticket. Check Skydive and use `wait ID` instead of submitting again.

## 0.3.0

- One prompt installs the native CLI and matching skill on macOS 14+ or Windows x64 using the agent guide and platform installers.
- npm now bundles both native binaries. PyPI provides platform wheels. Cargo builds the native client on both platforms. Homebrew remains available on macOS.
- Setup preserves modified skills and checks existing commands. macOS snapshots remain optional. Installation never sends a task.

## 0.2.1

- macOS restores opt-in `skydive frame BUNDLE_ID TASK` and `skydive frame screen TASK`. A matched, completed task and an idle client are required. The default text commands never take screenshots.
- macOS now checks which task database the running Skydive app has open when multiple profiles exist. Ambiguous profiles block submission.
- Windows retains SQLite text replies. Both archives include the updated agent skill.

## 0.2.0

### Changes

- Added a native x64 Windows CLI alongside Swift on macOS.
- Switched both platforms to read-only lookup in the local Skydive task database. Matching checks the complete typed request, task and submission identities, completion state and a random end marker.
- Added `prepare` for manual dispatch and `--url` for HTTP(S) replies. A valid URL is returned without reformatting or visiting it.
- Added macOS and Windows CI builds, SQLite fixtures and release archives.

### Migration from 0.1.x

- Removed `frame`, image caches, screen capture and OCR from the CLI. Replace `frame BUNDLE_ID TASK` with `run TASK` for a short reply. Verify a file or an external action at its source.
- Check `status.result_store` for reads and `status.ready` for automatic submission. The old `screen_access` flag is gone. Read a successful answer from `text` when `state` is `result` and `request_matched` is true.
- `send` can return `submitted` or an immediate result. Save the local ID for `wait` and `result`. Version 0.1.x caches and previously installed skill copies are left in place. Review local edits before replacing the skill.
- This release expects one active schema 4 database. Skydive can change its private format. Replies are model-written task titles. Validate important outcomes independently.

## 0.1.2

[Composer recovery and agent guidance](https://github.com/Wangnov/skydive-cli/releases/tag/v0.1.2)
