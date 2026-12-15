#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.elan/bin:$PATH"
v="$PWD/../venv/bin/python"
out="${1:?Pass a new output directory}"
if [[ -e "$out" ]]; then echo "Refusing to replace an existing run" >&2; exit 1; fi
shasum -a 256 -c manifest.sha256
shasum -a 256 -c rules.sha256
test "$(git -C ../mathlib4 rev-parse HEAD)" = b5eba595428809e96f3ed113bc7ba776c5f801ac
test "$(git -C ../mathagent rev-parse HEAD)" = 003d7deb8f73b88714572c965f32b1ffb071efc7
"$v" -B -c 'from importlib.metadata import version; assert version("lean-interact")=="0.11.6"'
for part in preflight adapter defaults inventory provenance choose compare audit score; do
  echo "$part"
  "$v" -B "$part.py" "$out"
done
