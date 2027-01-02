#!/bin/sh
# Installs Blood and, with --lean, elan and the Lean toolchains that `make verify` uses.
# For the runners of GitHub Actions only. Every archive is checked against a pinned digest.
set -eu

BLOOD=0.0.28
ELAN=4.5.0

case "$(uname -s) $(uname -m)" in
  "Darwin arm64")
    blood=macos-arm64 blood_sha=67037f4b13d6e8eacfd9f320dac2a02f9f6fe393263bed06d02ba281db2d9ee1
    elan=aarch64-apple-darwin elan_sha=168e74a381e01c4d6d322f04dc72ab08fec416cbfb3aaa7805f209231f61acf6 ;;
  "Linux x86_64")
    blood=linux-x86_64 blood_sha=6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b
    elan=x86_64-unknown-linux-gnu elan_sha=797beeb1244d07a6887942f85b32b5c03339c5a69adbb24ffa6ca747eb6bd5e4 ;;
  "Linux aarch64")
    blood=linux-arm64 blood_sha=657610f36a2c0b04148a651f2f1308f58ef304e11f2991a4b7e0ad2207db1bce
    elan=aarch64-unknown-linux-gnu elan_sha=bcbd317af7c5b6a14c55cbaa601045f4bd2513ec36ae38cc0764bd894e270695 ;;
  *) echo "no pinned archives for $(uname -s) $(uname -m)" >&2; exit 1 ;;
esac

# fetch URL SHA256 DIRECTORY
fetch() {
  mkdir -p "$3"
  curl -fsSL --retry 3 -o "$3/archive.tar.gz" "$1"
  echo "$2  $3/archive.tar.gz" | shasum -a 256 -c -
  tar -xzf "$3/archive.tar.gz" -C "$3"
  rm "$3/archive.tar.gz"
}

tools=$RUNNER_TEMP/tools
fetch "https://github.com/anomalyco/blood/releases/download/v$BLOOD/blood-$BLOOD-$blood.tar.gz" "$blood_sha" "$tools/blood"
echo "$tools/blood" >>"$GITHUB_PATH"
"$tools/blood/blood" --version

if [ "${1:-}" = --lean ]; then
  fetch "https://github.com/leanprover/elan/releases/download/v$ELAN/elan-$elan.tar.gz" "$elan_sha" "$tools/elan"
  home=${ELAN_HOME:-$HOME/.elan}
  "$tools/elan/elan-init" -y --no-modify-path --default-toolchain none
  echo "$home/bin" >>"$GITHUB_PATH"
  for version in 4.35.0 4.37.1; do "$home/bin/elan" toolchain install "leanprover/lean4:v$version"; done
fi
