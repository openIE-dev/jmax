#!/bin/bash
set -euo pipefail
root=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
mkdir bin
prefix=https://github.com/openIE-dev/jmax/releases/download
curl -fsSL --retry 3 "$prefix/notebook-0.1.34-rc.5/jmax-0.1.34-rc.5-x86_64-unknown-linux-gnu.tar" -o preview.tar
curl -fsSL --retry 3 "$prefix/pkg-v0.2.0/jmax-pkg-0.2.0-linux-x86_64.tar.gz" -o pkg.tgz
echo 'd56966bedfae298370528b50920cb20cbe3cf9d057baca30c25845452318c295  preview.tar' | sha256sum -c -
echo 'fdf0bb5b349b74608cf192012e34955c858332b2d911779efc9ccd380439b2f0  pkg.tgz' | sha256sum -c -
tar xf preview.tar
tar xzf pkg.tgz
cp "$(find . -type f -name jmax|head -1)" bin/
cp "$(find . -type f -name jmax-pkg|head -1)" bin/
export PATH="$work/bin:$PATH"
mkdir sdk stable
fetch() {
  curl --max-time 90 --retry 2 -fsSL "https://github.com/openIE-dev/jmax/releases/download/$1/$2" -o bundle
  echo "$3  bundle"|sha256sum -c -
}
fetch sdk-v0.1.0 jmax-sdk-0.1.0-linux-x86_64.tar.gz 5f691b1c6814f39c86cc1b33783ec4e3a8d2e5d9b586254aec60ec0677e45f58
tar -xzf bundle -C sdk
sdk=$(dirname "$(find "$work/sdk" -name python -type d|head -1)")
tar xzf "$root/jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz" -C stable
stable=$(find "$work/stable" -type f -name jmax|head -1)
preview="$work/bin/jmax"
tool="$work/bin/jmax-pkg"
cd "$root/examples/conformance/continuity-rc5"
python3 -B assemble.py projects.zip
python3 -B replay.py projects.zip "$sdk" "$tool" "$stable" "$preview"
python3 -B compatibility.py "$stable" "$preview"
python3 -B permissions.py "$preview"
python3 -B examples.py "$stable"
python3 -B examples.py "$preview"
echo PASS projects
