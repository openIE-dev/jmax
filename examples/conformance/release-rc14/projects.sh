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
(
  set -eu
  repo=https://github.com/openIE-dev/jmax
  files="$repo/releases/download/projects-0.1.34-rc.5"
  ref=9c1ecf8e98ce53c835d7900ef32e8d6781971a66
  source=https://raw.githubusercontent.com/openIE-dev/jmax
  for file in projects.zip offline.py SHA256SUMS SHA256SUMS.sig
  do
    curl -fsSL "$files/$file" -o "$file"
  done
  curl -fsSL "$source/$ref/conformance/evidence/notebook-rc2/allowed_signers" -o pinned
  ssh-keygen -Y verify -I jmax-build -n jmax-build -f pinned \
    -s SHA256SUMS.sig < SHA256SUMS
  shasum -a 256 -c SHA256SUMS
  unzip -q projects.zip
)
echo PASS projects
cd jmax-projects
engine="$(command -v jmax)"
tool="$(command -v jmax-pkg)"
version=$("$engine" --version)
case "$version" in
  "jmax 0.1.33") project=0.1.33 ;;
  "jmax 0.1.34-rc.5") project=0.1.34-rc.5 ;;
  *) echo "Choose a supported runtime" >&2; exit 1 ;;
esac
(
  set -eu
  cd "$project/packages"
  policy=catalog/trust.json
  "$tool" lock canopy catalog/registry "$policy" "$engine"
  "$tool" run canopy "$policy" "$engine"
  digest=$("$tool" bundle canopy "$policy" "$engine" canopy.jmb)
  "$tool" restore canopy.jmb "$digest" "$policy" "$engine" restored
  "$tool" run restored "$policy" "$engine"
)
(
  set -eu
  cd "$project/composition"
  policy=catalog/trust.json
  "$tool" lock plant catalog/registry "$policy" "$engine"
  "$tool" run plant "$policy" "$engine"
  "$tool" source plant "$policy" "$engine" combined.jm
  "$tool" profile plant "$policy" "$engine"
)
echo PASS restore
cd ..
docker pull python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
echo PASS image
engine="$(command -v jmax)"
python3 -IB offline.py projects --engine "$engine" \
  --companion "$(command -v jmax-pkg)" --archive projects.zip
printf '6*7\n' | python3 -IB offline.py run --engine "$engine"
echo PASS container
python3 -B "$root/examples/conformance/continuity-rc5/test_offline.py" offline.py "$engine" "$tool" projects.zip
echo PASS test_offline
