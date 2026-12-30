#!/usr/bin/env bash
# Run from a clean checkout with the six release inputs and Lean already available.
set -euo pipefail
input=$(cd "${1:?Supply the directory containing the six release assets}" && pwd)
lean=${LEAN_ROOT:-"$HOME/.elan/toolchains/leanprover--lean4---v4.36.0"}
test -x "$lean/bin/lean"
docker run --rm --pull=never --network none --read-only --cap-drop ALL \
 --security-opt=no-new-privileges --memory=2g --cpus=2 --pids-limit=128 \
 --user 65534:65534 --tmpfs /tmp:rw,exec,nosuid,size=512m \
 -v "$input:/inputs:ro" -v "$lean:/lean:ro" -v "$PWD/examples:/repo/examples:ro" \
 -v "$PWD/docs/src:/repo/docs/src:ro" \
 -v "$PWD/conformance/evidence/notebook-rc5:/repo/native:ro" -w /repo \
 python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 \
 sh -ec '
 export PYTHONDONTWRITEBYTECODE=1 HOME=/tmp LANG=C.UTF-8
 c=/repo/examples/conformance
 step=$c/continuity-rc5
 cd /inputs
 sha256sum -c "$c/browser-rc5/inputs.sha256"
 while read -r hash name; do
   case "$name" in *.tar|*.tar.gz) tar xf "$name" -C /tmp;; esac
 done < "$c/browser-rc5/inputs.sha256"
 stable=/tmp/jmax-0.1.33-x86_64-unknown-linux-gnu/jmax
 preview=/tmp/jmax-study-kit/bin/jmax
 pkg=/tmp/jmax-pkg-0.2.0-linux-x86_64/jmax-pkg
 sdk=/tmp/jmax-sdk-0.1.0-linux-x86_64
 cmp "$preview" /tmp/jmax-0.1.34-rc.5-x86_64-unknown-linux-gnu/jmax
 cd /repo/native
 python3 cycle.py /inputs /inputs
 cd /repo
 python3 "$c/manual-v1/replay.py" "$preview" /lean/bin/lean /tmp/examples
 python3 native/cli_guide.py "$preview" >/tmp/guide.json
 cmp /tmp/guide.json native/linux/guide.json
 echo "PASS CLI reference matched archived output"
 python3 /tmp/jmax-study-kit/examples/qualification/run.py --output /tmp/results.json
 python3 "$step/permissions.py" "$preview"
 python3 "$step/compatibility.py" "$stable" "$preview" >/tmp/api.json
 python3 "$step/replay.py" /inputs/projects.zip "$sdk" "$pkg" "$stable" "$preview"
 python3 "$step/examples.py" "$stable" >/tmp/stable.json
 python3 "$step/examples.py" "$preview" >/tmp/preview.json
 echo "PASS indexed examples, plotting coordinates and numerical guide on stable and preview"
 python3 "$c/mcp-limits-v1/check.py" "$preview"
 python3 "$c/isolation-v1/grants.py" "$preview"
 python3 native/record.py "$preview"
 python3 native/wide.py "$preview"
 echo "PASS clean Linux CPU workflow replay"
'
