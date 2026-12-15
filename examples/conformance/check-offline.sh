#!/usr/bin/env bash
# On a native Linux x86-64 build host, give the JMax executable, Lean 4.36.0
# toolchain directory and the public examples/conformance/check-lean.py.
# The image can be preloaded for an entirely offline run.
set -euo pipefail
cli=$(realpath "${1:?path to JMax executable}")
lean_home=$(realpath "${2:?directory containing bin/lean}")
corpus=$(realpath "${3:?path to check-lean.py}")
test -x "$cli" && test -x "$lean_home/bin/lean" && test -f "$corpus" || exit 1
id=python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
docker image inspect "$id" >/dev/null 2>&1 || docker pull "$id"
echo "$id"
sha256sum "$cli" "$corpus"
docker run --rm -i --network none --read-only --memory 4g --cpus 3 --pids-limit 192 \
 --tmpfs /tmp:rw,exec,nosuid,size=512m -w /tmp -e HOME=/tmp \
 -v "$cli:/usr/local/bin/jmax:ro" -v "$lean_home:/lean:ro" \
 -v "$corpus:/check-lean.py:ro" "$id" bash -seu <<'INNER'
jmax --version
v=0
jmax reason 'x+1 == 1+x' --lean >missing.json || v=$?
test "$v" = 2
grep -q '"status":"unverified"' missing.json
grep -q 'not found' missing.json
echo "PASS missing verifier returned unverified and exit $v"
v=0
jmax reason 'x+1 == x+2' --lean >false.json || v=$?
test "$v" = 1
grep -q '"status":"not_run"' false.json
grep -q '"counterexample"' false.json
echo "PASS counterexample returned without verifier and exit $v"
mkdir isolated
printf '#!/bin/sh\nexec /bin/sleep 45\n' >isolated/lean
chmod +x isolated/lean
v=0
SECONDS=0
PATH=/tmp/isolated:$PATH timeout -k 1 34 jmax reason 'x+1 == 1+x' --lean >timeout.json || v=$?
echo "Verifier timeout test exit $v after ${SECONDS}s"
test "$v" = 2
test "$SECONDS" -ge 29 && test "$SECONDS" -lt 34 || exit 1
grep -q '"status":"unverified"' timeout.json
grep -qi 'timeout\|timed out' timeout.json
test -z "$(find /tmp -name 'jmax-lean-*' -print -quit)"
echo 'PASS deadline returned unverified and released temporary files'
export PATH="/lean/bin:$PATH"
python3 /check-lean.py /usr/local/bin/jmax proof.json
test -z "$(find /tmp -name 'jmax-lean-*' -print -quit)"
sha256sum proof.json
INNER
