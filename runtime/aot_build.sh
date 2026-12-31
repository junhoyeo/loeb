#!/bin/sh
# Build a program of this repository with Lean's own code translated, see runtime/aot.md.
# usage: runtime/aot_build.sh [ENTRY] [OUTPUT], from the root of the repository.
# LEAN_LIB is the lib/lean directory of Lean 4.35.0. The source tree with the generated files is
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
"$gen" "$lib" Lean runtime/aot_functions.txt "$tree/new"
rsync -a --delete --exclude /.build --exclude /.git --exclude '/new' --exclude '/runtime/aot_code_*' --exclude /runtime/aot_table.blood ./ "$tree/src/"
# Keep the time of a file that did not change, so that a second build is short.
for f in "$tree/src/runtime"/aot_code_*.blood; do [ ! -e "$f" ] || [ -e "$tree/new/${f##*/}" ] || rm "$f"; done
rsync -c "$tree/new/"*.blood "$tree/src/runtime/"
rm -rf "$tree/new"
case $out in /*) ;; *) out=$root/$out ;; esac
cd "$tree/src"
${BLOOD:-blood} build "$entry" --release -o "$out"
