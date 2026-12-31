#!/bin/bash
set -eu
cd examples/conformance/development/history
curl --retry 2 -fsSL https://charlot-lang.dev/notebook/replay-011b9fed7ce063b4b9d8.934e6f4551c4.js -o jmax-replay.mjs
echo '934e6f4551c4fe0060e9c9134ba0024b4bbc1457dfe4653a0bf077171008ec27  jmax-replay.mjs' | shasum -a 256 -c -
head_id=2739f2ee1c1978776be56da15fbde37697b19943774fcd6d36920d859ef1b708
node jmax-replay.mjs marker.jmh "$head_id" 4
node jmax-replay.mjs marker.jmh "$head_id" 4 --source > recovered.jmnb
node check.mjs
echo PASS history
