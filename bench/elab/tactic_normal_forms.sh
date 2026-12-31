#!/usr/bin/env bash
# Run from the repository root with the four Mathlib modules built for Lean 4.35.0.
set -euo pipefail
: "${1:?usage: tactic_normal_forms.sh MATHLIB_ROOT OUTPUT_DIR}"
: "${2:?usage: tactic_normal_forms.sh MATHLIB_ROOT OUTPUT_DIR}"
: "${LEAN_PATH:?Include Mathlib and its dependency build directories in LEAN_PATH}"
ml=$(cd "$1" && pwd)
mkdir -p "$2"
out=$(cd "$2" && pwd)
lean=(elan run leanprover/lean4:v4.35.0 lean)
sysroot=$("${lean[@]}" --print-prefix)
export LEAN_PATH="$out:$LEAN_PATH:$sysroot/lib/lean"
# Keep the DumpEnv library but omit its executable entry point.
sed '/^unsafe def main (/,$d' bench/elab/DumpEnv.lean > "$out/DumpEnv.lean"
(cd "$out"; nice "${lean[@]}" -o DumpEnv.olean DumpEnv.lean)
nice blood build loeb.elab.tactic_trace_cli.main --release -o "$out/trace"
for path in Basic/Logic/Basic Logic/Function/Basic Data/List/Basic Logic/Relation; do
    stem=${path//\//_}
    mod=Mathlib.${path//\//.}
    file="$ml/Mathlib/$path.lean"
    nice "${lean[@]}" --run bench/elab/DumpSyntax.lean "$file" > "$out/$stem.syntax" 2> "$out/$stem.syntax.err"
    if grep -q 'error:' "$out/$stem.syntax.err"; then cat "$out/$stem.syntax.err" >&2; exit 1; fi
    nice "${lean[@]}" --run bench/elab/tactic_normal_forms.lean "$file" "$mod" > "$out/$stem.lean.jsonl"
    for mode in native dump; do
        nice "$out/trace" "$file" "$mod" "$out/$stem.syntax" "$mode" > "$out/$stem.$mode.commands" 2> "$out/$stem.$mode.log"
        python3 bench/elab/tactic_normal_forms.py "$out/$stem.lean.jsonl" "$out/$stem.$mode.log" > "$out/$stem.$mode.result.json"
    done
done
