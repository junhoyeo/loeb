#!/bin/sh
# Installs the latest Löb release to ~/.loeb/bin.
#   curl -fsSL https://loeb.sh/install.sh | sh
set -eu

fail() {
  echo "loeb: $1" >&2
  exit 1
}

main() {
  repo=https://github.com/junhoyeo/loeb
  case "$(uname -s) $(uname -m)" in
    "Darwin arm64") platform=macos-arm64 ;;
    "Linux x86_64") platform=linux-x64 ;;
    "Linux aarch64" | "Linux arm64") platform=linux-arm64 ;;
    *) fail "there is no release for $(uname -s) $(uname -m). build it from source: $repo" ;;
  esac

  latest=$(curl -fsSLI -o /dev/null -w '%{url_effective}' "$repo/releases/latest")
  tag=${latest##*/}
  name=loeb-${tag#v}-$platform
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT

  curl -fsSL -o "$tmp/$name.tar.gz" "$repo/releases/download/$tag/$name.tar.gz"
  curl -fsSL -o "$tmp/SHA256SUMS.txt" "$repo/releases/download/$tag/SHA256SUMS.txt"
  cd "$tmp"
  grep " $name.tar.gz\$" SHA256SUMS.txt >expected || fail "no checksum for $name.tar.gz"
  if command -v sha256sum >/dev/null; then
    sha256sum -c expected >/dev/null || fail "the checksum does not match"
  else
    shasum -a 256 -c expected >/dev/null || fail "the checksum does not match"
  fi

  # GNU tar warns about macOS attributes in the archive.
  tar -xzf "$name.tar.gz" 2>/dev/null || fail "could not unpack $name.tar.gz"
  mkdir -p "$HOME/.loeb/bin"
  mv "$name/loeb" "$HOME/.loeb/bin/loeb"
  if [ -d "$name/runtime/compiled" ]; then
    mkdir -p "$HOME/.loeb/runtime"
    rm -rf "$HOME/.loeb/runtime/compiled"
    mv "$name/runtime/compiled" "$HOME/.loeb/runtime/compiled"
  fi
  echo "installed Löb ${tag#v} to ~/.loeb/bin/loeb"
  case ":$PATH:" in
    *":$HOME/.loeb/bin:"*) ;;
    *) echo "to run it, add this to your shell profile: export PATH=\"\$HOME/.loeb/bin:\$PATH\"" ;;
  esac
}

main
