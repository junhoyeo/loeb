#!/bin/sh
# Compile the Lean side of the bridge into runtime/compiled (4.35.0) and
# runtime/compiled/v4.37.1 (4.37.1 when installed). Run from the repository root.
#   sh runtime/live/bundle.sh              # build v4.35.0, and v4.37.1 if installed
#   sh runtime/live/bundle.sh v4.35.0      # build only v4.35.0
#   sh runtime/live/bundle.sh v4.37.1      # build only v4.37.1
set -eu

build_one() {
    ver="$1"
    dest="$2"
    tc="leanprover/lean4:$ver"
    d=$(mktemp -d)
    trap 'rm -rf "$d"' EXIT
    cp runtime/convert_tactic_adapter.lean "$d/TacticAdapter.lean"
    cp runtime/FileRuntime.lean "$d/FileRuntime.lean"
    cp runtime/TacticWorker.lean "$d/TacticWorker.lean"
    prefix=$(elan run "$tc" lean --print-prefix)
    (
        cd "$d"
        for m in TacticAdapter FileRuntime; do
            LEAN_PATH="$d" elan run "$tc" lean -o "$m.olean" -c "$m.c" "$m.lean"
        done
        LEAN_PATH="$d" elan run "$tc" lean -c TacticWorker.c TacticWorker.lean
        elan run "$tc" leanc -O2 -Wl,-rpath,"$prefix/lib/lean" -Wl,-rpath,"$prefix/lib" \
            -L"$prefix/lib/lean" TacticAdapter.c FileRuntime.c TacticWorker.c -o loeb-worker -lleanshared -lInit_shared
    )
    mkdir -p "$dest"
    cp "$d/TacticAdapter.olean" "$d/FileRuntime.olean" "$d/loeb-worker" "$dest/"
    rm -rf "$d"
    trap - EXIT
}

target="${1:-all}"
if [ "$target" = "v4.35.0" ] || [ "$target" = "all" ]; then
    build_one v4.35.0 "$PWD/runtime/compiled"
fi
if [ "$target" = "v4.37.1" ]; then
    build_one v4.37.1 "$PWD/runtime/compiled/v4.37.1"
elif [ "$target" = "all" ] && elan toolchain list 2>/dev/null | grep -q "leanprover/lean4:v4.37.1"; then
    build_one v4.37.1 "$PWD/runtime/compiled/v4.37.1"
fi
