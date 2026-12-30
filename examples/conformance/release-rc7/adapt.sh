set -eu
p=examples/conformance
q=$p/release-rc7
# Keep the originals and the expected output checks intact. Adapt version pins in copies.
sed 's/0\.1\.34-rc\.5/0.1.34-rc.7/g' "$p/continuity-rc5/compatibility.py" > "$q/compat.py"
sed 's/0\.1\.34-rc\.5/0.1.34-rc.7/g' "$p/continuity-rc5/examples.py" > "$q/examples.py"
sed -e 's/0\.1\.34-rc\.5/0.1.34-rc.7/g' \
 -e 's/55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510/ccd986e33e47ab18574c4a5a4bd1e928dbd8c1544c620c83a3316ce7b775dcbc/' \
 -e 's/586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957/28aedd9f063e13cfa052cb255f34f959235cbe71be48d3948a899bbc26139ef3/' \
 examples/qualification/run.py > examples/qualification/replay7.py
