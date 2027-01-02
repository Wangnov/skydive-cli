#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
agent=${1:-none}
case "$agent" in
  codex) root="$HOME/.agents/skills";;
  claude) root="$HOME/.claude/skills";;
  antigravity) root="$HOME/.gemini/antigravity/skills";;
  agy) root="$HOME/.gemini/antigravity-cli/skills";;
  none) root=;;
  *) echo 'Expected codex, claude, antigravity, agy or none' >&2; exit 1;;
esac
[[ $# -le 2 && ( -z ${2:-} || $2 == --skill-only ) ]] || exit 1
if [[ ${2:-} != --skill-only ]]; then
  [[ $(uname -s) == Darwin && $(sw_vers -productVersion | cut -d. -f1) -ge 14 && -x ./skydive ]] || { echo 'Use the macOS 14+ release archive.' >&2; exit 1; }
  bin="$HOME/.local/bin"
  dst="$bin/skydive"
  existing=$(command -v skydive || true)
  if [[ -L "$dst" || ( -n "$existing" && "$existing" != "$dst" ) ]]; then
    echo "Use the existing installation channel: $existing" >&2; exit 1
  fi
  mkdir -p "$bin"
  if [[ -e "$dst" ]] && ! cmp -s skydive "$dst"; then
    [[ -f "$dst" && -f "$dst.sha256" && $(shasum -a 256 < "$dst" | cut -d' ' -f1) == "$(cat "$dst.sha256")" ]] || { echo "Preserved unmanaged $dst" >&2; exit 1; }
  fi
  [[ ! -L "$dst.sha256" && ! -d "$dst.sha256" ]] || exit 1
  tmp=$(mktemp "$bin/.skydive.XXXXXXXX")
  trap 'rm -f "$tmp"' EXIT
  install -m 755 skydive "$tmp"
  mv -f "$tmp" "$dst"
  shasum -a 256 < "$dst" | cut -d' ' -f1 > "$dst.sha256"
  case ":${PATH}:" in
    *":$bin:"*) ;;
    *)
      case "${SHELL:-}" in
        */zsh) profile="${ZDOTDIR:-$HOME}/.zprofile";;
        */bash) profile="$HOME/.bash_profile"; if [[ ! -e $profile ]]; then
          for file in "$HOME/.bash_login" "$HOME/.profile"; do if [[ -e $file ]]; then profile=$file; break; fi; done
        fi;;
        *) profile=; echo "Add $bin to PATH for your shell" >&2;;
      esac
      line='export PATH="$HOME/.local/bin:$PATH"'
      if [[ -n $profile ]] && ! grep -Fqx "$line" "$profile" 2>/dev/null; then
        printf 'Adding %s to PATH in %s\n' "$bin" "$profile" >&2
        printf '\n%s\n' "$line" >> "$profile"
      fi
      ;;
  esac
  "$dst" --version
fi
if [[ -n $root ]]; then
  dest="$root/skydive/SKILL.md"
  if [[ -L "$dest" || -L "$root/skydive" ]]; then echo "Preserved link $dest"; exit 0; fi
  if [[ -e "$dest" ]] && ! cmp -s skills/skydive/SKILL.md "$dest"; then
    [[ -f "$dest" ]] && grep -Fqx "$(shasum -a 256 < "$dest" | cut -d' ' -f1)" skill-hashes.txt || { echo "Preserved custom skill $dest"; exit 0; }
  fi
  mkdir -p "$root/skydive"
  install -m 644 skills/skydive/SKILL.md "$dest"
  echo "$dest"
fi
