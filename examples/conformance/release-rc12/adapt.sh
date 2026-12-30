set -eu
p=examples/conformance
q=$p/release-rc12
# Keep the originals and the expected output checks intact. Adapt version pins in copies.
sed 's/0\.1\.34-rc\.5/0.1.34-rc.12/g' "$p/continuity-rc5/compatibility.py" > "$q/compat.py"
sed 's/0\.1\.34-rc\.5/0.1.34-rc.12/g' "$p/continuity-rc5/examples.py" > "$q/examples.py"
sed -e 's/0\.1\.34-rc\.5/0.1.34-rc.12/g' \
 -e 's/55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510/1f7ed80e0772785f1f79d1d00502ef64d16539395cdf1ec6ad6e900f8d91d366/' \
 -e 's/586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957/fcf26ad5096ac3b0b30c27a6a85d14e964c68246c99c3bb20007d0c6bee1162f/' \
 examples/qualification/run.py > examples/qualification/replay12.py
