set -eu
p=examples/conformance
q=$p/release-rc6
# Keep the originals and the expected output checks intact. Adapt version pins in copies.
sed 's/0\.1\.34-rc\.5/0.1.34-rc.6/g' "$p/continuity-rc5/compatibility.py" > "$q/compat.py"
sed 's/0\.1\.34-rc\.5/0.1.34-rc.6/g' "$p/continuity-rc5/examples.py" > "$q/examples.py"
sed -e 's/0\.1\.34-rc\.5/0.1.34-rc.6/g' \
 -e 's/55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510/6316ee0dc71754c63d32ab1feeb04ce571d1e951c277268f52e822161bc580bc/' \
 -e 's/586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957/0aa100fe38e3df205a1a19edd3ca9619be9cef753b154380f7a69ff7b06a501d/' \
 examples/qualification/run.py > examples/qualification/replay6.py
