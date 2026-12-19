# Installing Wangnov/skydive-cli

When a user asks to install this repository, follow [INSTALL.md](INSTALL.md) for the latest stable GitHub release. Choose the user's local OS and the agent you are running in. Install the CLI and its matching skill by default for a supported host. Use one channel only. Check the resolved executable, version, skill and read-only status. Never send a task, capture the screen, change security settings or sign in as part of installation. Report any remaining setup separately.

For development, run `make test` on Mac or `.\windows\build.ps1 -Tests` on Windows. Regenerate website content with `python3 -B website/build.py` and check it with `python3 -B website/check.py`. Keep both READMEs and the skill in sync.
