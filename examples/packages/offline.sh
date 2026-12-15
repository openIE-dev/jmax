#!/usr/bin/env bash
# Run from a clean Linux work directory after check.py TOOL RUNTIME export.
set -euo pipefail
inputs=$(mktemp -d)
trap 'rm -rf "$inputs"' EXIT
cp "$1" "$inputs/jmax-pkg"
cp "$2" "$inputs/jmax"
cp "$3" "$inputs/trust.json"
cp "$4/canopy.jmb" "$inputs/"
bundle=$(sha256sum "$4/canopy.jmb" | cut -d' ' -f1)
lock=$(sha256sum "$4/JMax.lock" | cut -d' ' -f1)
chmod 755 "$inputs"
chmod 644 "$inputs/trust.json" "$inputs/canopy.jmb"
chmod 755 "$inputs/jmax" "$inputs/jmax-pkg"
images=(debian:bookworm debian:trixie)
if [ "$(uname -m)" = aarch64 ];then images+=(ubuntu:24.04);fi
for image in "${images[@]}";do
  id=$(docker image inspect --format '{{.Id}}' "$image")
  echo "IMAGE $image $id"
  docker run --rm --network none --read-only --user 65534:65534 --cap-drop ALL --security-opt no-new-privileges \
    --tmpfs /tmp:rw,noexec,nosuid,mode=1777 -v "$inputs:/input:ro" -e HOME=/tmp/new -w /tmp "$id" \
    sh -ec '
    test ! -e "$HOME"
    test "$(ls /sys/class/net)" = lo
    test "$(ls -A /input | wc -l)" = 4
    mkdir "$HOME"
    if [ "$3" = debian:bookworm ] && [ "$(uname -m)" = aarch64 ];then
      if /input/jmax-pkg restore /input/canopy.jmb "$1" /input/trust.json /input/jmax new/site 2>failure;then exit 1;fi
      grep -q "cannot start JMax.*GLIBC_2.39" failure
      test ! -e new/site
      echo "REJECT debian:bookworm aarch64 GLIBC_2.39 missing, no output"
      exit 0
    fi
    /input/jmax-pkg restore /input/canopy.jmb "$1" /input/trust.json /input/jmax new/site
    test "$(sha256sum new/site/JMax.lock | cut -d" " -f1)" = "$2"
    /input/jmax-pkg verify new/site /input/trust.json /input/jmax
    watts=$(/input/jmax-pkg run new/site /input/trust.json /input/jmax | tr -d " ")
    test "$watts" = 304.0
    echo "OFFLINE $(uname -m) lo 4 $watts $2 $1"
    ' sh "$bundle" "$lock" "$image"
done
