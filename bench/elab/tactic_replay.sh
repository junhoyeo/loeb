#!/usr/bin/env bash
# From the checkout root, with Mathlib's built dependency directories in LEAN_PATH.
set -euo pipefail
: "${1:?usage: tactic_replay.sh MATHLIB_ROOT OUTPUT_DIR}"
: "${2:?usage: tactic_replay.sh MATHLIB_ROOT OUTPUT_DIR}"
: "${LEAN_PATH:?include the Mathlib library search path}"
mkdir -p "$2"
dir=$(cd "$2"; pwd)
ml=$(cd "$1"; pwd)
lean=(elan run leanprover/lean4:v4.35.0 lean)
export LEAN_PATH="$dir:$LEAN_PATH:$("${lean[@]}" --print-prefix)/lib/lean"
sed '/^unsafe def main (/,$d' bench/elab/DumpEnv.lean > "$dir/DumpEnv.lean"
(cd "$dir"; nice "${lean[@]}" -o DumpEnv.olean DumpEnv.lean)
nice blood build loeb.elab.tactic_replay_cli.main --release -o "$dir/replay"
for path in Basic/Logic/Basic Logic/Function/Basic Data/List/Basic Logic/Relation; do
    folder="$dir/${path//\//_}"
    module="Mathlib.${path//\//.}"
    mkdir -p "$folder"
    nice "${lean[@]}" --run bench/elab/tactic_capture.lean "$ml/Mathlib/$path.lean" "$module" "$folder" > "$folder/oracle.jsonl"
    python3 bench/elab/tactic_replay.py "$folder" --plan > "$folder/plan"
    nice "$dir/replay" "$module" "$folder" "$folder/plan" > "$folder/blood.jsonl"
done
python3 bench/elab/tactic_replay.py "$dir" --results "$dir/results.json" --runtime "$dir/runtime.json"
