#!/bin/sh
# Fetch lean4export at tag v4.35.0 into .build/lean4export and build it with lake.
#
#   sh bench/export/setup.sh [DEST]
#
# DEST defaults to .build/lean4export under the repository root. The checkout is
# reused when it is already at the pinned commit; the build is incremental.
set -eu

DEST=${1:-"$(dirname "$0")/../../.build/lean4export"}
COMMIT=5a9a355dc6c5fd82b69058d433e2ae2e8dfbf8fe
REPO=https://github.com/leanprover/lean4export.git

mkdir -p "$(dirname "$DEST")"
if [ -d "$DEST/.git" ]; then
  HEAD=$(git -C "$DEST" rev-parse HEAD)
  if [ "$HEAD" != "$COMMIT" ]; then
    echo "error: $DEST is at $HEAD, expected $COMMIT" >&2
    exit 1
  fi
else
  rm -rf "$DEST"
  git clone --quiet --depth 1 --branch v4.35.0 "$REPO" "$DEST"
  HEAD=$(git -C "$DEST" rev-parse HEAD)
  if [ "$HEAD" != "$COMMIT" ]; then
    echo "error: tag v4.35.0 of lean4export is at $HEAD, expected $COMMIT" >&2
    exit 1
  fi
fi

# The checkout pins leanprover/lean4:v4.35.0 in lean-toolchain; elan's lake builds with it.
# `Export.Parse` (the reader the oracle bench/export/Replay.lean uses) is not a default target.
( cd "$DEST" && lake build && lake build Export.Parse )
echo "lean4export: $DEST at $COMMIT, binary $DEST/.lake/build/bin/lean4export"
