#!/usr/bin/env bash
# Run on native Linux from a directory containing the published .deb files
# and SHA256SUMS from each release under 0.1.9/ and 0.1.10/. Include the
# revision and its own .sha256 file in 0.1.9/, plus the 0.1.10 native tarball in 0.1.10/. Docker 29+ is required.
set -euo pipefail
case "$(uname -m)" in
  aarch64) arch=arm64 ;;
  x86_64) arch=amd64 ;;
  *) echo 'Use native Linux x86-64 or ARM64' >&2; exit 1 ;;
esac
test "$(uname -s)" = Linux
inputs=$(mktemp -d)
trap 'rm -rf "$inputs"' EXIT
for version in 0.1.9 0.1.10; do
  file=jmax_${version}_${arch}.deb
  cp "$version/$file" "$inputs/"
  awk -v file="$file" '$2==file {print}' "$version/SHA256SUMS" >> "$inputs/checksums"
done
file=jmax_0.1.9-1_${arch}.deb
cp "0.1.9/$file" "$inputs/"
awk -v file="$file" '$2==file {print}' "0.1.9/$file.sha256" >> "$inputs/checksums"
tarball=jmax-0.1.10-$(uname -m)-unknown-linux-gnu.tar.gz
cp "0.1.10/$tarball" "$inputs/"
awk -v file="$tarball" '$2==file {print}' "0.1.10/SHA256SUMS" >> "$inputs/checksums"
(cd "$inputs";test "$(wc -l <checksums)" = 4;sha256sum -c checksums; cat checksums)
for image in ubuntu:24.04 debian:trixie debian:bookworm; do
  docker image inspect --platform "linux/$arch" "$image" >/dev/null 2>&1 || docker pull --platform "linux/$arch" "$image"
  id=$(docker image inspect --format '{{index .RepoDigests 0}}' "$image")
  test "$(docker image inspect --platform "linux/$arch" --format '{{.Architecture}}' "$id")" = "$arch"
  echo "$image $id"
  for mode in new upgrade; do
    docker run --platform "linux/$arch" --rm -i --network none --memory 512m --cpus 2 --pids-limit 96 \
      -v "$inputs:/packages:ro" -w /packages "$id" bash -seu -- "$arch" "$mode" "$image" <<'INNER'
set -o pipefail
trap 'echo "Failed check at line $LINENO" >&2' ERR
arch=$1; mode=$2; image=$3
source /etc/os-release
test "$(dpkg --print-architecture)" = "$arch"
echo "$PRETTY_NAME $arch $mode $(getconf GNU_LIBC_VERSION)"
clean() {
  if command -v jmax >/dev/null; then exit 1; fi
  test ! -e /usr/bin/jmax
  test ! -d /usr/share/doc/jmax
  if dpkg-query -W jmax >/dev/null 2>&1; then exit 1; fi
}
install_version() {
  apt-get -qq -y install "/packages/jmax_${1}_${arch}.deb" >/tmp/install.log 2>&1 || { cat /tmp/install.log; exit 1; }
  apt-get check -qq
  test "$(dpkg-query -W -f='${Version}' jmax)" = "$1"
  test "$(jmax --version)" = "jmax ${1%%-*}"
  if [ "$1" = 0.1.10 ]; then
    dpkg -V jmax >/tmp/verify
    test ! -s /tmp/verify
    notices=/usr/share/doc/jmax/copyright
    for label in Copyright LICENSE-MIT LICENSE-APACHE; do grep -Fq "$label" "$notices"; done
    base=jmax-0.1.10-$(uname -m)-unknown-linux-gnu
    tar xzf "$base.tar.gz" -C /tmp "$base/jmax"
    test "$(sha256sum </tmp/$base/jmax)" = "$(sha256sum </usr/bin/jmax)"
    echo "PASS notices installed and 0.1.10 executable matches archive"
  fi
  echo "Installed $(jmax --version)"
}
clean
if [ "$image" = debian:bookworm ]; then
  if apt-get -y install "/packages/jmax_0.1.10_${arch}.deb" >/tmp/rejection 2>&1; then exit 1; fi
  grep -F 'libc6 (>= 2.39)' /tmp/rejection
  clean
  echo "PASS $arch $image rejected unmet libc6 dependency"
  exit 0
fi
printf 'let total = 0\nfor i in [1..=4]:\n  total += i\ntotal\n' >/tmp/energy.jm
sha256sum /tmp/energy.jm > /tmp/study
if [ "$mode" = upgrade ]; then install_version 0.1.9; install_version 0.1.9-1; fi
install_version 0.1.10
sha256sum /usr/bin/jmax
printf 'rank([[1.0,2.0,3.0],[2.0,4.0,6.0]])\n' >/tmp/rank.jm
[[ "$(jmax run /tmp/rank.jm)" =~ ^[[:blank:]]*1[[:blank:]]*$ ]]
echo "PASS proportional rows have rank 1"
answer=$(jmax run /tmp/energy.jm)
echo "Replayed sum $answer"
[[ "$answer" =~ ^[[:blank:]]*10([.]0+)?[[:blank:]]*$ ]]
apt-get -qq -y purge jmax >/tmp/removal
hash -r
clean
sha256sum -c /tmp/study
echo "PASS $arch $image $mode replay and purge"
INNER
    if [ "$image" = debian:bookworm ]; then break; fi
  done
done
