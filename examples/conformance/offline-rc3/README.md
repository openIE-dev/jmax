# Offline native preview replay

The [Debian 13 run](result.txt) used a temporary home, a read-only container, no network, no Linux capabilities, two CPUs and a 2 GiB memory limit. The update and rollback cycle used the Linux 0.1.33 and 0.1.34-rc.3 archives. All 141 selected guide commands, eight session and file checks and the MCP grant checks passed. This covers a subset of the published documentation and an existing host's read-only Lean toolchain. It does not establish complete tool isolation.

Use a fresh checkout of the public repository. Verify both [archives](../../../conformance/evidence/notebook-rc3/) and place them in a separate directory along with the extracted preview executable named jmax. Preload the image identified in the result and an x86-64 Lean 4.36.0 toolchain. Set ARCHIVES and LEAN_ROOT to the two absolute paths. Run from the repository root.

```sh
docker run --rm --network none --read-only --cap-drop ALL --security-opt=no-new-privileges \
  --memory=2g --cpus=2 --pids-limit=128 --user 65534:65534 --tmpfs /tmp:rw,exec,nosuid,size=512m \
  -v "$PWD:/study:ro" -v "$ARCHIVES:/dist:ro" -v "$LEAN_ROOT:/lean:ro" \
  -w /study/conformance/evidence/notebook-rc3 "$(head -1 examples/conformance/offline-rc3/result.txt)" sh -ec '
    python3 -B cycle.py /dist /dist
    python3 -B record.py /dist/jmax
    cd /study
    python3 -B examples/conformance/isolation-v1/grants.py /dist/jmax
    python3 -B examples/conformance/manual-v1/replay.py /dist/jmax /lean/bin/lean /tmp/result'
```
