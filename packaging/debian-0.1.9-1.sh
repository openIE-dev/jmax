#!/usr/bin/env bash
# Repackage the original 0.1.9 binaries. Run beside the two original Debian
# downloads and their SHA256SUMS with dpkg-deb, coreutils and Bash on Linux.
set -euo pipefail
export SOURCE_DATE_EPOCH=1797302731 LC_ALL=C
umask 022
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
for arch in amd64 arm64; do
  src=jmax_0.1.9_${arch}.deb
  dst=jmax_0.1.9-1_${arch}.deb
  awk -v file="$src" '$2==file {print}' SHA256SUMS | sha256sum -c -
  test "$(dpkg-deb -f "$src" Package)" = jmax
  test "$(dpkg-deb -f "$src" Architecture)" = "$arch"
  test "$(dpkg-deb -f "$src" Version)" = 0.1.9
  root=$scratch/$arch
  dpkg-deb -R "$src" "$root"
  sed -i 's/^Version: 0.1.9$/Version: 0.1.9-1/' "$root/DEBIAN/control"
  (
    cd "$root/usr/share/doc/jmax"
    for file in COPYRIGHT LICENSE-MIT LICENSE-APACHE; do test -s "$file"; done
    { cat COPYRIGHT; printf '\nLICENSE-MIT\n\n'; cat LICENSE-MIT; printf '\nLICENSE-APACHE\n\n'; cat LICENSE-APACHE; } > copyright
    rm COPYRIGHT LICENSE-MIT LICENSE-APACHE
  )
  (cd "$root" && md5sum usr/bin/jmax usr/share/doc/jmax/copyright > DEBIAN/md5sums)
  find "$root" -exec touch -d "@$SOURCE_DATE_EPOCH" {} +
  dpkg-deb -Zxz -z6 --threads-max=1 --root-owner-group --build "$root" "$dst"
  dpkg-deb -x "$dst" "$scratch/test-$arch"
  cmp "$root/usr/bin/jmax" "$scratch/test-$arch/usr/bin/jmax"
  test "$(dpkg-deb -f "$dst" Version)" = 0.1.9-1
  sha256sum "$dst" > "$dst.sha256"
done
