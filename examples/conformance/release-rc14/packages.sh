#!/bin/bash
# Run in a disposable Linux checkout. Never publish to a remote registry.
set -euo pipefail
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cp -R "$(dirname "$0")"/../../{packages,composition} "$scratch/"
cd "$scratch"
mkdir bin
fetch() {
  curl -fsSL --retry 3 --max-time 90 "https://github.com/openIE-dev/jmax/releases/download/$1/$2" -o archive
  echo "$3  archive" | sha256sum -c -
  leaf=$(tar tzf archive | grep -E "(^|/)$4$")
  tar xOf archive "$leaf" >"bin/$4"
  chmod 700 "bin/$4"
}
fetch pkg-v0.2.0 jmax-pkg-0.2.0-linux-x86_64.tar.gz fdf0bb5b349b74608cf192012e34955c858332b2d911779efc9ccd380439b2f0 jmax-pkg
fetch v0.1.16 jmax-0.1.16-x86_64-unknown-linux-gnu.tar.gz 91ca059cb182339c5901d403fc4aa8770f497e0add2086b84f7422d3559a67fa jmax
export PATH="$scratch/bin:$PATH"
engine=$(command -v jmax)
tool=$(command -v jmax-pkg)
policy=catalog/trust.json
cd packages
jmax-pkg lock canopy catalog/registry "$policy" "$engine"
jmax-pkg verify canopy "$policy" "$engine"
jmax-pkg run canopy "$policy" "$engine"
digest=$(jmax-pkg bundle canopy "$policy" "$engine" canopy.jmb)
for name in restored copy;do
  jmax-pkg restore canopy.jmb "$digest" "$policy" "$engine" "$name"
  jmax-pkg run "$name" "$policy" "$engine"
done
echo PASS packages-lock-bundle
umask 077
jmax-pkg keygen "$scratch/temporary-seed" publisher.hex >/dev/null
jmax-pkg publish sources/panel-1.0.0 "$scratch/temporary-seed" my-registry >/dev/null
echo PASS packages-local
cd ../composition
jmax-pkg lock plant catalog/registry "$policy" "$engine"
jmax-pkg run plant "$policy" "$engine"
jmax-pkg source plant "$policy" "$engine" combined.jm
jmax-pkg profile plant "$policy" "$engine"
echo PASS composition
cd ../packages
python3 verify_catalog.py
python3 check.py "$tool" "$engine" export
bash offline.sh "$tool" "$engine" "$policy" export
echo PASS offline
