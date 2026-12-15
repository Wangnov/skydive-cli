set -euo pipefail
./skydive --help | grep -q '"usage"'
./skydive --version | grep -q '0.1.0'
reject() {
  local output code=0
  output=$(./skydive "$@") || code=$?
  [[ $code == 1 && "$output" == *"$expected"* ]]
}
expected='参数错误'
reject status extra
reject run
reject nope
expected='无效任务编号'
reject result ../secret
reject wait ZK12345A
expected='Bundle ID'
reject frame ../app test
reject frame $'com.apple.calculator\n' test
expected='单行任务'
reject send ' '
reject run $'ok\nmore'
reject send "$(printf '%0801d' 0)"
echo 'OK'
sandbox=$(mktemp -d)
trap 'rm -r "$sandbox"' EXIT
export HOME="$sandbox"
for agent in codex claude antigravity agy; do
  path=$(bash install-skill.sh "$agent")
  cmp skills/skydive/SKILL.md "$path"
  if bash install-skill.sh "$agent" 2>/dev/null; then exit 1; fi
done
