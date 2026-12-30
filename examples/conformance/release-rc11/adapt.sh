set -eu
p=examples/conformance
q=$p/release-rc11
# Keep the originals and the expected output checks intact. Adapt version pins in copies.
sed 's/0\.1\.34-rc\.5/0.1.34-rc.11/g' "$p/continuity-rc5/compatibility.py" > "$q/compat.py"
sed 's/0\.1\.34-rc\.5/0.1.34-rc.11/g' "$p/continuity-rc5/examples.py" > "$q/examples.py"
sed -e 's/0\.1\.34-rc\.5/0.1.34-rc.11/g' \
 -e 's/55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510/8e5a0c5a60e0b6ca5f630127349a5ddc1a546b4bfe480a1b9723fe3032c37185/' \
 -e 's/586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957/23adf95db830d6f5918210052c96592b2890639ee878375868cb6ca55ec192c2/' \
 examples/qualification/run.py > examples/qualification/replay11.py
