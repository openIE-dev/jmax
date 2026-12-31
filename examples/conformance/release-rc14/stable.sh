#!/bin/bash
set -eu
workdir=$(mktemp -d)
trap 'rm -rf "$workdir"' EXIT
export HOME="$workdir" TMPDIR="$workdir/"
(
  set -eu
  version=0.1.33
  target=aarch64-apple-darwin
  name="jmax-$version-$target"
  base="https://github.com/openIE-dev/jmax/releases/download/v$version"
  work=$(mktemp -d)
  cd "$work"
  curl -fLO "$base/$name.tar.gz"
  curl -fLO "$base/$name.tar.gz.sha256"
  if command -v sha256sum >/dev/null; then
    sha256sum -c "$name.tar.gz.sha256"
  else
    shasum -a 256 -c "$name.tar.gz.sha256"
  fi
  tar -xzf "$name.tar.gz"
  mkdir -p "$HOME/.local/bin"
  install -m 755 "$name/jmax" "$HOME/.local/bin/jmax"
  "$HOME/.local/bin/jmax" --version
)
test "$("$HOME/.local/bin/jmax" --version)" = 'jmax 0.1.33'
echo PASS stable
