set -eu
p=examples/conformance
q=$p/release-rc9
# Keep the originals and the expected output checks intact. Adapt version pins in copies.
sed 's/0\.1\.34-rc\.5/0.1.34-rc.9/g' "$p/continuity-rc5/compatibility.py" > "$q/compat.py"
sed 's/0\.1\.34-rc\.5/0.1.34-rc.9/g' "$p/continuity-rc5/examples.py" > "$q/examples.py"
sed -e 's/0\.1\.34-rc\.5/0.1.34-rc.9/g' \
 -e 's/55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510/c0fe567af31e45e372bcb8f88cf4cf717d8c2e511138e1a4ac97537a7c4309e5/' \
 -e 's/586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957/020f6ccd237e32e370bcf935ba1ece996bd6bc0f578774d1618d7027a74dfbb5/' \
 examples/qualification/run.py > examples/qualification/replay9.py
