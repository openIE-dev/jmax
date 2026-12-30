#!/usr/bin/env bash
# Use the public checkout, the signed CPU archives and the pinned migration kit.
set -euo pipefail
input=$(cd "${1:?Supply the release archives directory}" && pwd)
lean=${LEAN_ROOT:-"$HOME/.elan/toolchains/leanprover--lean4---v4.36.0"}
test -x "$lean/bin/lean"
docker run --rm --pull=never --network none --read-only --cap-drop ALL \
 --security-opt=no-new-privileges --memory=2g --cpus=2 --pids-limit=128 \
 --user 65534:65534 --tmpfs /tmp:rw,exec,nosuid,size=512m \
 -v "$input:/inputs:ro" -v "$lean:/lean:ro" -v "$PWD/examples:/source/examples:ro" \
 -v "$PWD/docs/src:/source/docs/src:ro" \
 -v "$PWD/conformance/evidence/notebook-rc5:/source/native:ro" \
 python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 \
 sh -ec '
 export PYTHONDONTWRITEBYTECODE=1 HOME=/tmp LANG=C.UTF-8
 cd /inputs
 sums=/source/examples/conformance/release-rc6/inputs.sha256
 sha256sum -c "$sums"
 while read -r hash name;do tar xf "$name" -C /tmp;done < "$sums"
 cd /tmp
 cp -R /source/examples .
 ln -s /source/docs docs
 q=examples/conformance/release-rc6
 old=examples/conformance/continuity-rc5
 exe=$PWD/jmax-0.1.34-rc.6-x86_64-unknown-linux-gnu/jmax
 stable=$PWD/jmax-0.1.33-x86_64-unknown-linux-gnu/jmax
 (cd "$q" && python3 cycle.py /inputs /inputs)
 python3 examples/conformance/manual-v1/replay.py "$exe" /lean/bin/lean manual
 python3 /source/native/cli_guide.py "$exe" >guide.json
 cmp guide.json "$q/guide.json"
 echo "PASS reference guide matches host output"
 sh "$q/adapt.sh"
 python3 examples/qualification/replay6.py "$exe" --migrate "$PWD/jmax-study-kit/bin/jmax-migrate" --output run.json
 python3 "$q/compat.py" "$stable" "$exe" >api.json
 python3 "$q/examples.py" "$exe" >examples.json
 python3 "$q/history.py" "$exe"
 python3 "$q/limits.py" "$exe"
 python3 "$old/permissions.py" "$exe" >permissions.json
 python3 examples/conformance/isolation-v1/grants.py "$exe"
 python3 examples/conformance/mcp-limits-v1/check.py "$exe"
 python3 /source/native/record.py "$exe"
 python3 /source/native/wide.py "$exe"
 echo "PASS disconnected CPU replay"
'
