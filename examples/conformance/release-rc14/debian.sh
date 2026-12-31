#!/bin/bash
# Install only into the disposable Ubuntu container.
set -euo pipefail
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cd "$d"
file=jmax_0.1.33_amd64.deb
for x in "$file" "$file.sha256";do
  curl -fsSL --retry 2 "https://github.com/openIE-dev/jmax/releases/download/v0.1.33/$x" -o "$x"
done
echo "bd90eab1840b1937b43da51fc8bfc8801f9425682209465f218e0daf8594d3e8  $file" | sha256sum -c -
docker run --rm --network none --cpus 1 --memory 512m -v "$PWD:/work:ro" -w /work ubuntu:24.04 bash -ec '
  arch=$(dpkg --print-architecture)
  file="jmax_0.1.33_${arch}.deb"
  sha256sum -c "$file.sha256"
  apt install -y "./$file"
  dpkg-query -W jmax
  test "$(jmax --version)" = "jmax 0.1.33"
  echo PASS deb
'
