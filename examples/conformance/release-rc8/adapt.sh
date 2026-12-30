set -eu
p=examples/conformance
q=$p/release-rc8
# Keep the originals and the expected output checks intact. Adapt version pins in copies.
sed 's/0\.1\.34-rc\.5/0.1.34-rc.8/g' "$p/continuity-rc5/compatibility.py" > "$q/compat.py"
sed 's/0\.1\.34-rc\.5/0.1.34-rc.8/g' "$p/continuity-rc5/examples.py" > "$q/examples.py"
sed -e 's/0\.1\.34-rc\.5/0.1.34-rc.8/g' \
 -e 's/55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510/d987007b66cc6c4096b2f90e3941c4c1f68d5eb2867a35b01be49c6f127dd77f/' \
 -e 's/586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957/87317453c0247f72bff7f2f96904fba97de993bc7a5e7523ec7387db325079f0/' \
 examples/qualification/run.py > examples/qualification/replay8.py
