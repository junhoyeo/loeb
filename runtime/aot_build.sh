#!/bin/sh
# Build a program of this repository with Lean's own code translated, see runtime/aot.md.
# usage: runtime/aot_build.sh [ENTRY] [OUTPUT] [TARGET], from the root of the repository.
# LEAN_LIB is the lib/lean directory of Lean 4.35.0. AOT_MATHLIB=1 also translates the tactics of
# Mathlib, Batteries, Aesop and Qq, which must be in LEAN_PATH. The source tree with the generated files is
# .build/aot, so the working tree does not change.
set -eu
entry=${1:-loeb.elab.main}
out=${2:-.build/loeb-elab}
root=$(pwd)
lib=${LEAN_LIB:-$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)/lib/lean}
tree=.build/aot
gen=.build/aot-gen
mkdir -p "$tree"
# Without the translation the generator is a small program.
${BLOOD:-blood} build loeb.aot_gen.main --release -o "$gen"
rm -rf "$tree/new"
path=$lib mods=Lean lists=runtime/aot_functions.txt
if [ "${AOT_MATHLIB:-0}" = 1 ]; then
    path=$lib:$LEAN_PATH mods=Lean,Mathlib.Tactic lists=$lists,runtime/aot_mathlib.txt
fi
"$gen" "$path" "$mods" "$lists" "$tree/new"
rsync -a --delete --exclude /.build --exclude /.git --exclude '/new' --exclude '/runtime/aot_code_*' --exclude /runtime/aot_table.blood ./ "$tree/src/"
# Keep the time of a file that did not change, so that a second build is short.
for f in "$tree/src/runtime"/aot_code_*.blood; do [ ! -e "$f" ] || [ -e "$tree/new/${f##*/}" ] || rm "$f"; done
rsync -c "$tree/new/"*.blood "$tree/src/runtime/"
rm -rf "$tree/new"
case $out in /*) ;; *) out=$root/$out ;; esac
cd "$tree/src"
target=${3:-}
set -- build "$entry" --release -o "$out"
if [ -n "$target" ]; then set -- "$@" --target "$target"; fi
${BLOOD:-blood} "$@"
