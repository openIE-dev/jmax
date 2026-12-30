set -eu
p=examples/conformance
q=$p/release-rc10
# Keep the originals and the expected output checks intact. Adapt version pins in copies.
sed 's/0\.1\.34-rc\.5/0.1.34-rc.10/g' "$p/continuity-rc5/compatibility.py" > "$q/compat.py"
sed 's/0\.1\.34-rc\.5/0.1.34-rc.10/g' "$p/continuity-rc5/examples.py" > "$q/examples.py"
sed -e 's/0\.1\.34-rc\.5/0.1.34-rc.10/g' \
 -e 's/55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510/c1ea998d538e6ae484732f069d90664d19c86ab38a3c9f88e910bd48dd173153/' \
 -e 's/586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957/572563fa3936cb2cece7c72ff0f4a68647f406482a948a815a3d87708f002a4a/' \
 examples/qualification/run.py > examples/qualification/replay10.py
