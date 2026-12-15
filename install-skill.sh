#!/bin/bash
set -eu
cd "$(dirname "$0")"
case "${1:-}" in
  codex) root="$HOME/.agents/skills" ;;
  claude) root="$HOME/.claude/skills" ;;
  antigravity) root="$HOME/.gemini/antigravity/skills" ;;
  agy) root="$HOME/.gemini/antigravity-cli/skills" ;;
  *) echo "用法: bash install-skill.sh codex|claude|antigravity|agy" >&2; exit 1 ;;
esac
mkdir -p "$root"
mkdir "$root/skydive"
install -m 644 skills/skydive/SKILL.md "$root/skydive/SKILL.md"
printf '%s\n' "$root/skydive/SKILL.md"
